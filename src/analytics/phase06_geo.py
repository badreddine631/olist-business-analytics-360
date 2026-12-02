"""Offline representation sensitivity. Never persists private coordinates or CEPs."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from io import TextIOWrapper
from math import asin, cos, radians, sin, sqrt
from statistics import median
from zipfile import ZipFile

import numpy as np

from scripts.phase03.source import file_sha, checked_members
from scripts.phase03.typing_rules import normalized_city
from scripts.phase04.__main__ import INPUT
from .contracts import UFS, ratio
from .phase05 import band, grouped, quantiles
from .phase05_reports import publish, discharge_small
from .phase06 import CONFIG

RADIUS=6371.0088
MINIMUM=CONFIG["min_contributors"]
REGIONS={uf:region for region,ufs in {
    "Norte":"AC AM AP PA RO RR TO",
    "Nordeste":"AL BA CE MA PB PE PI RN SE",
    "Centro-Oeste":"DF GO MS MT",
    "Sudeste":"ES MG RJ SP",
    "Sul":"PR RS SC",
}.items() for uf in ufs.split()}


@lru_cache(maxsize=16384)
def distance(a,b):
    if a==b:
        return 0.0
    x,y=radians(a[0]),radians(b[0])
    dlon=radians(b[1]-a[1])
    square=sin((y-x)/2)**2+cos(x)*cos(y)*sin(dlon/2)**2
    return 2*RADIUS*asin(min(1,sqrt(max(0,square))))


def valid_point(pt):
    return pt is not None and -34<=pt[0]<=6 and -74<=pt[1]<=-25


def prefix(token):
    token=token.strip()
    return token.zfill(5) if token.isascii() and token.isdigit() and len(token)<=5 else None


def majority(values,denominator):
    grouped=Counter(values)
    key,frequency=grouped.most_common(1)[0]
    return key if 2*frequency>denominator else None


def choose_reference(tuples):
    if not tuples:
        return None,None,(),None,None
    state=majority((r[0] for r in tuples),len(tuples))
    if state is None:
        return None,None,(),None,None
    region=[(label,point) for s,label,point in tuples if s==state]
    city=majority((r[0] for r in region),len(region))
    points=tuple(sorted({p for label,p in region if city is None or label==city}))
    center=(median(p[0] for p in points),median(p[1] for p in points))
    observed=min(points,key=lambda point:(distance(point,center),point))
    return state,city,points,center,observed


def quantile_float(values,p):
    buf=sorted(values)
    pos=(len(buf)-1)*p
    low=int(pos)
    return buf[low]+(pos-low)*(buf[min(low+1,len(buf)-1)]-buf[low])


def medoid(points):
    """True great-circle medoid, evaluating all pairs in the supplied candidate set."""
    rad=np.radians(np.asarray(points,dtype=np.float64))
    la,lo=rad[:,0],rad[:,1]
    dlat=la[:,None]-la[None,:]
    dlon=lo[:,None]-lo[None,:]
    h=np.sin(.5*dlat)**2+np.cos(la)[:,None]*np.cos(la)[None,:]*np.sin(.5*dlon)**2
    total=(2*RADIUS*np.arcsin(np.sqrt(np.clip(h,0,1)))).sum(axis=1)
    # Exact sums can differ by machine epsilon, so ties use 1e-10 km and lexical point.
    lowest=float(total.min())
    best=min((pt for pt,value in zip(points,total,strict=True) if value<=lowest+1e-10))
    return best


def raw_references(path):
    if file_sha(path)!=INPUT:
        raise ValueError("Phase 06 requires the original source archive")
    rows=Counter()
    tuples=defaultdict(set)
    worldwide=defaultdict(set)
    with ZipFile(path) as archive:
        members=checked_members(archive)
        [geo]=[r for r in members if r.filename.endswith("/olist_geolocation_dataset.csv")]
        with archive.open(geo) as source:
            for row in csv.DictReader(TextIOWrapper(source,encoding="utf-8-sig",newline="")):
                key=prefix(row["geolocation_zip_code_prefix"])
                if key is None:
                    continue
                rows[key]+=1
                try:
                    point=float(row["geolocation_lat"]),float(row["geolocation_lng"])
                except ValueError:
                    continue
                if not (-90<=point[0]<=90 and -180<=point[1]<=180):
                    continue
                worldwide[key].add(point)
                state=row["geolocation_state"].strip()
                if state in UFS:
                    tuples[key].add((state,normalized_city(row["geolocation_city"].strip()),point))
    references={}
    for key,n in sorted(rows.items()):
        state,city,points,center,chosen=choose_reference(tuples[key])
        p90=quantile_float((distance(chosen,p) for p in points),.9) if points else None
        median_p90=quantile_float((distance(center,p) for p in points),.9) if points else None
        quality=("no_valid_point" if not tuples[key] else "no_majority_uf" if state is None else
                 "dispersed" if p90>25 else "heuristic_outside" if not valid_point(chosen) else "usable")
        references[key]=dict(state=state,city=city,chosen=chosen,center=center,p90=p90,median_p90=median_p90,
                             quality=quality,points=points,source_rows=n,distinct_points=len(worldwide[key]))
    return references


def validate_approved(references,rows):
    """Rebuild official chosen references, allowing double rounding in p90 only."""
    if len(references)!=len(rows):
        raise AssertionError("Reference prefix inventory diverges")
    max_error=0.0
    tie_points=0
    for sql in rows:
        key=sql["zip_prefix"]
        r=references[key]
        chosen=(sql["latitude"],sql["longitude"]) if sql["latitude"] is not None else None
        a=(sql["state"],sql["city_normalized"],sql["geo_quality"],sql["source_rows"],sql["distinct_points"])
        b=(r["state"],r["city"],r["quality"],r["source_rows"],r["distinct_points"])
        if a!=b:
            raise AssertionError("Rebuilt reference state or quality diverges")
        if chosen!=r["chosen"]:
            if chosen not in r["points"] or abs(distance(chosen,r["center"])-distance(r["chosen"],r["center"]))>1e-10:
                raise AssertionError("Rebuilt reference choice diverges")
            tie_points+=1
        if r["p90"] is not None:
            err=abs(r["p90"]-sql["p90_distance_km"])
            if err>1e-8 and chosen==r["chosen"]:
                raise AssertionError("Rebuilt dispersion diverges")
            if chosen==r["chosen"]:
                max_error=max(max_error,err)
        # Shared threshold runs always use the precise PostgreSQL-approved point.
        r["chosen"]=chosen
        r["p90"]=sql["p90_distance_km"]
    return dict(references=len(rows),near_tie_choices=tie_points,dispersion_max_error_km=max_error,
                dispersion_tolerance_km=1e-8,retained_anchor="PostgreSQL-approved observed point")


def sample_medoids(refs):
    strata=defaultdict(list)
    candidates=0
    excluded=0
    for key,row in refs.items():
        n=len(row["points"])
        if n<2 or not valid_point(row["chosen"]):
            continue
        candidates+=1
        if n>CONFIG["geo_medoid_max_candidates"]:
            excluded+=1
            continue
        bin="02–09" if n<10 else "10–49" if n<50 else "50+"
        spread="≤1 km" if row["p90"]<=1 else ">1 km"
        token=sha256(f"{CONFIG['geo_medoid_seed']}:{key}".encode()).digest()
        strata[(row["state"],bin,spread)].append((token,key))
    selected=[(group,key) for group,members in sorted(strata.items())
              for _,key in sorted(members)[:CONFIG["geo_medoid_per_stratum"]]]
    observed={}
    distances=[]
    for group,key in selected:
        r=refs[key]
        pt=medoid(r["points"])
        observed[key]=pt
        distances.append(dict(uf=group[0],size=group[1],dispersion=group[2],drift=distance(pt,r["chosen"]),
                        median_drift=distance(r["center"],r["chosen"]),candidate_points=len(r["points"])))
    return observed,distances,dict(strata=len(strata),sample=len(selected),candidate_prefixes=candidates,
                                  outside_max=excluded,candidate_pair_operations=sum(r["candidate_points"]**2 for r in distances))


def evaluated(row,refs,threshold,method="observed",medoids=None,strict_city=False):
    a=refs.get(row["buyer_prefix"])
    b=refs.get(row["seller_prefix"])
    if not a or not b:
        return None
    if row["buyer_state"]!=a["state"] or row["seller_state"]!=b["state"] or a["state"] is None or b["state"] is None:
        return None
    if strict_city and (not a["city"] or not b["city"] or
       a["city"]!=normalized_city(row["buyer_city"]) or b["city"]!=normalized_city(row["seller_city"])):
        return None
    if method=="median":
        p1,p2=a["center"],b["center"]
        b1,b2=a["median_p90"],b["median_p90"]
    else:
        p1,p2=a["chosen"],b["chosen"]
        b1,b2=a["p90"],b["p90"]
    if not valid_point(p1) or not valid_point(p2) or b1 is None or b2 is None or max(b1,b2)>threshold:
        return None
    if medoids is not None:
        p1=medoids.get(row["buyer_prefix"],p1)
        p2=medoids.get(row["seller_prefix"],p2)
    return distance(p1,p2)


def summarize_items(rows):
    valid=[r for r in rows if r["variant_distance"] is not None]
    common=[r for r in valid if r["distance_state"]=="usable"]
    unavailable=[r for r in rows if r["variant_distance"] is None]
    durations={r["order_id"]:r["duration_seconds"] for r in valid if r["seller_count"]==1 and r["duration_seconds"] is not None}
    sum_money=lambda scope,field:sum((r[field] for r in scope if r[field] is not None and r[field]>=0),Decimal(0))
    return dict(contributors=len({r["buyer_id"] for r in rows if r["buyer_id"]}),lines=len(rows),
                usable=len(valid),usable_share=ratio(len(valid),len(rows)),common=len(common),
                original_usable=sum(r["distance_state"]=="usable" for r in rows),
                original_only=sum(r["distance_state"]=="usable" for r in unavailable),
                new_only=len(valid)-len(common),gmv_all=sum_money(rows,"price"),freight_all=sum_money(rows,"freight_value"),
                gmv_usable=sum_money(valid,"price"),freight_usable=sum_money(valid,"freight_value"),
                freight_without_distance=sum_money(unavailable,"freight_value"),
                mono_delivery_n=len(durations),
                **{f"distance_{k}":v for k,v in quantiles(r["variant_distance"] for r in valid).items()},
                **{f"common_delta_{k}":v for k,v in quantiles(r["variant_distance"]-r["cep_distance_km"] for r in common).items()},
                **{f"freight_{k}":v for k,v in quantiles(r["freight_value"] for r in valid).items()},
                **{f"mono_delivery_hours_{k}":v for k,v in quantiles(Decimal(v)/3600 for v in durations.values()).items()})


def geo_sensitivity(items,references):
    meds,sample,med_report=sample_medoids(references)
    dataset=[]
    for variant,limit,method,city in (
        ("observed_10",10,"observed",False),("observed_25",25,"observed",False),
        ("observed_50",50,"observed",False),("median_25",25,"median",False),
        ("observed_25_city",25,"observed",True),("medoid_hybrid_sample",25,"observed",False)
    ):
        scoped=items if variant!="medoid_hybrid_sample" else [r for r in items if
                            r["buyer_prefix"] in meds or r["seller_prefix"] in meds]
        annotated=[]
        for row in scoped:
            d=evaluated(row,references,limit,method,meds if variant=="medoid_hybrid_sample" else None,city)
            if variant=="observed_25":
                original=row["cep_distance_km"] if row["distance_state"]=="usable" else None
                if (d is None)!=(original is None) or d is not None and abs(d-original)>1e-7:
                    raise AssertionError("Approved geography does not reproduce")
                d=original
            annotated.append(dict(row,variant_distance=d))
        axes={"total":lambda r:"global","buyer_uf":lambda r:r["buyer_state"] or "unknown",
              "buyer_region":lambda r:REGIONS.get(r["buyer_state"],"unknown"),
              "seller_uf":lambda r:r["seller_state"] or "unknown",
              "seller_region":lambda r:REGIONS.get(r["seller_state"],"unknown"),
              "band":lambda r:band(r["variant_distance"],[0,50,200,500,1000,2000])}
        for scope,key in axes.items():
            raw=[dict(variant=variant,threshold_km=limit,scope=scope,label=label,**summarize_items(rows))
                 for label,rows in grouped(annotated,key).items()]
            masked=publish(raw)
            if scope!="total":
                masked=discharge_small(masked,[("new_only","original_only","common","original_usable"),
                       ("usable","usable_share","distance_p50","distance_p90","freight_p50","freight_p90",
                         "gmv_usable","freight_usable","freight_without_distance")])
            dataset.extend(masked)
    med_tab=[]
    for scope,groups in (("all",{"sample":sample}),("candidate_size",grouped(sample,lambda r:r["size"])),
                         ("dispersion",grouped(sample,lambda r:r["dispersion"]))):
        for label,rows in groups.items():
            if len(rows)>=MINIMUM:
                med_tab.append(dict(scope=scope,label=label,n=len(rows),
                    **{f"from_observed_{k}":v for k,v in quantiles(r["drift"] for r in rows).items()},
                    **{f"median_from_observed_{k}":v for k,v in quantiles(r["median_drift"] for r in rows).items()}))
    return {"geo_sensitivity":dataset,"geo_medoid_sample":med_tab},med_report
