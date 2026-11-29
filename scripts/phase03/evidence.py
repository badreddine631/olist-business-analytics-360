"""Generate sanitized, aggregate Phase 03 evidence from a verified local database."""

import argparse
import csv
import json
from pathlib import Path
from platform import machine, platform, python_version
from time import perf_counter


from .__main__ import verify
from .checks import count_rows, declared_model, require, schema_catalog
from .db import Settings, query_rows, relation, sql_text
from psycopg import sql
from .typing_rules import normalized_city


def write_csv(destination, name, rows):
    with (destination / name).open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(destination, name, data):
    (destination / name).write_text(json.dumps(data, default=str, ensure_ascii=False, indent=2) + "\n",
                                   encoding="utf-8", newline="\n")


def view_grains(settings, destination):
    destination.mkdir(parents=True, exist_ok=True)
    findings = []
    with settings.connect() as conn, conn.transaction():
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        for name, obj in declared_model().items():
            if not name.startswith("mart."):
                continue
            group = sql.SQL(",").join(map(sql.Identifier, obj["key"]))
            missing = sql.SQL(" OR ").join(sql.SQL("{} IS NULL").format(sql.Identifier(k)) for k in obj["key"])
            invalid_groups = conn.execute(sql.SQL(
                "SELECT count(*) FROM (SELECT {} FROM {} GROUP BY {} HAVING count(*)>1 OR {}) AS conflicting"
            ).format(group, relation(name), group, missing)).fetchone()[0]
            require(invalid_groups == 0, f"Logical key at an incorrect grain: {name}")
            findings.append(dict(object=name, logical_key=",".join(obj["key"]), invalid_key_groups=invalid_groups))
    write_csv(destination, "view_grain.csv", findings)
    print(f"PASS: {len(findings)} mart views with non-null unique logical key")


def evidence(settings, destination):
    began = perf_counter()
    destination.mkdir(parents=True, exist_ok=True)
    verified = verify(settings, with_fingerprints=True)
    write_json(destination, "release_verification.json", verified)
    with settings.connect() as conn:
        conn.execute("CREATE TEMP TABLE candidate_city(original text PRIMARY KEY,normalized text)")
        cities = conn.execute("SELECT DISTINCT geolocation_city FROM stg.geolocation "
                             "WHERE geolocation_city IS NOT NULL").fetchall()
        with conn.cursor().copy("COPY candidate_city FROM STDIN") as copy:
            for (city,) in cities:
                copy.write_row((city, normalized_city(city)))
        with conn.transaction():
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            current = conn.execute("SELECT a.run_id,r.release_key FROM ops.active_release a "
                                   "JOIN ops.load_run r USING(run_id)").fetchone()
            require(current == (verified["run_id"],verified["release_key"]), "Active release changed during evidence collection")
            catalog = schema_catalog(conn)
            write_csv(destination, "database_columns.csv", catalog)
            inventory = query_rows(conn, """
                SELECT n.nspname||'.'||c.relname AS object,
                     CASE c.relkind WHEN 'r' THEN 'table' ELSE 'view' END AS kind,
                     (SELECT count(*) FROM pg_constraint k WHERE k.conrelid=c.oid AND k.contype='p') AS pk,
                     (SELECT count(*) FROM pg_constraint k WHERE k.conrelid=c.oid AND k.contype='u') AS uk,
                     (SELECT count(*) FROM pg_constraint k WHERE k.conrelid=c.oid AND k.contype='f') AS fk,
                     (SELECT count(*) FROM pg_index k WHERE k.indrelid=c.oid) AS indexes,
                     CASE WHEN c.relkind='r' THEN pg_total_relation_size(c.oid) END AS total_bytes
                FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
                WHERE n.nspname IN ('ops','stg','core','mart','consume') AND c.relkind IN ('r','v') ORDER BY 1
            """)
            for row in inventory:
                row["rows"] = count_rows(conn, row["object"])
            write_csv(destination, "object_inventory.csv", inventory)
            geo = query_rows(conn, """
                SELECT threshold,count(*) AS prefixes,
                    count(*) FILTER (WHERE g.state IS NOT NULL AND g.p90_distance_km<=threshold
                        AND g.latitude BETWEEN (p.rules->'geo_rect'->>0)::float8 AND (p.rules->'geo_rect'->>1)::float8
                        AND g.longitude BETWEEN (p.rules->'geo_rect'->>2)::float8 AND (p.rules->'geo_rect'->>3)::float8
                    ) AS usable, count(*) FILTER(WHERE g.geo_quality='no_majority_uf') AS ufs_without_majority,
                    count(*) FILTER(WHERE g.city_ambiguous) AS ambiguous_city
                FROM core.geo_prefix g CROSS JOIN (VALUES(10),(25),(50)) t(threshold)
                CROSS JOIN ops.parameters p GROUP BY threshold ORDER BY threshold
            """)
            for name, filename in (
                ("reconciliation.sql", "reconciliation_by_month_status.csv"),
                ("contact_sensitivity.sql", "contact_eligibility.csv"),
                ("followup_sensitivity.sql", "followup_eligibility.csv"),
            ):
                write_csv(destination, filename, query_rows(conn, sql_text(name)))
            write_csv(destination, "temporal_coverage.csv", query_rows(conn,
                "SELECT m.*, "
                " (series='purchase' AND month_start >= (p.rules->>'purchase_start')::date "
                "  AND month_start+interval '1 month'<=(p.rules->>'purchase_end')::date "
                "  AND observed_days>=calendar_days*.95) AS sensitivity_95, "
                " (series='purchase' AND month_start=DATE '2017-01-01') AS january_extension "
                "FROM mart.coverage_month m CROSS JOIN ops.parameters p ORDER BY series,month_start"))
            write_csv(destination, "geo_coverage.csv", query_rows(conn,
                "SELECT * FROM mart.geo_coverage ORDER BY source_side,state_display"))
            write_csv(destination, "issue_counts.csv", query_rows(conn,
                "SELECT q.source_table,q.rule_id,q.affected_rows,q.source_rows,q.severity FROM mart.data_quality q "
                "JOIN ops.active_release a USING(run_id) ORDER BY q.source_table,q.rule_id"))
            write_json(destination, "diagnostics.json", {
                **query_rows(conn, sql_text("diagnostics.sql"))[0], "geo_thresholds": geo,
                "geo_pilot": query_rows(conn, sql_text("geo_medoid_pilot.sql"))[0],
                "fanout": query_rows(conn, sql_text("fanout_diagnostic.sql"))[0],
            })
            plans = {}
            queries = {
                "monthly_coverage": "SELECT * FROM mart.coverage_month WHERE series='purchase'",
                "receipt_exact": "SELECT status, count(*), sum(payment_total_brl) FROM mart.order_fact "
                                 "WHERE payment_delta_brl IS NOT NULL GROUP BY status",
                "followup_window": "SELECT count(*),sum(post_order_count) FROM mart.deal_followup "
                                   "WHERE eligible_window AND horizon_days=90",
            }
            for name, statement in queries.items():
                # Static SQL: no filter values or plans with IDs/row-level results.
                plans[name] = conn.execute("EXPLAIN (ANALYZE,BUFFERS,FORMAT JSON) " + statement).fetchone()[0]
            using = sum(row["total_bytes"] or 0 for row in inventory)
            write_json(destination, "performance.json", {
                "environment": {"postgres":verified["version"],"platform":platform(),"cpu_arch":machine(),
                                "python":python_version()},
                "relation_bytes": using,
                "database_bytes": conn.execute("SELECT pg_database_size(current_database())").fetchone()[0],
                "evidence_seconds": round(perf_counter()-began,3), "warm_queries": plans,
            })


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--grains-only", action="store_true")
    args = cli.parse_args()
    if not args.grains_only:
        evidence(Settings.from_environment(), args.out)
    view_grains(Settings.from_environment(), args.out)
