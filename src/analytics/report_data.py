"""Disclosure-checked tables for the fixed phase 04 report."""

from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction

from .calculations import (
    abc_products, association, basket_scope, buyer_summary, concentration, decompose, ranked_groups,
    rfm, shift_month, suppress_partition,
)
from .contracts import CONFIG, configured_window, ratio
from .service import Metrics, cohort_rows, month_payload


MINIMUM=CONFIG["minimum_contributors"]


def numbers(rows,n_field):
    return [k for k,v in rows[0].items() if k==n_field or isinstance(v,(int,float,Decimal)) and not isinstance(v,bool)] if rows else []


def grouped(rows,key):
    sets=defaultdict(list)
    for r in rows:
        sets[r[key]].append(r)
    return sets


def safe_group(rows,field):
    return suppress_partition(rows,field,numbers(rows,field),MINIMUM)


def mixed_change(current, base):
    return ratio(current["gmv"]-base["gmv"],base["gmv"])


def sales_tables(store,window,observed):
    series=month_payload(store,observed)
    monthly=[{**r,"scope":"principal" if r["comparison_ready"] else "diagnostic",
              "coverage_95_in_principal":window.start<=r["month"]<window.end
                  and Decimal(r["observed_days"])/r["calendar_days"]>=Decimal(CONFIG["coverage_variant"]),
              "january_extension_candidate":r["month"].isoformat()=="2017-01-01"}
             for r in series]
    hidden_months={r["month"] for r in monthly if 0<r["contributors"]<MINIMUM}
    for side in ([r for r in monthly if r["month"]<window.start],
                 [r for r in monthly if r["month"]>=window.end]):
        if any(r["month"] in hidden_months for r in side):
            companions=[r for r in side if r["month"] not in hidden_months and r["contributors"]>=MINIMUM]
            if companions:
                hidden_months.add(min(companions,key=lambda r:(r["contributors"],r["month"]))["month"])
    statuses=[]
    for month,items in sorted(grouped(store.query("order_states",observed),"month").items()):
        if month not in hidden_months:
            statuses.extend(safe_group(items,"contributors"))
    hidden_states={(r["month"],r["status"]) for r in statuses if r["privacy_state"]=="suppressed"}
    published_monthly=[]
    for row in monthly:
        candidate={**row,"privacy_state":"reported"}
        if row["month"] in hidden_months:
            for key in ("orders","delivered","canceled","contributors","units","gmv","freight","priced_units",
                        "freight_units","complete_orders","complete_amount","ticket","source_records"):
                candidate[key]=None
            candidate["privacy_state"]="suppressed"
        for key in ("delivered","canceled"):
            if (row["month"],key) in hidden_states:
                candidate[key]=None
        published_monthly.append(candidate)
    items=store.query("item_series",window)[-1]
    scopes=[]
    for label,period in (
        ("principal",window),("pre_boundary",type(window)(observed.start,window.start)),
        ("post_boundary",type(window)(window.end,observed.end))
    ):
        order=store.query("order_series",period)[-1]
        lines=store.query("item_series",period)[-1]
        scopes.append(dict(scope=label,**period.record(),orders=order["orders"],delivered=order["delivered"],
                            contributors=order["contributors"],gmv=lines["gmv"],freight=lines["freight"],
                            units=lines["units"],ticket=ratio(order["complete_amount"],order["complete_orders"]),
                            complete_orders=order["complete_orders"]))
    scopes=safe_group(scopes,"contributors")
    concentrations=store.query("concentration",window)
    top=[]
    category_public=[]
    territories=[]
    for dimension,rows in sorted(grouped(concentrations,"dimension").items()):
        ranked=ranked_groups(rows)
        if sum(r["gmv"] for r in ranked)!=items["gmv"]:
            raise AssertionError("Disjoint dimension must conserve GMV")
        last=0
        cuts=CONFIG["rank_ks"]+[50,100,250,500,1000,len(ranked)]
        for k in sorted(set(cuts)):
            end=min(k,len(ranked))
            if end<=last and k not in CONFIG["rank_ks"]:
                continue
            num,den,val,n=concentration(ranked,k)
            interval=ranked[last:end]
            tail=ranked[end:]
            safe=(not interval or max(r["contributors"] for r in interval)>=MINIMUM) and (
                not tail or max(r["contributors"] for r in tail)>=MINIMUM)
            top.append(dict(dimension=dimension,k=k,groups_in_scope=n,numerator=num if safe else None,
                            denominator=den,share=val if safe else None,state="reported" if safe else "suppressed"))
            if safe:
                last=end
        if dimension=="uf":
            territories.extend(safe_group(rows,"contributors"))
        if dimension=="category":
            selected=[row for row in ranked if row["label"] is not None][:10]
            selected+= [row for row in ranked if row["label"] is None]
            category_public.extend(safe_group(selected,"contributors"))
    january=next(r for r in series if r["month"].isoformat()=="2017-01-01")
    february=next(r for r in series if r["month"]==window.start)
    january_following=next(r for r in series if r["month"]==shift_month(january["month"],12))
    coverage_sensitivity=[
        dict(variant="CO-01",eligible_months=sum(r["comparison_ready"] for r in series),
             eligible_mom=sum(r["mom_gmv"] is not None for r in series),
             eligible_yoy=sum(r["yoy_gmv"] is not None for r in series),comparable=True),
        dict(variant=">=95% within CO-01",eligible_months=sum(r["coverage_95_in_principal"] for r in monthly),
             eligible_mom=sum(r["mom_gmv"] is not None for r in series),
             eligible_yoy=sum(r["yoy_gmv"] is not None for r in series),comparable=True),
        dict(variant="January 2017 weak base",reference=january["month"],
             observed_days=january["observed_days"],calendar_days=january["calendar_days"],
             reference_gmv=january["gmv"],february_headline=mixed_change(february,january),
             january_2018_headline=mixed_change(january_following,january),comparable=False),
    ]
    return dict(sales_month=published_monthly,sales_status=statuses,sales_scopes=scopes,
                coverage_sensitivity=coverage_sensitivity,concentration=top,territories=territories,
                category_concentration=category_public)


def price_outputs(store,window):
    base=store.query("category_month",window)
    group={month:{q["label"]:q for q in rows} for month,rows in grouped(base,"month").items()}
    final=shift_month(window.end,-1)
    chosen=[("MoM",shift_month(final,-1)),("YoY",shift_month(final,-12))]
    changes,details,prices=[],[],[]
    global_categories=ranked_groups([r for r in store.query("concentration",window) if r["dimension"]=="category"])
    show_order=[r["label"] for r in global_categories if r["label"] is not None][:6]
    for label,first in chosen:
        impacts,per_category=decompose(group[first],group[final])
        if impacts["residual"]!=0:
            raise AssertionError("Decomposition does not close exactly")

        def safe(key):
            return all(rows.get(key,{}).get("contributors",0)>=MINIMUM for rows in (group[first],group[final]))

        changes.append(dict(comparison=label,base_month=first,current_month=final,
                            **impacts))
        safe_labels={key for key in show_order if safe(key)}
        tail=[r for r in per_category if r["label"] not in safe_labels]
        if all(any(rows.get(r["label"],{}).get("contributors",0)>=MINIMUM for r in tail)
               for rows in (group[first],group[final])):
            extra={k:sum((r[k] for r in tail if r[k] is not None),Fraction(0))
                   for k in ("q0","q1","s0","s1","gmv0","gmv1","volume","mix","price")}
            extra.update(p0=ratio(Decimal(extra["gmv0"].numerator)/extra["gmv0"].denominator,extra["q0"].numerator),
                         p1=ratio(Decimal(extra["gmv1"].numerator)/extra["gmv1"].denominator,extra["q1"].numerator),
                         label="Resto de categorías",status="grouped")
            details.extend(dict(comparison=label,**r) for r in [*(
                r for r in per_category if r["label"] in safe_labels),extra])
        for month in (first,final):
            for key in show_order:
                row=group[month].get(key)
                if row and row["contributors"]>=MINIMUM:
                    prices.append(dict(comparison=label,mean_price=ratio(row["gmv"],row["priced_units"]),
                                       price_coverage=ratio(row["priced_units"],row["units"]),
                                       interpretation_ready=row["priced_units"]>=CONFIG["price_interpretation_n"]
                                          and row["contributors"]>=MINIMUM,**row))
    for rows in (details,):
        for row in rows:
            for k in ("q0","q1"):
                row[k]=int(row[k])
    selected=set(show_order)
    trend=[]
    for row in base:
        if row["label"] in selected:
            if row["contributors"]<MINIMUM:
                continue
            trend.append(dict(mean_price=ratio(row["gmv"],row["priced_units"]),
                              interpretation_ready=row["priced_units"]>=CONFIG["price_interpretation_n"],**row))
    coverage=safe_group(store.query("category_coverage",window),"contributors")
    return dict(decomposition=changes,decomposition_categories=details,price_comparisons=prices,
                price_trend=trend,category_coverage=coverage)


def customer_tables(store,window):
    predefined=(("principal",window),("rfm6",configured_window("rfm_6_start","rfm_reference")),
                ("rfm3",configured_window("rfm_3_start","rfm_reference")))
    summaries=[]
    for label,period in predefined:
        row=buyer_summary(store.query("buyers",period))
        row.update(scope=label,**period.record())
        summaries.append(row)
    by_uf=store.query("buyers_uf",window)
    for row in by_uf:
        row.update(repeat_rate=ratio(row["repeat_buyers"],row["buyers"]),
                   ticket_coverage=ratio(row["complete_orders"],row["orders"]))
    disclosures=safe_group(by_uf,"buyers")
    observed=[r for r in disclosures if r["privacy_state"]=="reported"]
    guarded=suppress_partition(observed,"repeat_buyers",["repeat_buyers","repeat_rate"],MINIMUM)
    if any(row["privacy_state"]=="suppressed" for row in guarded):
        exposures={r["buyer_state"]:r for r in guarded}
        disclosures=[{**r,"repeat_buyers":exposures[r["buyer_state"]]["repeat_buyers"],
                      "repeat_rate":exposures[r["buyer_state"]]["repeat_rate"],
                      "repeat_privacy_state":exposures[r["buyer_state"]]["privacy_state"]}
                      if r["buyer_state"] in exposures else r for r in disclosures]
    buyers=store.query("buyers",window)
    frequencies=Counter("1" if r["orders"]==1 else "2" if r["orders"]==2 else "3+" for r in buyers)
    distribution=Counter()
    for buyer in buyers:
        value=buyer["spend"]
        band="sin importe" if value is None else "<100" if value<100 else "100–299,99" if value<300 else "300+"
        distribution[band]+=1
    segments=[]
    profile={}
    segment_types=[]
    for label,period in predefined[1:]:
        for only_complete in (False,True):
            key=label+"_complete" if only_complete else label
            cohort=rfm(store.query("buyers",period),period.end,only_complete)
            profile[key]={r["buyer_id"]:r["segment"] for r in cohort}
            for segment,points in sorted(grouped(cohort,"segment").items()):
                data=buyer_summary(points)
                segment_types.append(dict(scenario=key,segment=segment,**period.record(),
                                      mean_recency=ratio(sum(p["recency"] for p in points),len(points)),
                                      mean_frequency=ratio(sum(p["orders"] for p in points),len(points)),**data))
    for scenario,rows in sorted(grouped(segment_types,"scenario").items()):
        segments+=safe_group(rows,"buyers")
    transitions=[]
    for short in ("rfm3","rfm6_complete"):
        support=profile[short]
        source=profile["rfm6"]
        transition_counts=Counter((source[k],v) for k,v in support.items())
        labels=set(source.values())|set(support.values())
        hidden={k for k,v in transition_counts.items() if 0<v<MINIMUM}
        while True:
            before=len(hidden)
            for index in (0,1):
                for label in sorted(labels):
                    keys=[k for k in transition_counts if k[index]==label]
                    if sum(k in hidden for k in keys)==1:
                        unmasked=[k for k in keys if k not in hidden]
                        if unmasked:
                            hidden.add(min(unmasked,key=lambda k:(transition_counts[k],k)))
            if len(hidden)==before:
                break
        # Margins are available for RFM variants, so also avoid exposing a singleton suppressed component.
        # If no companion existed for one row/column, withhold the matrix rather than disclosing that component.
        isolated=any(sum(t[index]==label for t in hidden)==1 for index in (0,1) for label in labels)
        if isolated:
            unchanged=sum(source[k]==v for k,v in support.items())
            buckets=[dict(from_segment="Todos",to_segment="Mismo segmento",buyers=unchanged),
                     dict(from_segment="Todos",to_segment="Segmento distinto",buyers=len(support)-unchanged)]
            transitions.extend(dict(target=short,**r) for r in safe_group(buckets,"buyers"))
        else:
            transitions.extend(dict(target=short,from_segment=a,to_segment=b,
                        buyers=None if (a,b) in hidden else n,
                        privacy_state="suppressed" if (a,b) in hidden else "reported")
                        for (a,b),n in sorted(transition_counts.items()))
    cohorts=cohort_rows(store,window)
    visible=[]
    for row in cohorts:
        if row["variant"]!="baseline":
            continue
        n,observed,eligible=row["cohort_size"],row["observed"],row["eligible"]
        masked=n<MINIMUM or (0<observed<MINIMUM) or (0<n-observed<MINIMUM)
        state="censored" if not eligible else "suppressed" if masked else "available"
        visible.append({**row,"cohort_size":n if n>=MINIMUM else None,
                        "observed":observed if state=="available" else None,
                        "rate":ratio(observed,n) if state=="available" else None,"state":state})
    horizon=CONFIG["common_horizon"]
    eligible_groups={(r["variant"],r["cohort"]) for r in cohorts if r["month_age"]==horizon and r["eligible"]}
    common_curves=[]
    for variant,rows in sorted(grouped(cohorts,"variant").items()):
        for age in range(horizon+1):
            in_scope=[r for r in rows if r["month_age"]==age and (variant,r["cohort"]) in eligible_groups]
            n=sum(r["cohort_size"] for r in in_scope)
            active=sum(r["observed"] for r in in_scope)
            safe=n>=MINIMUM and (active==0 or active>=MINIMUM) and (active==n or n-active>=MINIMUM)
            common_curves.append(dict(variant=variant,month_age=age,cohorts=len(in_scope),
                        buyers=n if safe else None,active=active if safe else None,
                        rate=ratio(active,n) if safe else None))
    spenders=sorted((b["spend"] for b in buyers if b["spend"] is not None),reverse=True)
    number=len(spenders)
    top_count=(number+9)//10
    spent=sum(spenders,Decimal(0))
    top_spend=dict(buyers_with_spend=number,top_buyers=top_count,spend=spent,
                   top_spend=sum(spenders[:top_count],Decimal(0)),share=ratio(sum(spenders[:top_count],Decimal(0)),spent))
    return dict(customer_windows=summaries,customer_uf=disclosures,
                frequency=safe_group([dict(band=k,buyers=v) for k,v in frequencies.items()],"buyers"),
                spending=safe_group([dict(band=k,buyers=v) for k,v in distribution.items()],"buyers"),
                rfm_segments=segments,rfm_transitions=transitions,
                cohorts=visible,cohort_curves=common_curves,spend_concentration=[top_spend])


def product_tables(store,window):
    rows=store.query("products",window)
    profiles=[]
    dispersion=[]
    for cuts in CONFIG["abc_cuts"]:
        thresholds=tuple(map(Decimal,cuts))
        members=abc_products(rows,*thresholds)
        denominator=sum((r["gmv"] for r in rows if r["gmv"] is not None),Decimal(0))
        classification=store.query("product_disclosure",window,
            product_ids=[r["product_id"] for r in members],labels=[r["abc"] for r in members])
        contributor_map={r["label"]:r["contributors"] for r in classification}
        scenario_profiles=[]
        for label,part in sorted(grouped(members,"abc").items()):
            gmv=sum((r["gmv"] or 0 for r in part),Decimal(0))
            annotation=sum(all(r[k] is not None and r[k]>0 for k in ("weight_g","length_cm","height_cm","width_cm")) for r in part)
            scenario_profiles.append(dict(cuts="/".join(cuts),abc=label,products=len(part),
                                 contributors=contributor_map.get(label,0),units=sum(r["units"] for r in part),
                                 gmv=gmv,gmv_share=ratio(gmv,denominator),priced_units=sum(r["priced_units"] for r in part),
                                 weight_dimensions_valid=annotation,privacy_state="reported"))
            if cuts==CONFIG["abc_cuts"][0]:
                for band,lower,upper in (("1",1,1),("2–4",2,4),("5–19",5,19),("20+",20,10**8)):
                    cell=[r for r in part if lower<=r["units"]<=upper]
                    if cell and max(r["contributors"] for r in cell)>=MINIMUM and len(cell)>=MINIMUM:
                        dispersion.append(dict(abc=label,unit_band=band,products=len(cell),
                            units_per_product=ratio(sum(r["units"] for r in cell),len(cell)),
                            gmv_per_product=ratio(sum((r["gmv"] or 0 for r in cell),Decimal(0)),len(cell))))
        released=safe_group(scenario_profiles,"contributors")
        for row in released:
            row.pop("contributors")
        profiles.extend(released)
    basket=store.query("basket_sizes",window)
    counts=basket_scope(basket)
    all_pairs=store.query("pairs",window)
    candidate=[p for p in all_pairs if min(p["n_a"],p["n_b"])>=CONFIG["basket_element_minimum"]]
    summary=[]
    diagnostics=[]
    for threshold in CONFIG["basket_pair_minima"]:
        eligible=[p for p in candidate if p["together"]>=threshold]
        summary.append(dict(**counts,element_minimum=CONFIG["basket_element_minimum"],pair_minimum=threshold,
                            unique_pairs=len(all_pairs),element_eligible_pairs=len(candidate),eligible_pairs=len(eligible),
                            max_cooccurrence=max((r["together"] for r in all_pairs),default=0),
                            max_cooccurrence_among_exposed=max((r["together"] for r in candidate),default=0)))
        # Features of supported pairs are summarized without labels or identifiers.
        if threshold==CONFIG["basket_pair_minima"][0]:
            candidates=[association(p,counts["baskets"]) for p in eligible if p["contributors"]>=MINIMUM]
            if candidates:
                for key,series in (
                    ("cooccurrences",[r["together"] for r in candidates]),
                    ("support",[r["support"] for r in candidates]),
                    ("confidence_either_direction",[r[k] for r in candidates for k in ("confidence_ab","confidence_ba")]),
                    ("lift",[r["lift"] for r in candidates]),
                ):
                    diagnostics.append(dict(measure=key,minimum=min(series),maximum=max(series),
                                            pairs_with_at_least_10_buyers=len(candidates)))
    dist=defaultdict(int)
    for r in basket:
        size=r["distinct_products"]
        dist[str(size) if size<=2 else "3+"]+=r["baskets"]
    ranks=sorted((r for r in rows if r["gmv"] and r["gmv"]>0),key=lambda r:(-r["gmv"],r["product_id"]))
    total=sum(r["gmv"] for r in ranks)
    curve=[]
    cutoff=0
    for k in (100,500,1000,5000,10000,20000,len(ranks)):
        if not cutoff<k<=len(ranks):
            continue
        left,right=ranks[cutoff:k],ranks[k:]
        if max(r["contributors"] for r in left)>=MINIMUM and (
                not right or max(r["contributors"] for r in right)>=MINIMUM):
            curve.append(dict(products=k,total_products=len(ranks),numerator=sum(r["gmv"] for r in ranks[:k]),
                              denominator=total,share=ratio(sum(r["gmv"] for r in ranks[:k]),total)))
            cutoff=k
    return dict(product_abc=profiles,product_pareto=curve,product_dispersion=dispersion,basket_summary=summary,basket_anonymous_diagnostics=diagnostics,
                basket_distribution=safe_group([dict(size=k,baskets=v) for k,v in sorted(dist.items())],"baskets"))


def all_tables(store,window,observed):
    return {**sales_tables(store,window,observed),**price_outputs(store,window),
            **customer_tables(store,window),**product_tables(store,window)}


def metric_inventory(store,window,tables):
    service=Metrics(store)
    from .contracts import SUPPORTED,metric_record
    records=[]
    for code in sorted(SUPPORTED):
        if code=="KPI-20":
            for row in tables["product_abc"]:
                if row["cuts"]!="/".join(CONFIG["abc_cuts"][0]):
                    continue
                records.append(metric_record(code,store.release,window,value=row["abc"] if row["privacy_state"]=="reported" else None,
                    n=row["products"],numerator=row["gmv"],denominator=tables["sales_scopes"][0]["gmv"],
                    query="sql/phase04/products.sql + abc_products",extra={"aggregate_class":row["abc"],
                    "numerator_meaning":"Class GMV for this export; per-item class follows prior cumulative numerator"}))
        elif code=="KPI-18":
            for row in tables["cohorts"]:
                records.append(metric_record(code,store.release,window,value=row["rate"],n=row["cohort_size"],
                    numerator=row["observed"],denominator=row["cohort_size"] if row["state"]=="available" else None,
                    state=row["state"],reason="Fuera de cobertura o suprimida" if row["rate"] is None else None,
                    query="sql/phase04/cohorts.sql",extra={"cohort":row["cohort"],"age":row["month_age"],"observed_month":row["active_month"]}))
        elif code=="KPI-17":
            for row in tables["rfm_segments"]:
                if row["scenario"]!="rfm6":
                    continue
                records.append(metric_record(code,store.release,configured_window("rfm_6_start","rfm_reference"),
                    value=row["segment"] if row["privacy_state"]=="reported" else None,n=row["buyers"],
                    numerator=row["buyers"],denominator=tables["customer_windows"][1]["buyers"],
                    query="sql/phase04/buyers.sql + rfm",extra={"mean_r":row["mean_recency"],
                    "mean_f":row["mean_frequency"],"mean_m":row["spend_per_observed"]}))
        elif code=="KPI-15":
            for row in tables["concentration"]:
                if row["k"] in CONFIG["rank_ks"]:
                    records.append(metric_record(code,store.release,window,value=row["share"],n=row["groups_in_scope"],
                        numerator=row["numerator"],denominator=row["denominator"],state=row["state"],
                        query="sql/phase04/concentration.sql + ranked_groups",
                        extra={"dimension":row["dimension"],"k":row["k"]}))
        elif code=="KPI-10":
            safe_rows=[r for r in tables["sales_status"] if window.start<=r["month"]<window.end]
            for row in safe_rows:
                records.append(metric_record(code,store.release,type(window)(row["month"],shift_month(row["month"],1)),
                    value=row["orders"],n=row["orders"],numerator=row["orders"],denominator=1 if row["orders"] is not None else None,
                    state=row["privacy_state"],query="sql/phase04/order_states.sql",extra={"status":row["status"]}))
        elif code in {"KPI-21","KPI-22","KPI-23"}:
            controlled=service.result(code,window)
            if any(item["value"] is not None for item in controlled):
                records.append(metric_record(code,store.release,window,state="restricted",reason="Pares de producto exclusivamente locales",
                                query="sql/phase04/pairs.sql + association"))
            else:
                records.extend(controlled)
        else:
            records.extend(service.result(code,window))
    return records
