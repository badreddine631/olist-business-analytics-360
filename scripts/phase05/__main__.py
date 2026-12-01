"""Generate audited M04–M06 evidence from an immutable PostgreSQL release."""
import argparse
from pathlib import Path
from time import perf_counter
import platform

from scripts.phase04.__main__ import EXPECTED, INPUT, log_json, save_csv
from src.analytics.contracts import ROOT, configured_window
from src.analytics.phase05 import NEW_IDS, REUSED, CONFIG, OperationsMetrics, rows_for
from src.analytics.phase05_reports import report_tables
from src.analytics.store import open_store

from .charts import charts


def run(output,performance):
    started=perf_counter()
    (output/"tables").mkdir(parents=True,exist_ok=True)
    with open_store(expected_release=EXPECTED) as store:
        window=configured_window()
        tables=report_tables(store,window)
        for name,rows in tables.items():
            save_csv(output/"tables"/f"{name}.csv",rows)
        service=OperationsMetrics(store)
        metadata=[]
        joined={"KPI-31":"geo_coverage","KPI-24":"logistics","KPI-05":"promise","KPI-25":"promise",
                "KPI-08":"review_orders","KPI-26":"review_orders","KPI-27":"review_rows","KPI-49":"review_rows",
                "KPI-28":"seller_summary","KPI-32":"distance","KPI-35":"seller_type","KPI-47":"seller_type","KPI-36":"review_gap"}
        for code in sorted(NEW_IDS|REUSED):
            for r in service.result(code,None if code=="KPI-31" else window):
                if code=="KPI-31" and r["coverage"]["state_display"] not in {"SP","RJ","MG"}:
                    continue
                # Tables are the shared, protected subgroup evidence. Do not copy raw diagnostic cells.
                detail=r.get("coverage") or {}
                r["coverage"]={k:v for k,v in detail.items() if k in {"stage","valid","candidate","review_n","promised_n",
                     "eligible","joint","score_valid","population","state_display","source_side","prefix_matched","usable_matched",
                     "item_rows","associated_orders","distance_p90","p90"}}
                r["evidence_table"]=joined.get(code,"phase04 semantic contract reused")
                metadata.append(r)
        log_json(output/"metrics.json",metadata)
        log_json(output/"run_context.json",dict(release_key=store.release,source_sha256=INPUT,
            postgresql_version_num=store.server,window=window.record(),configuration=CONFIG,
            database_snapshot="REPEATABLE READ READ ONLY",emitted_rows={k:len(v) for k,v in tables.items()},
            restricted_comment_work="NOT_RUN",human_review="BLOCKED",historical_phase04_api="preserved"))
        if performance:
            plans={}
            for name in ("orders","items","reviews"):
                plan=rows_for(store,name,window,explain=True)
                root=plan["Plan"]
                plans[name]={"planning_ms":plan["Planning Time"],"execution_ms":plan["Execution Time"],
                             "rows":root["Actual Rows"],"shared_hit_blocks":root.get("Shared Hit Blocks"),
                             "shared_read_blocks":root.get("Shared Read Blocks"),"plan":plan}
            log_json(output/"performance.json",dict(database_queries=store.timings,plans=plans,python=platform.python_version(),
                     platform=platform.platform(),cache="after report SELECTs",elapsed_s=round(perf_counter()-started,3)))
    charts(output/"figures",tables)
    print(f"Phase 05: {len(tables)} aggregate tables in {perf_counter()-started:.3f}s")


if __name__=="__main__":
    parse=argparse.ArgumentParser(description=__doc__)
    parse.add_argument("--out",type=Path,default=ROOT/"reports/phase05")
    parse.add_argument("--performance",action="store_true")
    args=parse.parse_args()
    run(args.out,args.performance)
