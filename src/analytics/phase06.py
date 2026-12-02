"""B2B and territory contracts alongside the immutable purchase-date services."""

from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from time import perf_counter
import json
import re

from scripts.phase03.db import query_rows

from .contracts import CATALOG, ROOT, Filters, Window, configured_window, ratio
from .service import Metrics
from .phase05 import OperationsMetrics, quantiles

CONFIG=json.loads((ROOT/"config/phase06.json").read_text(encoding="utf-8"))
SQL=ROOT/"sql/phase06"
NEW_IDS=frozenset(f"KPI-{i:02}" for i in (7,9,29,30,38,40,43,46))
REUSED=frozenset(f"KPI-{i:02}" for i in (2,16,24,28,31,32))
EXT={"KPI-38":"Faltan inversión de captación atribuible y adquisición cerrada",
     "KPI-40":"Faltan gasto publicitario, exposición y atribución de ingresos",
     "KPI-43":"Falta universo de mercado con la misma unidad, territorio y ventana"}
HORIZONS=tuple(CONFIG["horizons"])


def day(field):
    return date.fromisoformat(CONFIG[field])


def contact_window(principal=True):
    return Window(day("contact_comparable_start" if principal else "contact_start"),day("contact_end"))


@dataclass(frozen=True)
class AcquisitionFilters:
    origin:str|None=None
    landing:str|None=None

    def __post_init__(self):
        if self.origin is not None and (not isinstance(self.origin,str) or not re.fullmatch(r"[a-z0-9_]{1,60}",self.origin)):
            raise ValueError("Invalid origin label")
        if self.landing is not None and (not isinstance(self.landing,str) or not re.fullmatch(r"(?:[a-f0-9]{32}|unknown)",self.landing)):
            raise ValueError("Invalid landing page key")


def read_relation(store,name,*,explain=False,**params):
    if name not in {"leads","followup","territory","geo_population","geo_pairs","geo_reference_check","source_calendar"}:
        raise ValueError("Unknown Phase 06 SQL")
    key=("phase06:"+name,tuple(sorted(params.items())))
    if not explain and key in store.cache:
        return store.cache[key]
    sql=(SQL/f"{name}.sql").read_text(encoding="utf-8")
    binds={k:list(v) if isinstance(v,tuple) else v for k,v in params.items()}
    if explain:
        return store.connection.execute("EXPLAIN (ANALYZE,BUFFERS,FORMAT JSON) "+sql,binds).fetchone()[0][0]
    started=perf_counter()
    rows=query_rows(store.connection,sql,binds)
    store.cache[key]=rows
    store.timings.append(dict(query=name,rows=len(rows),seconds=round(perf_counter()-started,6)))
    return rows


def lead_rows(store,window=None,filters=AcquisitionFilters()):
    return read_relation(store,"leads",start=window.start if window else None,end=window.end if window else None,
                         origin=filters.origin,landing=filters.landing)


def followup_params():
    return dict(start=day("purchase_start"),end=day("purchase_end"),prudent=day("prudent_purchase_end"),
                horizons=HORIZONS,max_horizon=max(HORIZONS))


def conversion(rows,horizon,cutoff,common=None):
    if horizon not in HORIZONS or common not in (None,max(HORIZONS)):
        raise ValueError("Invalid follow-up horizon")
    states=Counter()
    for row in rows:
        contact=row["first_contact_on"]
        closing=contact+timedelta(days=horizon)
        if row["outcome_state"]=="linked_invalid":
            states["invalid"]+=1
        elif contact+timedelta(days=common or horizon)>cutoff:
            states["censored"]+=1
        elif row["outcome_state"]=="no_observed_deal":
            states["no_deal_observed"]+=1
        elif contact<=row["won_at"].date()<min(closing,cutoff):
            states["within"]+=1
        elif row["won_at"].date()>=cutoff:
            states["outside_observation"]+=1
        else:
            states["after_horizon"]+=1
    n=states["within"]
    d=len(rows)-states["invalid"]-states["censored"]
    return dict(observed=len(rows),linked=sum(r["has_deal"] for r in rows),invalid=states["invalid"],
                censored=states["censored"],eligible=d,converted=n,rate=ratio(n,d),
                no_deal_observed=states["no_deal_observed"],outside_observation=states["outside_observation"],
                after_horizon=states["after_horizon"])


def cycles(rows,cutoff):
    values=[r["cycle_days"] for r in rows if r["cycle_days"] is not None and r["won_at"].date()<cutoff]
    return dict(leads=len(rows),agreements=sum(r["has_deal"] for r in rows),valid=len(values),
                no_agreement=sum(not r["has_deal"] for r in rows),
                known_invalid=sum(r["outcome_state"]=="linked_invalid" for r in rows),
                zero=values.count(0),mean=ratio(sum(values),len(values)),**quantiles(values,(".5",".9",".95")))


def followup_outcomes(rows,fixed=False):
    valid=[r for r in rows if r["post_orders"] is not None and (not fixed or r["common_closes"]<=r["cutoff"])]
    active=[r for r in valid if r["post_orders"]>0]
    offsets=[r["offset_days"] for r in active]
    known=[r["gmv"] for r in valid if r["gmv"] is not None]
    pairs={(r["seller_id_linked"],order_id) for r in active for order_id in r["pairs"]}
    distinct_sellers={r["seller_id_linked"] for r in valid}
    seller_count=Counter(r["seller_id_linked"] for r in valid)
    return dict(agreements=len(rows),unlinked=sum(r["seller_id_linked"] is None for r in rows),
                linked=sum(r["seller_id_linked"] is not None for r in rows),
                known_invalid=sum(r["window_state"]=="invalid" for r in rows),
                outside_start=sum(r["window_state"]=="before_co01" for r in rows),
                censored=sum(r["window_state"]=="censored" for r in rows),
                mature=sum(r["window_state"]=="mature" for r in rows),
                mature_linked=len(valid),active=len(active),without_activity=len(valid)-len(active),
                distinct_mature_sellers=len(distinct_sellers),
                repeated_sellers=sum(n>1 for n in seller_count.values()),rate=ratio(len(active),len(valid)),
                line_observations=sum(r["post_lines"] for r in valid),
                agreement_order_pairs=sum(r["post_orders"] for r in valid),
                distinct_seller_order_pairs=len(pairs),order_ids_distinct=len({o for _,o in pairs}),
                agreement_gmv=sum(known,Decimal(0)) if known else None,
                gmvs_observable=len(known),zero_offset=offsets.count(0),
                **{f"offset_{k}":pct for k,pct in quantiles(offsets,(".25",".5",".75",".9")).items()})


class MarketMetrics:
    """Keep acquisition filters distinct from purchase and geography inputs."""

    def __init__(self,store):
        self.store=store

    def result(self,code,window=None,filters=Filters(),*,acquisition=AcquisitionFilters(),horizon=90,
               variant="principal",followup_window=None,geo_uf=None,side=None):
        keys={k:v for k,v in vars(acquisition).items() if v is not None}
        if code in REUSED and not keys and followup_window is None and (
                code=="KPI-31" or geo_uf is None and side is None):
            if code=="KPI-16":
                return Metrics(self.store).result(code,window,filters)
            return OperationsMetrics(self.store).result(code,window,filters,geo_uf=geo_uf,side=side)
        if code not in NEW_IDS|REUSED or horizon not in HORIZONS:
            raise ValueError("Unknown metric or horizon")
        contract=CATALOG[code]
        rejected={k:"incompatible_axis" for k in filters.present()}
        if code not in {"KPI-07","KPI-29","KPI-46"}:
            rejected.update({k:"incompatible_axis" for k in keys})
        if window is not None and code in {"KPI-09","KPI-30"}:
            rejected["window"]="use_agreement_window"
        if followup_window is not None and code not in {"KPI-09","KPI-30"}:
            rejected["followup_window"]="incompatible_axis"
        if geo_uf is not None or side is not None:
            rejected["geo"]="incompatible_axis"
        cycle_window=window or contact_window()
        def result(value,n,d,detail,reason=None):
            # Private landing keys are retained only in the authenticated in-memory request.
            shown={k:(v if k!="landing" or v=="unknown" else "private_page") for k,v in keys.items() if k not in rejected}
            return [dict(metric_id=code,metric_version=CONFIG["metric_version"],release_key=self.store.release,
                period=(followup_window.record() if followup_window else None) if code in {"KPI-09","KPI-30"}
                       else cycle_window.record() if code in {"KPI-07","KPI-29","KPI-46"} else None,
                attribution="fecha/hora de acuerdo" if code in {"KPI-09","KPI-30"} else "fecha de contacto",
                population=contract["population"],unit=contract["unit"],source=contract["source"],
                exclusions=contract["null_exclusion"],warnings=contract["limitation"],rejected_filters=rejected,
                applied_filters=shown,coverage=detail,value=value,numerator=n,denominator=d,n=d,
                state="incompatible_filter" if rejected else "available" if value is not None else "unavailable",
                reason_nd=reason,query="sql/phase06 + src.analytics.phase06")]
        if rejected:
            return result(None,None,None,{},"Filtro incompatible con el eje de la métrica")
        if code in EXT:
            return result(None,None,None,{},EXT[code])
        if code in {"KPI-09","KPI-30"}:
            rows=read_relation(self.store,"followup",**followup_params())
            part=[r for r in rows if r["variant"]==variant and r["days"]==horizon
                  and (followup_window is None or r["won_at"] and
                       followup_window.start<=r["won_at"].date()<followup_window.end)]
            if variant not in {"principal","prudent","technical","all_states"}:
                raise ValueError("Invalid agreement cutoff")
            data=followup_outcomes(part)
            data.update(variant=variant,horizon=horizon,observation_end=str(next((r["cutoff"] for r in part),None)))
            if code=="KPI-09":
                return result(data["offset_p50"],None,data["active"],data,"No hay primer evento observable" if not data["active"] else None)
            return result(data["rate"],data["active"],data["mature_linked"],data,"Sin acuerdos enlazados y maduros" if not data["mature_linked"] else None)
        rows=lead_rows(self.store,cycle_window,acquisition)
        cutoff=day("deal_observation_end")
        if code=="KPI-46":
            return result(len(rows) if rows else None,len(rows) if rows else None,1 if rows else None,
                          dict(leads=len(rows)),"Sin contactos observados" if not rows else None)
        if code=="KPI-29":
            c=cycles(rows,cutoff)
            c["cutoff"]=cutoff
            return result(c["p50"],None,c["valid"],c,"Sin acuerdos válidos observables" if not c["valid"] else None)
        c=conversion(rows,horizon,cutoff)
        c.update(horizon=horizon,cutoff=cutoff)
        return result(c["rate"],c["converted"],c["eligible"],c,"Sin contactos elegibles" if not c["eligible"] else None)
