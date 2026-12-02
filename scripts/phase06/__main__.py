"""Generate marketing, post-agreement and territory evidence without exporting keys."""
import argparse
from pathlib import Path
from time import perf_counter
import platform

from scripts.phase04.__main__ import EXPECTED,INPUT, log_json, save_csv
from src.analytics.contracts import ROOT, configured_window
from src.analytics.phase06 import (CONFIG,NEW_IDS,REUSED,MarketMetrics,day,followup_params,
                                    lead_rows,read_relation)
from src.analytics.phase06_reports import cohort_panels,followup_panels,territory_panels
from src.analytics.phase05 import grouped
from src.analytics.phase05_reports import publish
from src.analytics.phase06_geo import raw_references,validate_approved,geo_sensitivity
from src.analytics.store import open_store

from .charts import charts,MAP_SHA


def run(output,source,performance):
    began=perf_counter()
    (output/"tables").mkdir(parents=True,exist_ok=True)
    # ru_maxrss covers the process up to this point on POSIX; no claim of PostgreSQL allocation.
    geo_started=perf_counter()
    refs=raw_references(source)
    raw_geo_elapsed=perf_counter()-geo_started
    try:
        from resource import getrusage,RUSAGE_SELF
        raw_geo_peak_rss=getrusage(RUSAGE_SELF).ru_maxrss
    except ImportError:
        raw_geo_peak_rss=None
    with open_store(expected_release=EXPECTED) as store:
        window=configured_window()
        dates={"start":window.start,"end":window.end}
        leads=lead_rows(store)
        follow=read_relation(store,"followup",**followup_params())
        territory=read_relation(store,"territory",**dates)
        population=read_relation(store,"geo_population")
        items=read_relation(store,"geo_pairs",**dates)
        reference=read_relation(store,"geo_reference_check")
        revalidated=validate_approved(refs,reference)
        geo_results,medoid_report=geo_sensitivity(items,refs)
        calendar=read_relation(store,"source_calendar",start=day("contact_early_border"),end=day("deal_observation_end"))
        guarded_calendar=[]
        for selector,entries in grouped(calendar,lambda r:r["series"]).items():
            guarded_calendar.extend(publish([dict(r,contributors=r["records"]) for r in entries]))
        tables={**cohort_panels(leads),**followup_panels(follow),**territory_panels(territory,population),
                **geo_results,"observational_calendar":guarded_calendar}
        for name,rows in tables.items():
            save_csv(output/"tables"/f"{name}.csv",rows)
        stats=[]
        service=MarketMetrics(store)
        evidence={"KPI-07":"conversion_horizons","KPI-09":"followup_scenarios","KPI-29":"sales_cycle",
          "KPI-30":"followup_scenarios","KPI-46":"contact_volume","KPI-16":"territory",
          "KPI-31":"geo_population","KPI-32":"geo_sensitivity","KPI-24":"geo_sensitivity",
          "KPI-28":"territory","KPI-02":"geo_sensitivity"}
        for kpi in sorted(NEW_IDS|REUSED):
            args=[window] if kpi in REUSED and kpi!="KPI-31" else []
            opts={"side":"customer_record","geo_uf":"SP"} if kpi=="KPI-31" else {}
            for row in service.result(kpi,*args,**opts):
                row["coverage"]={k:v for k,v in row.get("coverage",{}).items() if k not in {
                   "known_invalid","censored","outside_start","repeated_sellers","zero_offset",
                   "no_agreement","outside_observation","zero","unknown"}}
                row["evidence_table"]=evidence.get(kpi)
                stats.append(row)
        log_json(output/"metrics.json",stats)
        log_json(output/"run_context.json",dict(release_key=store.release,postgresql_version_num=store.server,
             snapshot="REPEATABLE READ READ ONLY",source_sha256=INPUT,asset_admin_boundaries_sha256=MAP_SHA,
             configuration=CONFIG,emitted_rows={k:len(v) for k,v in tables.items()},
             geo_reference_verification=revalidated,medoid_scope=medoid_report,
             original_phase05_candidate="exact archive verified; see phase05_frozen_gate.json"))
        if performance:
            plans={}
            for name,params in (("leads",dict(start=None,end=None,origin=None,landing=None)),
                     ("followup",followup_params()),("territory",dates),("geo_pairs",dates)):
                x=read_relation(store,name,explain=True,**params)
                y=x["Plan"]
                plans[name]={"planning_ms":x["Planning Time"],"execution_ms":x["Execution Time"],
                      "rows":y["Actual Rows"],"buffers_hit":y.get("Shared Hit Blocks"),"buffers_read":y.get("Shared Read Blocks"),"plan":x}
            log_json(output/"performance.json",dict(platform=platform.platform(),python=platform.python_version(),
                     cache="plans after analytics",raw_reference_process_maxrss_native_units=raw_geo_peak_rss,
                     raw_reference_memory_note="Linux KiB; POSIX native units elsewhere; unavailable on Windows",
                     raw_reference_elapsed_s=raw_geo_elapsed,elapsed_without_figures_s=round(perf_counter()-began,3),
                     query_timings=store.timings,plans=plans))
    charts(output/"figures",tables)
    print(f"Phase 06 generated {len(tables)} aggregate tables in {perf_counter()-began:.3f}s")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=ROOT/"reports/phase06")
    p.add_argument("--zip",type=Path,required=True)
    p.add_argument("--performance",action="store_true")
    args=p.parse_args()
    run(args.out,args.zip,args.performance)
