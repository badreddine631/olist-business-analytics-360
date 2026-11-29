"""Structural and cross-source invariants checked against real PostgreSQL."""

from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json

from psycopg import sql

from .db import IntegrityError, query_rows, relation, sql_text
from .source import ROOT

CORE_BY_SOURCE = {
    "customers": "customer", "geolocation": None, "order_items": "order_item",
    "payments": "payment", "reviews": "review", "orders": "orders", "products": "product",
    "sellers": "seller", "category_translation": None, "closed_deals": "deal", "leads": "lead",
}
EXPECTED_CORE = {"buyer": 96096, "geo_prefix": 19015, "category": 73}
EXPECTED_COMMON = (98665, Decimal("15843409.78"), Decimal("15846280.17"))
EXPECTED_BUCKETS = {"exact": 98089, "one_cent": 273, "outside_one_cent": 303,
                    "only_payments": 775, "only_items": 1}


def declared_model():
    return json.loads((ROOT / "docs/phase02/contracts/objects.json").read_text(encoding="utf-8"))


def require(condition, note):
    if not condition:
        raise IntegrityError(note)


def count_rows(conn, table):
    return conn.execute(sql.SQL("SELECT count(*) FROM {}").format(relation(table))).fetchone()[0]


def balances(conn, tables):
    results = {}
    for item in tables:
        name = item.name
        stage = f"stg.{name}"
        got = conn.execute(sql.SQL(
            "SELECT count(*),min(source_record_no),max(source_record_no),count(DISTINCT load_run_id),"
            "count(*) FILTER (WHERE source_file_sha256<>%s),"
            "count(*) FILTER (WHERE parse_state='reject_candidate') FROM {}"
        ).format(relation(stage)), (item.sha256,)).fetchone()
        stored, first, final, runs, wrong_hash, quarantined = got
        require((stored, first, final, runs, wrong_hash, quarantined) ==
                (item.expected_rows, 1, item.expected_rows, 1, 0, 0),
                f"Staging lineage or balance mismatch in {name}")
        core_name = CORE_BY_SOURCE[name]
        promoted = count_rows(conn, f"core.{core_name}") if core_name else 0
        stage_only = stored if core_name is None else 0
        require(stored == promoted + stage_only + quarantined, f"Promotion balance mismatch in {name}")
        results[name] = dict(decoded=item.expected_rows, staging=stored, promoted=promoted,
                             quarantined=quarantined, staging_only=stage_only, source_sha256=item.sha256)
    return results


def verify_aggregates(conn):
    counts = query_rows(conn, sql_text("reconciliation.sql"))
    require(counts and all((r["order_difference"], r["item_difference_brl"],
                           r["payment_difference_brl"]) == (0, 0, 0) for r in counts),
            "A period/state disagrees with independent source line totals")
    common = tuple(sum(row[key] for row in counts) for key in (
        "source_orders", "source_items_brl", "source_payments_brl"))
    require(common == EXPECTED_COMMON, "Historical complete population did not reconcile")
    buckets = dict(conn.execute(
        "SELECT reconciliation_state,count(*) FROM mart.order_fact GROUP BY reconciliation_state").fetchall())
    require(buckets == EXPECTED_BUCKETS, "Historical reconciliation classes were changed")
    return {"orders": common[0], "item_brl": common[1], "payment_brl": common[2],
            "period_state_partitions": len(counts), "buckets": buckets}


def verify_release(conn, tables):
    rows = balances(conn, tables)
    for table, expected in EXPECTED_CORE.items():
        require(count_rows(conn, "core." + table) == expected, f"Unexpected row count in core.{table}")
    protected = {
        "mart.order_fact": rows["orders"]["promoted"],
        "mart.item": rows["order_items"]["promoted"],
        "mart.payment": rows["payments"]["promoted"],
        "mart.review": rows["reviews"]["promoted"],
        "mart.lead": rows["leads"]["promoted"],
        "mart.deal_followup": rows["closed_deals"]["promoted"] * 3,
    }
    for object_name, expected in protected.items():
        require(count_rows(conn, object_name) == expected, f"Grain or LEFT join failed: {object_name}")
    require(conn.execute("SELECT count(*) FROM core.deal WHERE seller_id_linked IS NULL").fetchone()[0] == 462,
            "Optional seller links do not match the baseline")
    return {"tables": rows, "money": verify_aggregates(conn)}


def schema_catalog(conn):
    return query_rows(conn, """
        SELECT n.nspname||'.'||c.relname AS object,a.attnum AS ordinal,a.attname AS field,
               format_type(a.atttypid,a.atttypmod) AS type,a.attnotnull AS not_null,
               c.relkind AS kind
        FROM pg_class AS c JOIN pg_namespace AS n ON c.relnamespace=n.oid
        JOIN pg_attribute AS a ON a.attrelid=c.oid
        WHERE n.nspname IN ('ops','stg','core','mart','consume') AND c.relkind IN ('r','v')
          AND a.attnum>0 AND NOT a.attisdropped
        ORDER BY 1,2
    """)


def verify_catalog(conn):
    model = declared_model()
    seen = {}
    for row in schema_catalog(conn):
        seen.setdefault(row["object"], {})[row["field"]] = row
    aliases = {"varchar(5)": "character varying(5)", "varchar(2)": "character varying(2)"}

    def normalized_type(type_name):
        return aliases.get(type_name, type_name).replace(", ", ",")

    for name, spec in model.items():
        expected = {field["name"]: normalized_type(field["type"]) for field in spec["columns"]}
        observed = seen.get(name, {})
        require(set(observed) == set(expected), f"Field inventory differs: {name}")
        for field in expected:
            actual = observed[field]
            require(normalized_type(actual["type"]) == expected[field], f"SQL type differs: {name}.{field}")
        if spec["kind"] == "table":
            require(all(observed[field["name"]]["not_null"] is (not field["nullable"]) for field in spec["columns"]),
                    f"Nullability differs: {name}")
            bound = query_rows(conn, """
                  SELECT p.contype::text AS kind,p.convalidated AS valid,
                      ARRAY(SELECT a.attname::text FROM unnest(p.conkey) WITH ORDINALITY k(attnum,ord)
                          JOIN pg_attribute a ON a.attnum=k.attnum AND a.attrelid=p.conrelid
                          ORDER BY k.ord) AS fields,
                      CASE WHEN p.contype='f' THEN (SELECT n.nspname||'.'||c.relname
                         FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.oid=p.confrelid)
                      END AS target,
                      ARRAY(SELECT a.attname::text FROM unnest(p.confkey) WITH ORDINALITY k(attnum,ord)
                          JOIN pg_attribute a ON a.attnum=k.attnum AND a.attrelid=p.confrelid
                          ORDER BY k.ord) AS target_fields
                  FROM pg_constraint p WHERE p.conrelid=to_regclass(%s)
                  """, (name,))
            require(any(r["kind"] == "p" and r["valid"] and r["fields"] == spec["key"] for r in bound),
                    f"Missing primary key: {name}")
            require({tuple(r["fields"]) for r in bound if r["kind"] == "u" and r["valid"]} ==
                    {tuple(k) for k in spec["unique"]}, f"Unique keys differ: {name}")
            actual_fks = {(tuple(r["fields"]), r["target"], tuple(r["target_fields"])) for r in bound
                          if r["kind"] == "f" and r["valid"]}
            required_fks = {(tuple(r["columns"]), r["target"], tuple(r["target_columns"]))
                            for r in spec["foreign_keys"]}
            require(actual_fks == required_fks, f"Foreign keys differ: {name}")
    return dict(Counter(name.split(".")[0] for name in model))


def logical_fingerprint(conn):
    """Stream canonical sorted rows; excludes technical attempt ID and operational records."""
    fingerprint = {}
    for name, spec in declared_model().items():
        if name.startswith("ops.") or name == "mart.data_quality":
            continue
        fields = [col["name"] for col in spec["columns"] if col["name"] != "load_run_id"]
        key = [k for k in spec["key"] if k != "load_run_id"]
        types = {field["name"]: field["type"] for field in spec["columns"]}
        order = [sql.SQL('{} COLLATE "C"').format(sql.Identifier(k))
                 if types[k] == "text" or types[k].startswith("varchar") else sql.Identifier(k)
                 for k in key]
        statement = sql.SQL("COPY (SELECT {} FROM {} ORDER BY {}) TO STDOUT (FORMAT text, ENCODING 'UTF8')").format(
            sql.SQL(", ").join(map(sql.Identifier, fields)), relation(name),
            sql.SQL(", ").join(order))
        digest = sha256()
        with conn.cursor().copy(statement) as copy:
            for block in copy:
                digest.update(block)
        fingerprint[name] = digest.hexdigest()
    return fingerprint
