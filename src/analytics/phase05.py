"""Logistics, review and seller measures on approved PostgreSQL grains."""

from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from time import perf_counter
import json

from scripts.phase03.db import query_rows

from .contracts import CATALOG, ROOT, UFS, Filters, ratio
from .service import Metrics
from .store import Store

CONFIG = json.loads((ROOT / "config/phase05.json").read_text(encoding="utf-8"))
SQL = ROOT / "sql/phase05"
NEW_IDS = frozenset(f"KPI-{i:02}" for i in (5,8,24,25,26,27,28,31,32,35,36,47,49))
REUSED = frozenset(f"KPI-{i:02}" for i in (1,2,11,12,15))
APPROVAL = frozenset(("approved","invoiced","processing","shipped","delivered"))
PREPARATION = frozenset(("shipped","delivered"))
DELIVERED = frozenset(("delivered",))
STAGES = {
    "approval":("purchased_at","approved_at",APPROVAL),
    "preparation":("approved_at","carrier_at",PREPARATION),
    "transit":("carrier_at","delivered_at",DELIVERED),
    "delivery":("purchased_at","delivered_at",DELIVERED),
}
ZERO = Decimal(0)


def rows_for(store,query,window=None,filters=Filters(),*,explain=False,**extra):
    if query not in ("orders","items","reviews","geo"):
        raise ValueError("Unknown Phase 05 relation")
    params = Store.params(window,filters,**extra) if window else extra
    key=("phase05:"+query,tuple(sorted(params.items())))
    if not explain and key in store.cache:
        return store.cache[key]
    statement=(SQL/f"{query}.sql").read_text(encoding="utf-8")
    if explain:
        if filters.present() or extra:
            raise ValueError("Explain a public default request")
        return store.connection.execute("EXPLAIN (ANALYZE,BUFFERS,FORMAT JSON) "+statement,params).fetchone()[0][0]
    start=perf_counter()
    rows=query_rows(store.connection,statement,params)
    store.cache[key]=rows
    store.timings.append(dict(query=query,elapsed_s=round(perf_counter()-start,6),rows=len(rows)))
    return rows


def order_class(order):
    count=order["seller_count"] or 0
    return "none" if count==0 else "mono" if count==1 else "multi"


def quantiles(data, fractions=("0.5","0.9")):
    values=sorted(Decimal(str(v)) for v in data if v is not None)
    with localcontext() as context:
        context.prec=38
        stats={}
        for fraction in fractions:
            p=Decimal(fraction)
            i=p*(len(values)-1)
            base=int(i)
            stats[f"p{int(p*100)}"]=(values[base]+(i-base)*(values[min(base+1,len(values)-1)]-values[base])
                                    if values else None)
    return stats


def latency(rows,stage):
    start,end,statuses=STAGES[stage]
    counts=Counter()
    values=[]
    for order in rows:
        if order["status"] not in statuses:
            counts["other_state"]+=1
        elif order[start] is None or order[end] is None:
            counts["missing"]+=1
        elif order[f"{stage}_seconds"] is None:
            counts["inverted"]+=1
        else:
            values.append(order[f"{stage}_seconds"])
    hours=[Decimal(v)/3600 for v in values]
    return dict(headers=len(rows),candidate=len(rows)-counts["other_state"],valid=len(values),
                other_state=counts["other_state"],missing=counts["missing"],inverted=counts["inverted"],
                zero=values.count(0),coverage=ratio(len(values),len(rows)-counts["other_state"]),
                **quantiles(hours,(".25",".5",".75",".9",".95")))


def delivered(rows):
    return [r for r in rows if r["status"]=="delivered"]


def promise(rows):
    eligible=[x for x in rows if x["late_by_day"] is not None]
    both=[x for x in eligible if x["late_by_timestamp"] is not None]
    comparison=Counter((r["late_by_day"],r["late_by_timestamp"]) for r in both)
    calendar=Counter((r["delivered_at"].date()-r["promised_at"].date()).days for r in eligible)
    counts=Counter()
    for row in rows:
        if row["status"]!="delivered":
            counts["other_state"]+=1
        elif row["delivered_at"] is None or row["promised_at"] is None:
            counts["missing"]+=1
        elif row["late_by_day"] is None:
            counts["inverted"]+=1
    n=sum(r["late_by_day"] for r in eligible)
    n1=sum(r["late_by_timestamp"] for r in both)
    n0=sum(r["late_by_day"] for r in both)
    return dict(headers=len(rows),delivered=len(rows)-counts["other_state"],missing=counts["missing"],
                inverted=counts["inverted"],eligible=len(eligible),eligible_hour=sum(r["late_by_timestamp"] is not None for r in rows),
                joint=len(both),late=n,early=sum(v for k,v in calendar.items() if k<0),same_day=calendar[0],
                rate=ratio(n,len(eligible)),joint_late_day=n0,joint_late_hour=n1,hour_rate=ratio(n1,len(both)),
                delta_hour_minus_day_pp=(ratio(100*(n1-n0),len(both))),
                day0_hour0=comparison[(False,False)],day0_hour1=comparison[(False,True)],
                day1_hour0=comparison[(True,False)],day1_hour1=comparison[(True,True)],
                non_midnight=sum("promise_non_midnight" in r["order_quality_flags"] for r in rows),
                **{f"late_days_{k}":v for k,v in quantiles([k for k,n_val in calendar.items() if k>0
                                                          for _ in range(n_val)]).items()})


def score_stats(rows,key):
    scores=[r[key] for r in rows if r[key] is not None]
    tally=Counter(scores)
    return dict(score_valid=len(scores),score_sum=sum(scores) if scores else None,mean=ratio(sum(scores),len(scores)),
                low= tally[1]+tally[2],**{f"score_{s}":tally[s] for s in range(1,6)})


def reviews_orders(rows):
    base=delivered(rows)
    latest=score_stats(base,"order_review_score")
    coverage=sum(r["review_rows"]>0 for r in base)
    same=[r for r in base if r["order_review_score"] is not None]
    return dict(orders=len(base),with_review=coverage,missing_review=len(base)-coverage,
                review_rows=sum(r["review_rows"] for r in base),covered_without_valid_score=coverage-latest["score_valid"],
                review_coverage=ratio(coverage,len(base)),eligible_score_coverage=ratio(latest["score_valid"],len(base)),
                first_mean=ratio(sum(r["review_alt_first"] for r in same),len(same)),
                all_eligible_mean=ratio(sum((r["review_alt_mean"] for r in same),ZERO),len(same)),**latest)


def reviews_individual(rows):
    valid=[r for r in rows if r["score_valid"]]
    title=sum(r["title_present"] for r in rows)
    message=sum(r["message_present"] for r in rows)
    any_text=sum(r["title_present"] or r["message_present"] for r in rows)
    return dict(review_rows=len(rows),title_present=title,message_present=message,any_present=any_text,
                any_share=ratio(any_text,len(rows)),timing_valid=sum(r["created_at"] is not None and
                    r["answered_at"] is not None and r["answered_at"]>=r["created_at"] for r in rows),
                **score_stats(valid,"review_score"))


def gap(rows):
    result={}
    for flag,side in ((True,"late"),(False,"not_late")):
        arm=[r for r in rows if r["late_by_day"] is flag]
        stats=score_stats(arm,"order_review_score")
        result.update({f"{side}_{k}":v for k,v in stats.items()})
        result[f"{side}_eligible"]=len(arm)
        result[f"{side}_missing_review"]=sum(not r["review_rows"] for r in arm)
        result[f"{side}_covered_no_score"]=sum(r["review_rows"]>0 and r["order_review_score"] is None for r in arm)
        result[f"{side}_coverage"]=ratio(stats["score_valid"],len(arm))
    adequate=all(result[f"{s}_score_valid"]>=CONFIG["min_stat_per_arm"] for s in ("late","not_late"))
    result["gap"]=result["late_mean"]-result["not_late_mean"] if adequate else None
    return result


def band(distance,edges):
    if distance is None:
        return "unknown"
    if distance==0:
        return "0"
    for lower,upper in zip(edges,edges[1:]):
        if distance<upper:
            return f"{lower:04d}–<{upper:04d}"
    return f"{edges[-1]:04d}+"


def applicable_distance(row):
    return row["cep_distance_km"] if row["distance_state"]=="usable" else None


def amounts(rows):
    prices=[r["price"] for r in rows if r["price"] is not None and r["price"]>=0]
    freight=[r["freight_value"] for r in rows if r["freight_value"] is not None and r["freight_value"]>=0]
    return dict(item_rows=len(rows),associated_orders=len({r["order_id"] for r in rows}),
                priced_rows=len(prices),freight_valid=len(freight),
                gmv=sum(prices,ZERO) if prices else None,freight=sum(freight,ZERO) if freight else None)


def distance_stats(rows):
    distances=[applicable_distance(r) for r in rows]
    usable=sum(v is not None for v in distances)
    result=amounts(rows)
    result.update(usable=usable,coverage=ratio(usable,len(rows)),
                  **{f"distance_{k}":v for k,v in quantiles(distances).items()},
                  **{f"freight_{k}":v for k,v in quantiles(r["freight_value"] for r in rows
                                                 if r["freight_value"] is not None and r["freight_value"]>=0).items()})
    return result


def grouped(rows,key):
    groups=defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return dict(sorted(groups.items(),key=lambda item:str(item[0])))


def seller_profiles(orders,items):
    groups=grouped(items,lambda r:r["seller_id"])
    linked=defaultdict(list)
    by_order={r["order_id"]:r["seller_id"] for r in items}
    for order in delivered(orders):
        if order_class(order)=="mono" and order["order_id"] in by_order:
            linked[by_order[order["order_id"]]].append(order)
    return {seller:{**amounts(lines),**seller_quality(linked[seller]),
                   "active_months":len({r["purchase_on"].replace(day=1) for r in lines})}
            for seller,lines in groups.items()}


def seller_quality(rows):
    valid=[r["order_review_score"] for r in rows if r["order_review_score"] is not None]
    flags=[r["late_by_day"] for r in rows if r["late_by_day"] is not None]
    return dict(mono=len(rows),review_n=len(valid),review_sum=sum(valid),promised_n=len(flags),late_n=sum(flags))


def scorecard(profile,minimum=30,late_weight=50):
    if min(profile["review_n"],profile["promised_n"])<minimum:
        return None
    quality=(ratio(profile["review_sum"],profile["review_n"])-1)/4
    delivery=1-ratio(profile["late_n"],profile["promised_n"])
    return late_weight*delivery+(100-late_weight)*quality


def incompatible(code,filters):
    allowed={"uf"}
    if code in {"KPI-05","KPI-08","KPI-24","KPI-25","KPI-26","KPI-28","KPI-32"}:
        allowed|={"seller","category","product"}
    if code in {"KPI-35","KPI-47"}:
        allowed.add("seller")
    if code in {"KPI-24","KPI-27","KPI-49"} or filters.status=="delivered":
        allowed.add("status")
    if code=="KPI-31":
        allowed=set()
    return {key:"incompatible_filter" for key in filters.present().keys()-allowed}


class OperationsMetrics:
    """Compose historical Metrics without altering its interface or filters."""

    def __init__(self,store):
        self.store=store

    def result(self,code,window=None,filters=Filters(),*,geo_uf=None,side=None):
        if code in REUSED:
            return Metrics(self.store).result(code,window,filters)
        if code not in NEW_IDS:
            raise ValueError("Metric outside Phase 05")
        if code=="KPI-31":
            if geo_uf is not None and geo_uf not in UFS|{"unknown"} or side not in {None,"customer_record","seller"}:
                raise ValueError("Invalid geographic filter")
        elif window is None:
            raise ValueError("Purchase metric requires an explicit window")
        elif geo_uf is not None or side is not None:
            raise ValueError("Geo filters require KPI-31")
        rejected=incompatible(code,filters)
        if code=="KPI-31" and window is not None:
            rejected["window"]="non_temporal_population"
        applied={key:value for key,value in filters.present().items() if key not in rejected}
        if geo_uf:
            applied["geo_uf"]=geo_uf
        if side:
            applied["side"]=side
        contract=CATALOG[code]
        metadata=dict(metric_id=code,metric_version=CONFIG["metric_version"],release_key=self.store.release,
                      period=window.record() if window else None,attribution="fecha civil de compra" if window else "registro GEO",
                      population="diagnostic_status" if code in {"KPI-27","KPI-49"} and
                          filters.status not in {None,"delivered"} else contract["population"],
                      unit=contract["unit"],source=contract["source"],
                      query="sql/phase05 + src.analytics.phase05.OperationsMetrics",
                      exclusions=contract["null_exclusion"],warnings=contract["limitation"],
                      applied_filters=applied,rejected_filters=rejected)
        def record(value=None,numerator=None,denominator=None,detail=None,reason=None):
            return dict(metadata,value=value,numerator=numerator,denominator=denominator,n=denominator,
                        coverage=detail or {},attribution_grain="associated_orders_nonadditive" if filters.item_scoped()
                           and code in {"KPI-05","KPI-08","KPI-24","KPI-25","KPI-26"} else "contractual",
                        state="incompatible_filter" if rejected else "available" if value is not None
                        else "unavailable",reason_nd=reason if value is None else None)
        if rejected:
            return [record(reason="Filtro fuera del grano aprobado")]
        if code=="KPI-31":
            result=rows_for(self.store,"geo",side=side,geo_uf=geo_uf)
            return [record(ratio(r["usable_matched"],r["population"]),r["usable_matched"],r["population"],r)
                    for r in result]
        if code in {"KPI-27","KPI-49"}:
            r=reviews_individual([row for row in rows_for(self.store,"reviews",window,filters)
                              if filters.status is not None or row["status"]=="delivered"])
            d,n=(r["score_valid"],r["score_sum"]) if code=="KPI-27" else (r["review_rows"],r["any_present"])
            return [record(ratio(n,d),n,d,r,"Sin reseñas válidas para el alcance")]
        items=rows_for(self.store,"items",window,filters) if code in {"KPI-28","KPI-32","KPI-35","KPI-47"} else None
        if code=="KPI-32":
            r=distance_stats(items)
            return [record(r["distance_p50"],None,r["usable"],r,"Sin distancia usable")]
        if code=="KPI-28":
            return [record(r["gmv"],r["gmv"],1,r,"Sin líneas con importe válido") for r in (amounts(items),)]
        orders=rows_for(self.store,"orders",window,filters)
        if code=="KPI-24":
            return [record(r["p50"],None,r["valid"],{"stage":stage,**r},"Sin pares de eventos válidos")
                    for stage in STAGES for r in (latency(orders,stage),)]
        if code in {"KPI-08","KPI-26"}:
            r=reviews_orders(orders)
            d,n=(r["orders"],r["with_review"]) if code=="KPI-08" else (r["score_valid"],r["score_sum"])
            return [record(ratio(n,d),n,d,r,"Sin pedidos o puntuaciones elegibles")]
        if code in {"KPI-05","KPI-25"}:
            r=promise(orders)
            d,n=(r["eligible"],r["late"]) if code=="KPI-05" else (r["joint"],r["joint_late_hour"])
            return [record(ratio(n,d),n,d,r,"Sin promesas elegibles")]
        if code=="KPI-36":
            r=gap(orders)
            return [record(r["gap"],{"late":r["late_score_sum"],"not_late":r["not_late_score_sum"]},
                           {"late":r["late_score_valid"],"not_late":r["not_late_score_valid"]},r,
                           "Menos de 30 puntuaciones de pedido en algún brazo")]
        mono=[r for r in delivered(orders) if order_class(r)=="mono"]
        r=seller_quality(mono)
        d,n=(r["review_n"],r["review_sum"]) if code=="KPI-35" else (r["promised_n"],r["late_n"])
        return [record(ratio(n,d) if code=="KPI-47" or d>=CONFIG["main_minimum"] else None,n,d,r,
                       "Sin pares de promesa válidos o sin mínimo de 30 puntuaciones")]
