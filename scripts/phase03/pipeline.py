"""COPY preparation, quarantining and transactional release publication."""

from collections import Counter
import json
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from psycopg import sql
from psycopg.types.json import Jsonb

from .checks import CORE_BY_SOURCE, require, verify_catalog, verify_release
from .db import WRITER_LOCK, acquire_writer, read_rules, relation, release_key, sql_text, verify_schema
from .source import csv_rows, prepare_source, source_columns
from .typing_rules import normalized_city, parse_row

DELETE_CORE = ("deal", "lead", "order_seller", "review", "payment", "order_item", "orders",
               "product", "category", "seller", "customer", "geo_prefix", "calendar", "buyer")
STRICT_KEYS = {
    "customers": [("customer_id",)], "orders": [("order_id",), ("customer_id",)],
    "order_items": [("order_id", "order_item_id")], "payments": [("order_id", "payment_sequential")],
    "reviews": [("review_id", "order_id")], "products": [("product_id",)], "sellers": [("seller_id",)],
    "category_translation": [("product_category_name",)], "closed_deals": [("mql_id",)], "leads": [("mql_id",)],
}
STRICT_LINKS = {
    "orders": [("customer_id", "customers")], "order_items": [("order_id", "orders"),
        ("seller_id", "sellers"), ("product_id", "products")], "payments": [("order_id", "orders")],
    "reviews": [("order_id", "orders")], "closed_deals": [("mql_id", "leads")],
}
META = ("load_run_id", "source_file_sha256", "source_record_no", "parse_state")


def input_summary(tables):
    require(set(CORE_BY_SOURCE) == {t.name for t in tables} and len(tables) == 11
            and sum(len(t.columns) for t in tables) == 70, "Unexpected source table or field inventory")
    return {"source_tables": len(tables), "source_fields": sum(len(t.columns) for t in tables),
            "source_rows": sum(t.expected_rows for t in tables)}


def prepare_temp(conn, table):
    name = sql.Identifier("candidate_" + table)
    conn.execute(sql.SQL("CREATE TEMP TABLE {} (LIKE {}) ON COMMIT PRESERVE ROWS").format(
        name, relation("stg." + table)))
    if table == "geolocation":
        conn.execute(sql.SQL("ALTER TABLE {} ADD COLUMN city_normalized text").format(name))
    return name


def write_candidate(conn, tables, columns, run_id, rules, report):
    conn.execute("CREATE TEMP TABLE candidate_issue (LIKE ops.row_issue) ON COMMIT PRESERVE ROWS")
    clean_city = lru_cache(maxsize=32768)(normalized_city)
    for table in tables:
        began = perf_counter()
        temporary = prepare_temp(conn, table.name)
        contract = columns[table.name]
        require(tuple(row["source_column"] for row in contract) == table.columns, "Column contract/order mismatch")
        geography = table.name == "geolocation"
        staged_fields = table.columns + META + (("city_normalized",) if geography else ())
        issues = []
        states = Counter()
        with conn.cursor().copy(sql.SQL("COPY {} ({}) FROM STDIN").format(
                temporary, sql.SQL(",").join(map(sql.Identifier, staged_fields)))) as copy:
            for number, values in csv_rows(table):
                shaped, flags = parse_row(values, contract, rules)
                state = ("reject_candidate" if any(f[2] == "quarantine" for f in flags)
                         else "marked" if flags else "ok")
                states[state] += 1
                row = [*shaped, run_id, table.sha256, number, state]
                if geography:
                    row.append(clean_city(shaped[3]))
                copy.write_row(row)
                issues.extend((run_id, table.name, number, *flag) for flag in flags)
        with conn.cursor().copy("COPY candidate_issue FROM STDIN") as copy:
            for issue in issues:
                copy.write_row(issue)
        report["stage_copy"][table.name] = dict(decoded=sum(states.values()), states=dict(states),
                                                flags=len(issues), seconds=round(perf_counter()-began, 3))
        conn.execute(sql.SQL("ANALYZE {}").format(temporary))
    for table, keys in STRICT_KEYS.items():
        for names in keys:
            candidate = sql.Identifier("candidate_" + table)
            attrs = sql.SQL(",").join(map(sql.Identifier, names))
            equality = sql.SQL(" AND ").join(
                sql.SQL("a.{n} IS NOT DISTINCT FROM b.{n}").format(n=sql.Identifier(n)) for n in names)
            conn.execute(sql.SQL(
                "INSERT INTO candidate_issue SELECT a.load_run_id,%s,a.source_record_no,%s,'critical','quarantine' "
                "FROM {table} a JOIN (SELECT {cols} FROM {table} GROUP BY {cols} HAVING count(*)>1) b ON {conditions}"
            ).format(table=candidate, cols=attrs, conditions=equality), (table, "TR-04:duplicate_" + "_".join(names)))
    for child, links in STRICT_LINKS.items():
        for field, parent in links:
            conn.execute(sql.SQL(
                "INSERT INTO candidate_issue SELECT a.load_run_id,%s,a.source_record_no,%s,'critical','quarantine' "
                "FROM {child} a WHERE a.{field} IS NOT NULL AND NOT EXISTS "
                "(SELECT 1 FROM {parent} b WHERE b.{field}=a.{field})"
            ).format(child=sql.Identifier("candidate_" + child), parent=sql.Identifier("candidate_" + parent),
                     field=sql.Identifier(field)), (child, "TR-04:orphan_" + field))
    quarantined = conn.execute(
        "SELECT count(DISTINCT (source_table,source_record_no)) FROM candidate_issue WHERE disposition='quarantine'"
    ).fetchone()[0]
    report["quarantine_records"] = quarantined
    require(quarantined == 0, "Candidate has strict row or relationship violations")


def replace_release(conn, tables, rules, run_id, report, after_partial=None):
    began = perf_counter()
    with conn.transaction():
        for name in DELETE_CORE:
            conn.execute(sql.SQL("DELETE FROM {}").format(relation("core." + name)))
        for table in tables:
            attrs = sql.SQL(",").join(map(sql.Identifier, table.columns + META))
            conn.execute(sql.SQL("DELETE FROM {}").format(relation("stg." + table.name)))
            conn.execute(sql.SQL("INSERT INTO {} ({}) SELECT {} FROM {}").format(
                relation("stg." + table.name), attrs, attrs, sql.Identifier("candidate_" + table.name)))
        if after_partial is not None:
            after_partial()
        conn.execute("INSERT INTO ops.parameters VALUES (true,%s) "
                     "ON CONFLICT(singleton) DO UPDATE SET rules=excluded.rules", (Jsonb(rules),))
        conn.execute(sql_text("promote.sql"), prepare=False)
        conn.execute(sql_text("geo_reference.sql"), prepare=False)
        conn.execute("INSERT INTO ops.row_issue SELECT * FROM candidate_issue")
        conn.execute(sql_text("derived_issues.sql"), prepare=False)
        # The newly written tables are still private to this transaction.
        conn.execute("CALL ops.refresh_publish_statistics()")
        report.update(verify_release(conn, tables))
        report["publication_seconds"] = round(perf_counter()-began, 3)
        report["state"] = "passed"
        finish_run(conn, run_id, "passed", report)
        conn.execute("INSERT INTO ops.active_release VALUES (true,%s) "
                     "ON CONFLICT(singleton) DO UPDATE SET run_id=excluded.run_id", (run_id,))


def serializable(report):
    # Monetary and date values remain exact strings in evidence JSON.
    return json.loads(json.dumps(report, default=str, ensure_ascii=False))


def finish_run(conn, run_id, state, report):
    conn.execute("UPDATE ops.load_run SET status=%s,finished_at=clock_timestamp(),counts=%s WHERE run_id=%s",
                 (state, Jsonb(serializable(report)), run_id))


def run(settings, accept_document_change=False, dry_run=False, *,
        rules_override=None, after_partial=None, before_publish=None):
    """On failure after attempt creation, keep safe metadata and the prior active release."""
    began = perf_counter()
    rules = rules_override if rules_override is not None else read_rules(settings.config)
    settings.work.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="olist-candidate-", dir=settings.work) as work:
        tables, report = prepare_source(settings.raw, Path(work), accept_document_change)
        report.update(input_summary(tables))
        if dry_run:
            for table in tables:
                sum(1 for _ in csv_rows(table))
            return {**report, "state": "dry_run"}
        key = release_key(tables, rules)
        report.update(release_key=key, rule_version=rules["rule_version"], stage_copy={})
        with settings.connect() as conn:
            acquire_writer(conn)
            try:
                verify_schema(conn)
                report["objects"] = verify_catalog(conn)
                report["postgresql_version"] = conn.info.server_version
                conn.execute("""
                    UPDATE ops.load_run SET status='failed',finished_at=clock_timestamp(),
                           counts='{"failure_class":"AbandonedWriter"}'::jsonb
                    WHERE status='running'
                """)
                run_id = conn.execute("""
                    INSERT INTO ops.load_run(release_key,source_zip_sha256,rule_version,status,started_at)
                    VALUES (%s,%s,%s,'running',clock_timestamp()) RETURNING run_id
                """, (key, report["archive_sha256"], rules["rule_version"])).fetchone()[0]
                report["run_id"] = run_id
                try:
                    active = conn.execute("""
                        SELECT r.release_key FROM ops.active_release a JOIN ops.load_run r USING(run_id)
                    """).fetchone()
                    if active and active[0] == key:
                        report.update(verify_release(conn, tables))
                        report["state"] = "unchanged"
                        finish_run(conn, run_id, "unchanged", report)
                    else:
                        write_candidate(conn, tables, source_columns(), run_id, rules, report)
                        if before_publish is not None:
                            before_publish()
                        replace_release(conn, tables, rules, run_id, report, after_partial)
                        report["state"] = "passed"
                except Exception as error:
                    report["failure_class"] = type(error).__name__
                    report["sqlstate"] = getattr(error, "sqlstate", None)
                    # DML and pointer are rolled back before minimal rejection metadata is written.
                    with conn.transaction():
                        if conn.execute("SELECT to_regclass('pg_temp.candidate_issue')").fetchone()[0]:
                            conn.execute("INSERT INTO ops.row_issue SELECT * FROM candidate_issue "
                                         "WHERE disposition='quarantine' ON CONFLICT DO NOTHING")
                        finish_run(conn, run_id, "failed", report)
                    raise
            finally:
                conn.execute("SELECT pg_advisory_unlock(%s)", (WRITER_LOCK,))
        report["total_seconds"] = round(perf_counter()-began, 3)
        return report
