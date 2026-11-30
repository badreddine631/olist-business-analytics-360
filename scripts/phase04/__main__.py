"""Generate aggregate phase 04 evidence from a dedicated analysis login."""

import argparse
import csv
from datetime import date
from decimal import Decimal,localcontext
from fractions import Fraction
from pathlib import Path
import json
import os
import platform
from time import perf_counter

from src.analytics.calculations import shift_month
from src.analytics.contracts import CONFIG,ROOT,Window,configured_window
from src.analytics.figures import make_figures
from src.analytics.report_data import all_tables,metric_inventory
from src.analytics.store import open_store

EXPECTED="48e813c021ad5813914b82a8f482bb772f2998e699ebbbb9f00bc0db6df845b5"
INPUT="3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057"


def display(value):
    if isinstance(value,Fraction):
        with localcontext() as context:
            context.prec=40
            return format(Decimal(value.numerator)/Decimal(value.denominator),"f")
    if isinstance(value,Decimal):
        return format(value,"f")
    if isinstance(value,date):
        return value.isoformat()
    raise TypeError(type(value).__name__)


def log_json(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,default=display)+"\n",
                   encoding="utf-8",newline="\n")


def save_csv(path,rows):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    if not keys:
        return
    with path.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=keys,lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k:display(v) if isinstance(v,(Fraction,Decimal,date)) else v for k,v in row.items()})


def measure(store,window):
    plans={}
    for name in ("order_series","concentration","buyers","pairs"):
        out=store.query(name,window,explain=True)[0]
        plan=out["Plan"]
        plans[name]={"planning_ms":out.get("Planning Time"),"execution_ms":out.get("Execution Time"),
                     "actual_rows":plan.get("Actual Rows"),"shared_hit_blocks":plan.get("Shared Hit Blocks"),
                     "shared_read_blocks":plan.get("Shared Read Blocks"),"plan":out}
    return plans


def run(output,record_performance):
    started=perf_counter()
    data_dir=output/"tables"
    data_dir.mkdir(parents=True,exist_ok=True)
    with open_store(expected_release=EXPECTED) as store:
        window=configured_window()
        months=[r["month"] for r in store.coverage() if r["records"]]
        observed=Window(min(months),shift_month(max(months),1))
        tables=all_tables(store,window,observed)
        for name,rows in sorted(tables.items()):
            save_csv(data_dir/f"{name}.csv",rows)
        log_json(output/"metrics.json",metric_inventory(store,window,tables))
        log_json(output/"run_context.json",{"release_key":store.release,"source_sha256":INPUT,
          "metric_version":CONFIG["metric_version"],"configuration":CONFIG,"analysis_window":window.record(),
          "diagnostic_window":observed.record(),"snapshot":"REPEATABLE READ READ ONLY",
          "postgresql_version_num":store.server,"query_sources_relative_to_repository":"sql/phase04",
          "emitted_rows":{name:len(rows) for name,rows in sorted(tables.items())}})
        if record_performance:
            plans=measure(store,window)
            log_json(output/"performance.json",{"platform":platform.platform(),"python":platform.python_version(),
              "server":store.server,"visible_logical_cpus":len(os.sched_getaffinity(0))
              if hasattr(os,"sched_getaffinity") else os.cpu_count(),"cache_context":"post report queries, warm; no SLA","queries":store.timings,"explain":plans,
              "db_and_serialization_elapsed_s":round(perf_counter()-started,3)})
    make_figures(output/"figures",tables)
    print(f"Phase 04 generated {len(tables)} aggregate tables in {perf_counter()-started:.3f}s")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT/"reports/phase04")
    parser.add_argument("--performance",action="store_true",help="Save non-deterministic query performance separately")
    args=parser.parse_args()
    run(args.out,args.performance)
