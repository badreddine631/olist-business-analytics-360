"""Aggregate evidence for the fixed CO-01 operational reports."""

from collections import Counter
from decimal import Decimal

from .calculations import suppress_partition
from .contracts import ratio
from .phase05 import (
    CONFIG, STAGES, applicable_distance, amounts, band, delivered, distance_stats, gap, grouped,
    latency, order_class, promise, quantiles, reviews_individual, reviews_orders, rows_for,
    scorecard, seller_profiles,
)

MINIMUM=CONFIG["min_contributors"]


def month(row):
    return row["purchase_on"].replace(day=1)


def contributors(rows):
    return len({r.get("buyer_id") for r in rows if r.get("buyer_id") is not None})


def publish(rows):
    """Suppress small groups and a companion within the same disjoint partition."""
    names={k for r in rows for k,v in r.items() if isinstance(v,(Decimal,int,float)) and not isinstance(v,bool)}
    return suppress_partition(rows,"contributors",names,MINIMUM)


def summaries(source,partitions,engine):
    result=[]
    for view,grouper in partitions.items():
        scopes=grouped(source,grouper)
        rows=[dict(scope=view,label=label,contributors=contributors(group),**engine(group)) for label,group in scopes.items()]
        result.extend(publish(rows))
    return result


def discharge_small(rows,fields):
    """Hide a sensitive component along with fields carrying its numerator or complement.

    The same column family is removed from all strata when one cell is low. This
    stops back-solving across totals, including other tables from this report.
    """
    for group in fields:
        if any(isinstance(r.get(k),int) and 0<r[k]<MINIMUM for r in rows for k in group[:1]):
            for row in rows:
                for key in group:
                    if key in row:
                        row[key]=None
                row["component_suppression"]="applied"
    return rows


def geo_counts(evidence):
    result=[]
    for side,rows in grouped(evidence,lambda r:r["source_side"]).items():
        total=dict(scope=side,label="all",contributors=sum(r["population"] for r in rows),
                   **{k:sum(r[k] for r in rows) for k in ("population","prefix_matched","usable_matched")})
        states=[dict(scope=side,label=r["state_display"],contributors=r["population"],
                     **{k:r[k] for k in ("population","prefix_matched","usable_matched")}) for r in rows]
        for r in publish([total])+publish(states):
            r["matched_rate"]=ratio(r["prefix_matched"],r["population"])
            r["usable_rate"]=ratio(r["usable_matched"],r["population"])
            result.append(r)
    return result


def quality_tables(orders,reviews,items):
    axes={"all":lambda _: "all","month":month,"buyer_uf":lambda r:r["buyer_state"] or "unknown",
          "state":lambda r:r["status"],"seller_type":order_class}
    logistics=[]
    for stage in STAGES:
        pieces=summaries(orders,axes,lambda rows:latency(rows,stage))
        for row in pieces:
            row["stage"]=stage
        logistics.extend(pieces)
    promises=summaries(orders,axes,promise)
    # Only overall counts of rare diagnostics are left in the original historical audit.
    for field in ("zero","inverted","missing"):
        discharge_small(logistics,[(field,)])
    discharge_small(promises,[("missing","inverted"),("non_midnight",),("day1_hour0",)])
    review_orders=summaries(orders,{k:v for k,v in axes.items() if k!="state"},reviews_orders)
    review_rows=summaries([r for r in reviews if r["status"]=="delivered"],
          {k:axes[k] for k in ("all","month","buyer_uf")},reviews_individual)
    review_states=summaries(reviews,{"state":axes["state"]},reviews_individual)
    discharge_small(review_orders,[("covered_without_valid_score",)])
    gaps=summaries(orders,{k:v for k,v in axes.items() if k!="state"},gap)
    by_order={r["order_id"]:r for r in orders}
    related=grouped(items,lambda r:r["category_code"] or "unknown")
    category_groups={key:[by_order[oid] for oid in sorted({i["order_id"] for i in lines})]
                     for key,lines in related.items()}
    for key,part in category_groups.items():
        if contributors(part)>=MINIMUM:
            r=gap(part)
            # Scores by category are associated and overlap. Require independently adequate arms.
            if r["gap"] is not None:
                gaps.append(dict(scope="associated_category",label=key,contributors=contributors(part),
                                 privacy_state="reported",**r))
    for arm in ("late","not_late"):
        discharge_small(gaps,[(f"{arm}_covered_no_score",),(f"{arm}_missing_review",)])
    return dict(logistics=logistics,promise=promises,review_orders=review_orders,review_rows=review_rows,
                review_states=review_states,review_gap=gaps)


def distance_tables(orders,items,geo):
    main,sensitivity=CONFIG["distance_edges_km"],CONFIG["distance_sensitivity_edges_km"]
    axes={"all":lambda _: "all","month":month,"buyer_uf":lambda r:r["buyer_state"] or "unknown",
          "seller_uf":lambda r:r["seller_state"] or "unknown","distance_quality":lambda r:r["distance_state"],
          "band":lambda r:band(applicable_distance(r),main),
          "band_sensitivity":lambda r:band(applicable_distance(r),sensitivity)}
    result=summaries(items,axes,distance_stats)
    by_order=grouped(items,lambda r:r["order_id"])
    mono=[]
    for order in delivered(orders):
        if order_class(order)!="mono" or order["order_id"] not in by_order:
            continue
        lines=by_order[order["order_id"]]
        distances={applicable_distance(r) for r in lines}
        if len(distances)!=1:
            raise AssertionError("Multiple CEP distances in one monovendor order")
        mono.append(dict(order,distance=next(iter(distances))))
    time_by_distance=summaries(mono,{"band":lambda r:band(r["distance"],main)},lambda rows:latency(rows,"delivery"))
    discharge_small(time_by_distance,[("inverted",),("zero",),("missing",)])
    return dict(distance=result,distance_mono_delivery=time_by_distance,geo_coverage=geo_counts(geo))


def bands_of_score(score):
    if score is None:
        return "N/D"
    if score<60:
        return "<60"
    if score<80:
        return "60–<80"
    return "80–100"


def seller_tables(orders,items):
    profiles=seller_profiles(orders,items)
    keys=sorted(profiles,key=lambda k:(-(profiles[k]["gmv"] or 0),k))
    total=amounts(items)
    rankings=[]
    previous=0
    for limit in (5,10,20,50,100,500,1000,len(keys)):
        if limit<=previous:
            continue
        current=sum(profiles[k]["gmv"] or 0 for k in keys[:limit])
        rankings.append(dict(top=limit,sellers=len(keys),gmv=current,all_gmv=total["gmv"],share=ratio(current,total["gmv"])))
        previous=limit
    if sum(r["gmv"] or 0 for r in profiles.values())!=total["gmv"]:
        raise AssertionError("Seller line subtotals do not reconcile")
    seller_counts=[dict(contributors=len(keys),sellers=len(keys),**total,
                        total_seller_order_pairs=sum(p["associated_orders"] for p in profiles.values()))]
    seller_bands=[]
    for setting,thresholds in (("primary",CONFIG["seller_unit_thresholds"]),("sensitivity",CONFIG["seller_unit_sensitivity"])):
        lo,hi=thresholds
        for label,rows in grouped(list(profiles.values()),lambda r:"small" if r["item_rows"]<lo
                                    else "medium" if r["item_rows"]<hi else "large").items():
            seller_bands.extend(publish([dict(scope=setting,label=label,contributors=len(rows),
                sellers=len(rows),items=sum(r["item_rows"] for r in rows),gmv=sum(r["gmv"] or 0 for r in rows),
                **{f"active_months_{k}":v for k,v in quantiles(r["active_months"] for r in rows).items()})]))
    baseline={k:scorecard(p) for k,p in profiles.items()}
    scorecards=[]
    transitions=[]
    for minimum in CONFIG["scorecard_minima"]:
        for weight in CONFIG["late_weights_percent"]:
            scenario={k:scorecard(p,minimum,weight) for k,p in profiles.items()}
            good=[k for k,value in scenario.items() if value is not None]
            counts=Counter(bands_of_score(scenario[k]) for k in good)
            scorecards.append(dict(minimum=minimum,late_weight=weight,review_weight=100-weight,sellers=len(keys),
                        enough_scores=sum(p["review_n"]>=minimum for p in profiles.values()),
                        enough_promises=sum(p["promised_n"]>=minimum for p in profiles.values()),
                        eligible=len(good),not_eligible=len(keys)-len(good),
                        **quantiles(scenario[k] for k in good),
                        **{f"review_n_{k}":v for k,v in quantiles(profiles[k2]["review_n"] for k2 in good).items()},
                        **{f"promised_n_{k}":v for k,v in quantiles(profiles[k2]["promised_n"] for k2 in good).items()},
                        **{f"rate_{k}":v for k,v in quantiles(ratio(profiles[k2]["late_n"],profiles[k2]["promised_n"]) for k2 in good).items()},
                        **{f"score_{k}":v for k,v in quantiles(ratio(profiles[k2]["review_sum"],profiles[k2]["review_n"]) for k2 in good).items()}))
            common=[k for k in good if baseline[k] is not None]
            stable=sum(bands_of_score(scenario[k])==bands_of_score(baseline[k]) for k in common)
            more={k:counts[k] for k in ("<60","60–<80","80–100")}
            if any(0<n<MINIMUM for n in more.values()):
                more=dict.fromkeys(more)
            safe_stable=stable if (stable==0 or stable>=MINIMUM) and (len(common)==stable or len(common)-stable>=MINIMUM) else None
            transitions.append(dict(minimum=minimum,late_weight=weight,common=len(common),stable=safe_stable,
                                    share_stable=ratio(safe_stable,len(common)),**more))
    mapping={r["order_id"]:order_class(r) for r in orders}
    item_slices=grouped(items,lambda r:mapping[r["order_id"]])
    split=[]
    for label,part in grouped(delivered(orders),order_class).items():
        p=promise(part)
        r=reviews_orders(part)
        a=amounts(item_slices.get(label,[]))
        split.append(dict(label=label,contributors=contributors(part),orders=len(part),late_n=p["late"],
                          late_d=p["eligible"],late_rate=p["rate"],review_n=r["score_valid"],review_sum=r["score_sum"],
                          review_mean=r["mean"],**a))
    none=next((x for x in split if x["label"]=="none"),None)
    if none is None:
        split.append(dict(label="none",contributors=0,orders=0,associated_orders=0,item_rows=0))
    if sum(r["orders"] for r in split)!=len(delivered(orders)) or sum(r["gmv"] or 0 for r in split if "gmv" in r)!=total["gmv"]:
        raise AssertionError("Mono/multi/none do not reconcile")
    # Keep no-seller as its own table for the all-state diagnostic.
    header_split=[]
    for label,part in grouped(orders,order_class).items():
        header_split.append(dict(label=label,contributors=contributors(part),headers=len(part),
                                 delivered=len(delivered(part))))
    return dict(seller_summary=seller_counts,seller_concentration=rankings,seller_scale=seller_bands,
                scorecard=scorecards,scorecard_bands=transitions,seller_type=publish(split),
                seller_header_diagnostic=publish(header_split),
                seller_segments=summaries(items,{"month":month,"seller_uf":lambda r:r["seller_state"] or "unknown",
                                         "category":lambda r:r["category_code"] or "unknown"},amounts))


def report_tables(store,window):
    orders=rows_for(store,"orders",window)
    items=rows_for(store,"items",window)
    reviews=rows_for(store,"reviews",window)
    geo=rows_for(store,"geo",side=None,geo_uf=None)
    return {**quality_tables(orders,reviews,items),**distance_tables(orders,items,geo),
            **seller_tables(orders,items)}
