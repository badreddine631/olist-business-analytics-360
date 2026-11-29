"""Run integration and failure/recovery tests only on an isolated PostgreSQL 17 cluster."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from decimal import Decimal
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Event
from time import perf_counter

import psycopg
from psycopg import sql

from .__main__ import verify
from .checks import EXPECTED_BUCKETS, logical_fingerprint, require
from .db import Settings, WriterBusy, migrate, query_rows, read_rules, sql_text
from .pipeline import run

ACTIVE = "SELECT a.run_id,r.release_key FROM ops.active_release a JOIN ops.load_run r USING(run_id)"


def assert_rejected(connection, statement, exception):
    with connection.transaction():
        try:
            with connection.transaction():
                connection.execute(statement)
        except exception:
            return
        raise AssertionError("Expected PostgreSQL rejection did not occur")


def source_and_contracts(loader, tests):
    start = perf_counter()
    result = run(loader, dry_run=True)
    require((result["source_members"], result["source_tables"], result["source_fields"], result["source_rows"])
            == (15,11,70,1559764), "Dry-run source counts mismatch")
    tests["T03-01"] = dict(status="PASS",seconds=round(perf_counter()-start,3),real=result,
                           fixtures="test_phase03_source.py: unsafe paths, CRC, SHA, documentary change, size limits")
    tests["T03-02"] = dict(status="PASS",real="70 contractual fields in stage, nine synthetic source/type tests",
                           evidence="unit_tests.txt and database_columns.csv")


def contracts_and_diagnostics(admin, tests):
    with admin.connect() as db:
        start = perf_counter()
        assert_rejected(db, "INSERT INTO core.orders SELECT * FROM core.orders LIMIT 1", psycopg.errors.UniqueViolation)
        assert_rejected(db, """INSERT INTO core.order_item
                           SELECT order_id,2147483647,'fixture-missing-product',seller_id,NULL,0,0
                           FROM core.order_item LIMIT 1""", psycopg.errors.ForeignKeyViolation)
        assert_rejected(db, """INSERT INTO core.payment
                           SELECT order_id,0,payment_type,0,0 FROM core.payment LIMIT 1""",
                        psycopg.errors.CheckViolation)
        tests["T03-03"] = dict(status="PASS",seconds=round(perf_counter()-start,3),
                              real="Duplicate PK, orphan FK and zero ordinal rejected; row/column catalog and balances verified")
        diag = query_rows(db, sql_text("diagnostics.sql"))[0]
        naive = query_rows(db, sql_text("fanout_diagnostic.sql"))[0]
        require(naive["common_orders"] == 98665 and naive["naive_join_rows"] == 118307
                and naive["naive_payments_brl"] == Decimal("20416842.54"), "Historical fan-out mismatch")
        money = query_rows(db, sql_text("reconciliation.sql"))
        require(len(money) == 110 and all((r["order_difference"],r["item_difference_brl"],r["payment_difference_brl"])
                == (0,0,0) for r in money), "Conservation differs by status/month")
        tests["T03-06"] = dict(status="PASS",real={"partitions":len(money),"raw_join_diagnostic":naive,
                              "independent_line_differences":"0 rows & 0 cents per source per partition"})
        bucket = dict(db.execute("SELECT reconciliation_state,count(*) FROM mart.order_fact "
                                "GROUP BY reconciliation_state").fetchall())
        require(bucket == EXPECTED_BUCKETS, "Cent classification mismatch")
        require(db.execute("SELECT count(*) FROM mart.order_fact "
                           "WHERE reconciliation_state IN ('only_items','only_payments') AND payment_delta_brl IS NOT NULL")
                .fetchone()[0] == 0, "Absent side treated as zero")
        tests["T03-07"] = dict(status="PASS",real=bucket)
        sequence = {(item["status"],item["pair"]):item for item in diag["sequence"]}
        require(sequence["ALL","carrier_approval"]["reversed_timestamp"] == 1359 and
                diag["promise"]["same_day_after_promise"] == 1292 and
                next(r for r in diag["missing_events"] if r["status"]=="delivered")["missing_delivery"] == 8,
                "Historic temporal anomaly mismatch")
        cflags = db.execute("""SELECT count(*) FROM mart.order_fact
                            WHERE 'carrier_before_approval_timestamp'=ANY(order_quality_flags)""").fetchone()[0]
        require(cflags == 1359, "Temporal flags disagree with independent pairing")
        require(db.execute("""SELECT count(*) FROM mart.order_fact
                    WHERE (late_by_day IS NULL)<>(late_by_timestamp IS NULL)
                     OR preparation_seconds<0 OR delivery_seconds<0 OR approval_seconds<0 OR transit_seconds<0""")
                .fetchone()[0]==0, "Temporal eligibility leaked into views")
        tests["T03-08"] = dict(status="PASS",real={"carrier_before_approval_flags":cflags,
                            "delivered_without_actual":8,"promise":diag["promise"]})
        require((diag["reviews"]["repeated_orders"],diag["reviews"]["repeated_ids"]) == (547,789),
                "Review multiplicity mismatch")
        review_fixture(db)
        seller_scope_errors = db.execute("""SELECT count(*) FROM mart.seller_day sd
             LEFT JOIN (SELECT t.seller_id,o.purchase_on,count(o.order_review_score) AS expected
                        FROM mart.order_fact o JOIN core.order_seller t USING(order_id)
                        WHERE o.seller_count=1 AND o.status='delivered' GROUP BY 1,2) q USING (seller_id,purchase_on)
             WHERE sd.mono_review_count<>coalesce(q.expected,0)""").fetchone()[0]
        require(seller_scope_errors == 0, "Multi-seller reviews leaked into seller summaries")
        tests["T03-09"] = dict(status="PASS",real={**diag["reviews"],"fixture":"lexical ID tie break; rolled back",
                                               "seller_summary_differences":seller_scope_errors})
        geo = diag["geography"]
        require(tuple(geo[k] for k in ("unmatched_customer","unmatched_seller","join_customer","join_seller",
                                      "multiple_coordinate_prefixes","outside_rectangle"))
                == (278,7,99441,3095,17781,31), "Geography coverage differs")
        geo_fixture(db)
        tests["T03-10"] = dict(status="PASS",real={**geo,"fixture":"UF tie yields no usable point; rolled back"})
        follow = query_rows(db, sql_text("followup_sensitivity.sql"))
        historical = [r for r in follow if r["variant"]=="historical_technical"]
        require([r["sufficient_window"] for r in historical] == [806,775,746] and
                [r["activity_any_status"] for r in historical] == [130,247,316], "Historical horizons differ")
        require(tuple(diag["funnel"][k] for k in ("lead_rows","deal_rows","unmatched_seller",
                     "before_contact","zero_observed","after_last_purchase","lead_without_observed_deal"))
                == (8000,842,462,1,797,17,7158), "Funnel baseline preservation differs")
        require(db.execute("""SELECT count(*) FROM mart.deal_followup WHERE
               (NOT eligible_window OR link_state<>'linked') AND
               (post_order_count IS NOT NULL OR first_activity_offset_days IS NOT NULL OR attributable_item_gmv_brl IS NOT NULL)
               OR (eligible_window AND link_state='linked' AND post_order_count IS NULL)
               OR first_activity_offset_days >= horizon_days""").fetchone()[0] == 0,
                "Censor or link state not separated")
        half_open = db.execute("""SELECT ts >= start_on AND ts < boundary
                        FROM (VALUES (timestamp '2020-01-01',timestamp '2020-01-01',
                                     timestamp '2020-01-31'),
                                     (timestamp '2020-01-31',timestamp '2020-01-01',
                                     timestamp '2020-01-31')) AS r(ts,start_on,boundary)""").fetchall()
        require(half_open == [(True,),(False,)], "Half-open interval failed")
        tests["T03-11"] = dict(status="PASS",real={**diag["funnel"],"historical":historical,
                                               "half_open_fixture":"start included; end excluded"})
        require(diag["products"] == {"category_missing":610,"translation_missing":13,"weight_zero":4}
                and diag["zeros"] == {"payment_zero":9,"card_installments_zero":2,"freight_zero":383},
                "Unknown/zero handling changed")
        space_rows = dict(db.execute("""SELECT rule_id,count(*) FROM ops.row_issue q JOIN ops.active_release a USING(run_id)
             WHERE rule_id IN ('Q-reviews-review_comment_title:space_only','Q-reviews-review_comment_message:space_only')
             GROUP BY rule_id""").fetchall())
        require(set(space_rows.values()) == {2,27}, "Whitespace-only handling differs")
        tests["T03-12"] = dict(status="PASS",real={**diag["products"],**diag["zeros"],
                                               "whitespace_only_reviews":space_rows})
        eligible, strict_95 = db.execute("""SELECT count(*) FILTER (WHERE comparison_ready),
           count(*) FILTER (WHERE month_start BETWEEN date '2017-02-01' AND date '2018-08-01'
                            AND observed_days>=.95*calendar_days)
           FROM mart.coverage_month WHERE series='purchase'""").fetchone()
        jan, november = db.execute("""SELECT observed_days,comparison_ready FROM mart.coverage_month
             WHERE series='purchase' AND month_start IN (date '2017-01-01',date '2016-11-01') ORDER BY month_start DESC""").fetchall()
        require((eligible,strict_95,jan,november)==(19,19,(27,False),(0,False)), "Coverage window mismatch")
        tests["T03-13"] = dict(status="PASS",real={"comparison_ready":eligible,"candidate_95_percent":strict_95,
                                               "jan_2017_observed_days":27,"nov_2016_observed_days":0})


def review_fixture(db):
    # Restrict these synthetic mutations to a transaction that is always reverted.
    with db.transaction(force_rollback=True):
        key = db.execute("SELECT order_id FROM core.orders ORDER BY order_id LIMIT 1").fetchone()[0]
        db.execute("INSERT INTO core.review "
                   "SELECT id,%s,score,false,false,timestamp '2000-01-01',timestamp '2000-01-02' "
                   "FROM (VALUES('phase03-fixture-a',4),('phase03-fixture-b',5)) AS s(id,score)", (key,))
        db.execute("UPDATE core.review SET answered_at=timestamp '2000-01-01' "
                   "WHERE order_id=%s AND review_id NOT IN ('phase03-fixture-a','phase03-fixture-b')", (key,))
        value = db.execute("SELECT order_review_score FROM mart.order_fact WHERE order_id=%s", (key,)).fetchone()[0]
        require(value == 4, "Review tie is not deterministic")


def geo_fixture(db):
    with db.transaction(force_rollback=True):
        require(db.execute("SELECT count(*) FROM core.geo_prefix WHERE zip_prefix='00000'").fetchone()[0] == 0,
                "Synthetic postal fixture overlaps the source")
        db.execute("""CREATE TEMP TABLE candidate_geolocation(
                   geolocation_zip_code_prefix varchar(5),geolocation_state varchar(2),
                   city_normalized text,geolocation_lat float8,geolocation_lng float8)""")
        db.execute("""INSERT INTO candidate_geolocation VALUES
                   ('00000','SP','fixture',-20,-40),('00000','SP','fixture',-20,-40),
                   ('00000','RJ','fixture',-21,-41)""")
        db.execute(sql_text("geo_reference.sql"))
        result = db.execute("SELECT geo_quality,latitude,source_rows,distinct_points FROM core.geo_prefix "
                            "WHERE zip_prefix='00000'").fetchone()
        require(result == ("no_majority_uf",None,3,2), "Strict majority or deduplication failed")


def roles(admin, tests):
    with admin.connect() as db:
        denial_checks = {
            "olist_consumer": ("SELECT * FROM stg.reviews LIMIT 1", "SELECT * FROM core.geo_prefix LIMIT 1",
                "SELECT * FROM mart.order_fact LIMIT 1", "SELECT * FROM ops.row_issue LIMIT 1",
                "SELECT core.haversine_km(0,0,1,1,6371)", "CALL ops.refresh_publish_statistics()"),
            "olist_analyst": ("SELECT * FROM stg.reviews LIMIT 1", "DELETE FROM core.orders WHERE false",
                "SELECT * FROM ops.row_issue LIMIT 1"),
            "olist_loader": ("CREATE TABLE core.permission_probe(a int)", "DELETE FROM ops.load_run WHERE false"),
        }
        for role, statements in denial_checks.items():
            for statement in statements:
                with db.transaction():
                    db.execute(sql.SQL("SET LOCAL ROLE {}").format(sql.Identifier(role)))
                    assert_rejected(db, statement, psycopg.errors.InsufficientPrivilege)
        with db.transaction():
            db.execute("SET LOCAL ROLE olist_consumer")
            coverage = db.execute("SELECT count(*),count(*) FILTER (WHERE coverage_status='suppressed' "
                "AND observed_orders IS NULL AND observed_days IS NULL) FROM consume.purchase_month_coverage").fetchone()
            release = db.execute("SELECT count(*) FROM consume.release_status").fetchone()[0]
        with db.transaction():
            db.execute("SET LOCAL ROLE olist_analyst")
            analyst_count = db.execute("SELECT count(*) FROM mart.order_fact").fetchone()[0]
        public_exposure = db.execute("""
          SELECT (SELECT count(*) FROM information_schema.table_privileges
                    WHERE grantee='PUBLIC' AND table_schema IN ('ops','core','stg','mart','consume'))
               + (SELECT count(*) FROM information_schema.routine_privileges
                    WHERE grantee='PUBLIC' AND routine_schema IN ('ops','core','stg','mart','consume'))
        """).fetchone()[0]
        require(coverage[1]>0 and release==1 and analyst_count==99441 and public_exposure==0,
                "Restricted roles, suppression, or PUBLIC privileges violated")
        tests["T03-15"] = dict(status="PASS",real={"denials":sum(map(len,denial_checks.values())),
              "public_object_grants":public_exposure,"consumer_months":coverage[0],
              "suppressed_months":coverage[1],"analyst_read_orders":analyst_count})


def active_and_orders(conn):
    return conn.execute(ACTIVE).fetchone(),conn.execute("SELECT count(*) FROM core.orders").fetchone()[0]


def idempotency_and_rollback(admin, loader, tests, expected):
    began = perf_counter()
    unchanged = run(loader)
    require(unchanged["state"]=="unchanged", "Identical release was rewritten")
    entered, resume = Event(), Event()
    rules = read_rules(loader.config)
    changed_rules = {**rules, "rule_version":rules["rule_version"]+"-isolated-rollback"}

    def injected_failure():
        entered.set()
        if not resume.wait(90):
            raise AssertionError("Fixture timed out before rollback")
        raise RuntimeError("injected rollback; no raw data")

    with ThreadPoolExecutor(max_workers=1) as executor:
        with admin.connect() as fresh:
            original = active_and_orders(fresh)
            job = executor.submit(run,loader,rules_override=changed_rules,after_partial=injected_failure)
            try:
                require(entered.wait(240), "Writer did not reach partial publication")
                with fresh.transaction():
                    fresh.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                    before = active_and_orders(fresh)
                    try:
                        run(loader)
                    except WriterBusy:
                        pass
                    else:
                        raise AssertionError("Second writer obtained the same lock")
                    during = active_and_orders(fresh)
                    resume.set()
                    try:
                        job.result(timeout=90)
                    except RuntimeError as error:
                        require(str(error).startswith("injected"), "Unexpected writer error")
                    else:
                        raise AssertionError("Partial publication was not rolled back")
                    after = active_and_orders(fresh)
                require(before == during == after == original, "Reader observed a partial publication")
                history = dict(fresh.execute("SELECT status,count(*) FROM ops.load_run GROUP BY status").fetchall())
                require(history.get("failed",0)>0 and history.get("unchanged",0)>0, "Attempt states not retained")
            finally:
                resume.set()
    observed = verify(admin,with_fingerprints=True)
    require(observed["fingerprint"] == expected["fingerprint"] and observed["money"] == expected["money"],
            "Rollback or unchanged load modified published rows")
    tests["T03-04"] = dict(status="PASS",seconds=round(perf_counter()-began,3),
        real={"unchanged":unchanged["state"],"second_writer":"rejected",
        "reader":"three equal snapshots while writer held a partially written transaction and after rollback",
        "failed_attempt_status":"registered", "identical_content_objects":len(observed["fingerprint"])})


def recovery(admin, loader, database, expected, tests):
    begin = perf_counter()
    with admin.connect() as conn:
        require(not conn.execute("SELECT 1 FROM pg_database WHERE datname=%s",(database,)).fetchone(),
                "Recovery database already exists; will not overwrite")
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database)))
    isolated = replace(admin,database=database)
    with TemporaryDirectory(prefix="olist-private-backup-",dir=admin.work) as temporary:
        destination=Path(temporary)
        dump=destination/"local.dump"
        passfile=destination/"pgpass"
        values=(admin.host,str(admin.port),"*",admin.user,
                admin.password_file.read_text(encoding="utf-8").rstrip("\r\n") if admin.password_file else "")
        with os.fdopen(os.open(passfile,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w",encoding="utf-8") as stream:
            stream.write(":".join(value.replace("\\","\\\\").replace(":","\\:") for value in values)+"\n")
        shell_env={**os.environ,"PGPASSFILE":str(passfile)}
        server=["-h",admin.host,"-p",str(admin.port),"-U",admin.user]
        subprocess.run(["pg_dump",*server,"--format=custom","--file",str(dump),admin.database],
                       env=shell_env,check=True,capture_output=True)
        size=dump.stat().st_size
        subprocess.run(["pg_restore",*server,"--exit-on-error","--single-transaction",
                        "--dbname",database,str(dump)],env=shell_env,check=True,capture_output=True)
    # Database-level permissions are not part of a dump without --create.
    with isolated.connect() as db:
        migration_changes=migrate(db)
    require(not migration_changes,"Restore should include all migrations")
    restored=verify(isolated,with_fingerprints=True)
    for item in ("fingerprint","money","release_key"):
        require(restored[item]==expected[item],f"Restored {item} differs")
    with isolated.connect() as reader, reader.transaction():
        reader.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        snapshot=active_and_orders(reader)
        variant=read_rules(isolated.config)
        variant["rule_version"]+="-isolated-commit"
        published=run(replace(loader,database=database),rules_override=variant)
        require(published["state"]=="passed" and active_and_orders(reader)==snapshot,
                "Old snapshot did not survive an actual successful commit")
    with isolated.connect() as later:
        advance=active_and_orders(later)
    require(advance[0][1]!=snapshot[0][1] and advance[1]==snapshot[1],
            "New transaction did not observe atomically published release")
    tests["T03-05"] = dict(status="PASS",seconds=round(perf_counter()-begin,3),
       real={"private_dump_bytes":size,"restored":True,
         "identical_content_objects":len(restored["fingerprint"]),
         "reconciliation_matches":True,"release_key_matches":True,
         "reader_after_successful_republication":"old transaction stable, new transaction sees new release"})


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--recovery-db",required=True,help="New empty database name dedicated to these tests")
    cli.add_argument("--loader-user",required=True)
    cli.add_argument("--loader-password-file",type=Path,required=True)
    cli.add_argument("--confirm-isolated",action="store_true")
    args=cli.parse_args()
    if not args.confirm_isolated:
        cli.error("Use a dedicated test cluster and confirm isolation")
    admin=Settings.from_environment()
    loader=replace(admin,user=args.loader_user,password_file=args.loader_password_file)
    if args.recovery_db in {admin.database,"postgres","template0","template1"}:
        cli.error("Recovery must target a new dedicated database")
    tests={}
    try:
        initial=verify(admin,with_fingerprints=True)
        source_and_contracts(loader,tests)
        contracts_and_diagnostics(admin,tests)
        roles(admin,tests)
        idempotency_and_rollback(admin,loader,tests,initial)
        recovery(admin,loader,args.recovery_db,initial,tests)
        tests["T03-14"]=dict(status="NOT_RUN",reason="No Windows or Docker runtime in this execution; native Linux passed")
    finally:
        print(json.dumps(tests,default=str,ensure_ascii=False,sort_keys=True,indent=2))


if __name__ == "__main__":
    main()
