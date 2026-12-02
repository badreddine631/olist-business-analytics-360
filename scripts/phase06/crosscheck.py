"""Independently reconcile B2B and geographic evidence with the original ZIP."""
import argparse
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

from scripts.phase04.__main__ import EXPECTED,INPUT,log_json
from src.analytics.store import open_store
from src.analytics.contracts import configured_window
from src.analytics.phase06 import lead_rows,followup_params,read_relation,conversion,cycles,day
from src.analytics.phase06_geo import medoid
from scripts.phase05.oracle import cents,distance_pair,postcode,spherical
from .oracle import (archive_guard,lead_data,date_contact,timing,funnel,read_commerce,territory,
                      follow,all_references,coverage_by_side,medoid_reference)


def check(ok,tag):
    if not ok:
        raise AssertionError("CSV disagreement: "+tag)


def money(amount):
    return None if amount is None else int(100*amount)


def verify(store,source):
    archive_guard(source)
    window=configured_window()
    with ZipFile(source) as archive:
        guards=lead_data(archive)
        leads,deals=guards
        customers,sellers,facts,items,purchases,activity=read_commerce(archive,window.start,window.end)
        refs,raw_geo=all_references(archive)
    actual=lead_rows(store)
    check(len(leads)==len(actual)==8000 and len(deals)==842,"lead and agreement inventory")
    for a in actual:
        raw=leads[a["mql_id"]]
        d=deals.get(a["mql_id"])
        won,state=timing(raw,d)
        revenue=cents(d["declared_monthly_revenue"]) if d else None
        revenue_state=("missing" if revenue is None else "positive_observed" if revenue>0 else
                       "negative" if revenue<0 else "zero_observed") if d else None
        check((a["won_at"],a["deal_timing_state"],a["first_contact_on"],a["origin"],a["landing_page_id"],
               a["declared_revenue_state"],a["has_deal"])==
              (won,state,date_contact(raw),raw["origin"] or None,raw["landing_page_id"] or None,revenue_state,bool(d)),"lead facts")
    groups=defaultdict(list)
    for row in actual:
        month=row["first_contact_on"].replace(day=1)
        for label in ((month,"all"),(month,row["origin"] or "unknown"),(None,row["origin"] or "unknown")):
            groups[label].append(row)
    tested=0
    for label,rows in groups.items():
        raw={r["mql_id"]:leads[r["mql_id"]] for r in rows}
        for cutoff in (date(2018,11,1),date(2018,7,1)):
            for h in (30,60,90):
                for maturity in (None,90):
                    expected=funnel(raw,deals,cutoff,h,maturity)
                    got=conversion(rows,h,cutoff,maturity)
                    check(all(v==got[k] for k,v in expected.items()),"cohort/origin/horizon/censoring")
                    tested+=1
        valid=[]
        for key in raw.keys()&deals.keys():
            event,state=timing(raw[key],deals[key])
            if state=="valid" and event.date()<date(2018,11,1):
                valid.append((event.date()-date_contact(raw[key])).days)
        valid.sort()
        def interpolate(p):
            if not valid:
                return None
            location=Decimal(len(valid)-1)*p
            i=int(location)
            return valid[i]+(location-i)*(valid[min(i+1,len(valid)-1)]-valid[i])
        observed=cycles(rows,day("deal_observation_end"))
        check((observed["valid"],observed["p50"],observed["p90"])==
              (len(valid),interpolate(Decimal(".5")),interpolate(Decimal(".9"))),"cycle quantiles")
    db_follow=read_relation(store,"followup",**followup_params())
    last=max(r[0] for r in purchases.values() if r[0] is not None)
    for row in db_follow:
        key=row["mql_id"]
        cut={"principal":datetime(2018,9,1),"prudent":datetime(2018,8,1),
             "technical":last,"all_states":datetime(2018,9,1)}[row["variant"]]
        expected=follow(leads[key],deals[key],sellers,activity,row["days"],cut,datetime(2017,2,1),row["variant"]=="all_states")
        got=(row["seller_id_linked"],row["window_state"],row["post_orders"],row["post_lines"],money(row["gmv"]),
             row["first_at"],tuple(row["pairs"] or ()))
        check(cut==row["cutoff"] and got==expected,"agreement grain events, money and cutoff")
        if row["first_at"] is not None:
            days=Decimal((row["first_at"]-row["won_at"]).total_seconds())/86400
            check(abs(days-row["offset_days"])<Decimal("1e-13"),"offset")
    t=territory(sellers,facts,items)
    sql_territory=read_relation(store,"territory",start=window.start,end=window.end)
    for row in sql_territory:
        r=t[row["side"],row["label"]]
        comps=(row["units"],money(row["gmv"]),money(row["freight"]),row["active_sellers"],row["associated_orders"])
        check(comps==(r["units"],r["gmv"],r["freight"],len(r["sellers"]),len(r["associated"])),"territorial amounts/grain")
        if row["side"]!="seller":
            check((row["buyers"],row["orders"])==(len(r["buyers"]),len(r["orders"])),"persistent buyers by UF")
    raw_coverage=coverage_by_side(customers,sellers,refs)
    geo=read_relation(store,"geo_population")
    for row in geo:
        r=raw_coverage[row["side"],row["uf"]]
        check(all(r[k]==v for k,v in row.items() if k not in ("side","uf")),"independent territory reference coverage")
    check(len(refs)==len(read_relation(store,"geo_reference_check")),"all reference keys")
    sql_items={(r["order_id"],r["order_item_id"]):r for r in read_relation(store,"geo_pairs",start=window.start,end=window.end)}
    check(len(items)==len(sql_items),"one geographic row per observed item")
    match=0
    maxerr=0
    choices=sorted(items,key=lambda k:sha256(f"phase06-audit:{k[0]}:{k[1]}".encode()).digest())[:512]
    for key in choices:
        customer=facts[key[0]]
        seller=sellers[items[key][0]]
        a=(customer["customer_state"],postcode(customer["customer_zip_code_prefix"]))
        b=(seller["seller_state"],postcode(seller["seller_zip_code_prefix"]))
        state,value=distance_pair(a,b,refs)
        row=sql_items[key]
        check(row["distance_state"]==state,"sample distance exclusions")
        if value is not None:
            err=abs(value-row["cep_distance_km"])
            check(err<1e-7,"sample distances")
            match+=1
            maxerr=max(maxerr,err)
        else:
            check(row["cep_distance_km"] is None,"null distance")
    medoid_keys=sorted((k for k,v in raw_geo.items() if 2<=len(v)<=120),
                        key=lambda k:sha256(("phase06-audit-medoid:"+k).encode()).digest())[:49]
    medoid_pass=0
    for key in medoid_keys:
        expected,candidates=medoid_reference(raw_geo[key])
        if expected is not None:
            observed=medoid(candidates)
            delta=abs(sum(spherical(observed,q) for q in candidates)-sum(spherical(expected,q) for q in candidates))
            check(delta<1e-8,"exact medoid objective in audit sample")
            medoid_pass+=1
    return dict(status="PASS",release_key=store.release,source_sha256=INPUT,lead_records=len(leads),deals=len(deals),
                link_present=sum(1 for x in deals.values() if x["seller_id"] in sellers),
                lead_scope_tests=tested,followup_agreement_windows=len(db_follow),territorial_cells=len(sql_territory),
                geographic_records=len(customers)+len(sellers),geographic_reference_prefixes=len(refs),
                geographic_coverage_cells=len(geo),geographic_item_sample=len(choices),geographic_sample_valid=match,
                geographic_max_error_km=maxerr,geographic_distance_tolerance_km=1e-7,independent_medoid_sample=medoid_pass,
                cent_tolerance=0,count_tolerance=0,offset_absolute_days_tolerance="1e-13")


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--zip",required=True,type=Path)
    arg.add_argument("--out",required=True,type=Path)
    a=arg.parse_args()
    start=perf_counter()
    with open_store(expected_release=EXPECTED) as store:
        result=verify(store,a.zip)
    log_json(a.out,result)
    print(f"PASS independent Phase 06 CSV/PostgreSQL in {perf_counter()-start:.3f}s")
