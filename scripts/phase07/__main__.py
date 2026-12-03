"""Generate reproducible financial and statistical aggregate evidence for Phase 07."""
import argparse
from hashlib import sha256
from pathlib import Path
import platform
from time import perf_counter

import numpy
import scipy
from threadpoolctl import threadpool_limits

from scripts.phase04.__main__ import EXPECTED,INPUT, log_json, save_csv
from src.analytics.contracts import ROOT, configured_window
from src.analytics.finance import ASSUMPTIONS, CONFIG
from src.analytics.phase07_reports import financial_tables, inferential_tables, precision
from src.analytics.store import open_store

from .charts import charts


def run(output,multipliers=None,performance=False):
    started=perf_counter()
    (output/"tables").mkdir(parents=True,exist_ok=True)
    with threadpool_limits(limits=1),open_store(expected_release=EXPECTED) as store:
        window=configured_window()
        if list(window.record().values())!=CONFIG["window"]:
            raise ValueError("Phase 07 window and approved CO-01 differ")
        financial,finance=financial_tables(store,window,multipliers)
        financed=perf_counter()
        statistical,inference=inferential_tables(store,window)
        tables={**financial,**statistical}
        for name,rows in sorted(tables.items()):
            save_csv(output/"tables"/f"{name}.csv",precision(rows))
        log_json(output/"metrics.json",precision(dict(financial=finance,inference=inference)))
        log_json(output/"run_context.json",dict(release_key=store.release,source_sha256=INPUT,
            postgresql_version_num=store.server,window=window.record(),configuration=CONFIG,
            freight_assumptions=[str(x) for x in multipliers] if multipliers else ASSUMPTIONS,
            plan_sha256=sha256((ROOT/"docs/phase07/STATISTICAL_PLAN.md").read_bytes()).hexdigest(),
            statistical_engine=dict(numpy=numpy.__version__,scipy=scipy.__version__,blas_threads=1),
            transaction="REPEATABLE READ READ ONLY",emitted_rows={k:len(v) for k,v in tables.items()}))
    charts(output/"figures",tables)
    elapsed=perf_counter()-started
    if performance:
        log_json(output/"performance.json",dict(platform=platform.platform(),python=platform.python_version(),
                 financial_end_to_end_seconds=round(financed-started,3),total_seconds=round(elapsed,3)))
    print(f"Phase 07 generated {len(tables)} aggregate tables in {elapsed:.3f}s")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--freight-multipliers",nargs=3)
    parser.add_argument("--performance",action="store_true")
    args=parser.parse_args()
    run(args.out,args.freight_multipliers,args.performance)
