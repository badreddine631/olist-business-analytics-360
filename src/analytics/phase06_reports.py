"""Private-to-aggregate report boundaries for acquisition and territory."""
from collections import Counter
from decimal import Decimal

from .contracts import Window, ratio
from .calculations import suppress_partition
from .phase05 import grouped
from .phase05_reports import publish, discharge_small
from .phase06 import CONFIG, HORIZONS, contact_window, conversion, cycles, day, followup_outcomes, lead_rows

MINIMUM=CONFIG["min_contributors"]


def month(value):
    return value.replace(day=1)


def contact_groups(rows,use_pages=False):
    if not use_pages:
        return grouped(rows,lambda r:r["origin"] or "unknown")
    counts=Counter(r["landing_page_id"] for r in rows if r["landing_page_id"] is not None)
    rank=sorted((k for k,n in counts.items() if n>=MINIMUM),key=lambda k:(-counts[k],k))[:10]
    labels={k:f"Página {i}" for i,k in enumerate(rank,1)}
    return grouped(rows,lambda r:labels.get(r["landing_page_id"],"Resto") if r["landing_page_id"] else "Desconocida")


def cohort_panels(full):
    cut=day("deal_observation_end")
    primary=contact_window()
    broad=contact_window(False)
    early_cut=day("sensitivity_early_end")
    rows=lambda w:[r for r in full if w.start<=r["first_contact_on"]<w.end]
    scope=[("principal",primary,cut),("descriptive_2017_included",broad,cut),
           ("2017_only",Window(broad.start,primary.start),cut),("earlier_cutoff",primary,early_cut),
           ("june_edge",Window(day("contact_early_border"),broad.start),cut)]
    panel=[]
    for label,window,cutoff in scope:
        leads=rows(window)
        for fixed in (False,True):
            for horizon in HORIZONS:
                panel.append(dict(scenario=label,base="fixed_90" if fixed else "dynamic",
                                  horizon=horizon,cutoff=cutoff,**window.record(),
                                  **conversion(leads,horizon,cutoff,max(HORIZONS) if fixed else None)))
    # The broader 30-day total, the 2018 principal comparison and the 2017-only
    # count form a reconstructable small cell. Suppress both overlapping releases.
    for record in panel:
        if record["scenario"]=="june_edge":
            private={"observed","linked","invalid","censored","eligible","converted","rate",
                     "no_deal_observed","outside_observation","after_horizon"}
            record.update(dict.fromkeys(private))
            record["privacy_state"]="suppressed"
        elif record["scenario"] in {"descriptive_2017_included","2017_only"} and record["horizon"]==30:
            for field in ("converted","rate","after_horizon"):
                record[field]=None
            record["privacy_state"]="complementary_suppression"
        else:
            record["privacy_state"]="reported"
        if record["scenario"]=="2017_only":
            record["outside_observation"]=None
    out=[]
    detailed=rows(primary)
    for horizon in HORIZONS:
        for scope,pop in (("origin",contact_groups(detailed)),("landing_group",contact_groups(detailed,True)),
                          ("contact_month",grouped(detailed,lambda r:month(r["first_contact_on"])))):
            partitions=[dict(scope=scope,label=label,horizon=horizon,contributors=len(sub),
                            **conversion(sub,horizon,cut)) for label,sub in pop.items()]
            protected=publish(partitions)
            fields=("invalid","censored","no_deal_observed","outside_observation","after_horizon")
            # Report the detailed exclusion reasons at overall horizon, not alongside
            # rates for overlapping origin/month/page partitions.
            safe_outcome=[r for r in protected if r["converted"] is not None]
            disclosed=suppress_partition(safe_outcome,"converted",("converted","rate"),MINIMUM)
            safe={r["label"]:r for r in disclosed}
            for record in protected:
                mask=safe.get(record["label"])
                if mask and mask["privacy_state"]=="suppressed":
                    record.update(converted=None,rate=None,outcome_privacy="suppressed")
                record.update(dict.fromkeys(fields))
            out.extend(protected)
    volumes=[]
    for scope,pop in (("all",{"full":full,"CO-02":rows(broad),"principal":detailed}),
                     ("origin",contact_groups(rows(broad))),("landing_group",contact_groups(rows(broad),True)),
                     ("contact_month",grouped(full,lambda r:month(r["first_contact_on"])))):
        # Overall variants overlap by design. Only scope-partitions have companion suppression.
        partitions=[dict(scope=scope,label=label,contributors=len(sub),leads=len(sub),
                    observed_agreements=sum(r["has_deal"] for r in sub)) for label,sub in pop.items()]
        protected=publish(partitions)
        valid=[r for r in protected if r["observed_agreements"] is not None]
        result=suppress_partition(valid,"observed_agreements",("observed_agreements",),MINIMUM)
        suppressed={r["label"] for r in result if r["privacy_state"]=="suppressed"}
        for line in protected:
            if line["label"] in suppressed:
                line["observed_agreements"]=None
                line["agreement_privacy"]="suppressed"
        volumes.extend(protected)
    cycle=[]
    scopes={"all":{"all":rows(broad)},"month":grouped(rows(broad),lambda r:month(r["first_contact_on"])),
            "origin":contact_groups(rows(broad))}
    deals=[r for r in rows(broad) if r["has_deal"]]
    for attr in ("business_segment","lead_type","lead_behaviour_profile","business_type",
                 "declared_revenue_state","has_company","has_gtin"):
        scopes[attr]=grouped(deals,lambda r:str(r[attr]) if r[attr] is not None else "unknown")
    for role in ("sdr_id","sr_id"):
        scopes[role+"_coverage"]=grouped(deals,lambda r:"recorded" if r[role] else "unknown")
    for scope,pop in scopes.items():
        protected=publish([dict(scope=scope,label=label,contributors=len(sub),**cycles(sub,cut)) for label,sub in pop.items()])
        external=[r for r in protected if r["valid"] is not None]
        metric_fields=("valid","agreements","p50","p90","p95","mean","zero")
        audited=suppress_partition(external,"valid",metric_fields,MINIMUM)
        suppressed={r["label"] for r in audited if r["privacy_state"]=="suppressed"}
        for row in protected:
            if row["label"] in suppressed:
                row.update(dict.fromkeys(metric_fields))
                row["component_suppression"]="applied"
        cycle.extend(discharge_small(protected,[("zero",),("known_invalid",)]))
    role_stats=[]
    for role in ("sdr_id","sr_id"):
        groups=grouped([r for r in deals if r[role]],lambda r:r[role])
        role_stats.append(dict(role=role,agreements=len(deals),recorded=sum(bool(r[role]) for r in deals),
                               distinct_roles=len(groups)))
        volume=grouped(list(groups.values()),lambda members:
                       "<25 acuerdos por rol" if len(members)<25 else "25–<100 acuerdos por rol" if len(members)<100
                       else "100+ acuerdos por rol")
        for label,groups_in_band in volume.items():
            population=[r for members in groups_in_band for r in members]
            # Avoid indirectly publishing the performance of a single employee.
            if len(groups_in_band)>=MINIMUM:
                row=cycles(population,cut)
                cycle.append(dict(scope=role+"_anonymous_band",label=label,contributors=len(population),
                                  roles=len(groups_in_band),privacy_state="reported",**row))
    return dict(conversion_horizons=panel,conversion_strata=out,contact_volume=volumes,sales_cycle=cycle,
                role_coverage=role_stats)


def followup_panels(rows):
    by_variant=grouped(rows,lambda r:(r["variant"],r["days"]))
    all_scenarios=[]
    main_strata=[]
    for (variant,horizon),members in by_variant.items():
        cutoff=members[0]["cutoff"]
        for fixed in (False,True):
            data=followup_outcomes(members,fixed)
            data["non_common_mature_linked"]=sum(r["post_orders"] is not None and r["common_closes"]>r["cutoff"]
                                                   for r in members) if fixed else 0
            all_scenarios.append(dict(variant=variant,horizon=horizon,base="fixed_90" if fixed else "dynamic",
                                      cutoff=cutoff.isoformat(sep=" "),**data))
        if variant=="principal":
            for scope,grouper in (("agreement_month",lambda r:month(r["won_at"].date()) if r["won_at"] else "unknown"),
                                  ("origin",lambda r:r["origin"] or "unknown"),
                                  ("business_type",lambda r:r["business_type"] or "unknown")):
                published=publish([dict(horizon=horizon,scope=scope,label=label,contributors=len(sub),
                                      **followup_outcomes(sub)) for label,sub in grouped(members,grouper).items()])
                for record in published:
                    if record["active"] is not None and 0<record["active"]<MINIMUM:
                        for k in ("active","without_activity","rate","line_observations","agreement_order_pairs",
                                  "distinct_seller_order_pairs","order_ids_distinct","agreement_gmv","gmvs_observable",
                                  "zero_offset","offset_p25","offset_p50","offset_p75","offset_p90"):
                            record[k]=None
                        record["component_suppression"]="applied"
                main_strata.extend(discharge_small(published,[("known_invalid",),("censored",),("unlinked",),
                                                             ("zero_offset",),("repeated_sellers",)]))
    return dict(followup_scenarios=all_scenarios,followup_strata=main_strata)


def territory_panels(rows,coverage):
    total=next(r for r in rows if r["side"]=="global")
    for side in ("buyer","seller"):
        partition=[r for r in rows if r["side"]==side]
        for field in ("units","gmv","freight"):
            if sum(q[field] or 0 for q in partition)!=total[field]:
                raise AssertionError("Territory does not conserve line grain")
    outputs=[]
    for side,group in grouped(rows,lambda r:r["side"]).items():
        if side=="seller":
            group=[dict(r,contributors=min(r["contributors"],r["active_sellers"])) for r in group]
        outputs.extend(publish(group))
    g=[]
    for side,group in grouped(coverage,lambda r:r["side"]).items():
        fields=[k for k in group[0] if k not in ("side","uf")]
        overall={k:sum(r[k] for r in group) for k in fields}
        if overall["records"]!=overall["matched"]+overall["unmatched"] or (
            overall["matched"]!=overall["usable"]+overall["bad_reference"]+overall["uf_discordant"]):
            raise AssertionError("Territory coverage discrepancy")
        priv=publish([{**r,"contributors":r["records"]} for r in group])
        priv=discharge_small(priv,[("bad_reference",),("uf_discordant",),("unmatched",)])
        for row in [dict(overall,side=side,uf="global",privacy_state="reported"),*priv]:
            row["matched_share"]=ratio(row["matched"],row["records"])
            row["usable_share"]=ratio(row["usable"],row["records"])
            g.append(row)
    return dict(territory=outputs,geo_population=g)
