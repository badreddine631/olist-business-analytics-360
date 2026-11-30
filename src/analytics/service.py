"""KPI service shared by release generation and future private interfaces."""

from collections import defaultdict
from datetime import date
from decimal import Decimal

from .calculations import (
    abc_products, association, basket_scope, buyer_summary, concentration, relative_change, rfm,
    shift_month, trailing_anomaly,
)
from .contracts import CONFIG, SUPPORTED, Filters, Window, configured_window, metric_record, ratio, rejected_filters


def months(window):
    month=window.start.replace(day=1)
    while month<window.end:
        yield month
        month=shift_month(month,1)


def month_window(month):
    return Window(month,shift_month(month,1))


def month_payload(store,window,filters=Filters()):
    orders=store.query("order_series",window,filters)
    items=store.query("item_series",window,filters)
    coverage={r["month"]:r for r in store.coverage()}
    left={r["month"]:r for r in orders}
    right={r["month"]:r for r in items}
    rows=[]
    for month in months(window):
        o=left.get(month)
        i=right.get(month)
        c=coverage.get(month,{})
        full=window.start<=month and shift_month(month,1)<=window.end
        row={
            "month":month,"comparison_ready":bool(c.get("comparison_ready")) and full,"full_window_month":full,
            "observed_days":c.get("observed_days",0),"calendar_days":(shift_month(month,1)-month).days,
            "source_records":c.get("records",0),"orders_observed":c.get("records",0)>0,
            "orders":o["orders"] if o else 0,"delivered":o["delivered"] if o else 0,
            "canceled":o["canceled"] if o else 0,"contributors":o["contributors"] if o else 0,
            "units":i["units"] if i else 0,"gmv":i["gmv"] if i else None,"freight":i["freight"] if i else None,
            "priced_units":i["priced_units"] if i else 0,"freight_units":i["freight_units"] if i else 0,
            "complete_orders":o["complete_orders"] if o else 0,"complete_amount":o["complete_amount"] if o else None,
        }
        row["ticket"]=ratio(row["complete_amount"],row["complete_orders"])
        if filters.item_scoped():
            row["complete_orders"]=row["complete_amount"]=row["ticket"]=None
        rows.append(row)
    keyed={r["month"]:r for r in rows}
    for row in rows:
        month=row["month"]
        for code,offset in (("mom",-1),("yoy",-12)):
            base=keyed.get(shift_month(month,offset),{})
            good=row["comparison_ready"] and bool(base.get("comparison_ready"))
            row[f"{code}_gmv"]=relative_change(row["gmv"],base.get("gmv"),good)
            row[f"{code}_orders"]=relative_change(row["orders"],base.get("orders"),good)
            row[f"{code}_base"]=base.get("month")
        previous=[keyed.get(shift_month(month,k),{}) for k in (-3,-2,-1)]
        prior=[p.get("gmv") if p.get("comparison_ready") else None for p in previous]
        row["mad_score"],row["anomaly_state"]=trailing_anomaly(
            prior,row["gmv"] if row["comparison_ready"] else None,Decimal(CONFIG["anomaly_score_limit"]))
    return rows


def cohort_rows(store,window):
    return store.query("cohorts",window,washout=CONFIG["washout_days"],
                       early=CONFIG["early_cohort_months"],max_age=len(list(months(window)))-1)


def contract_window(metric,window):
    principal=configured_window()
    if metric=="KPI-17":
        return (window in [configured_window("rfm_6_start","rfm_reference"),
                           configured_window("rfm_3_start","rfm_reference")])
    if metric=="KPI-18":
        return (window.start.day==window.end.day==1 and window.start>=principal.start
                and window.end<=principal.end)
    return True


class Metrics:
    def __init__(self,store):
        self.store=store

    def result(self,metric,window,filters=Filters(),*,k=10,dimension="category",pair=None):
        if metric not in SUPPORTED and metric!="KPI-03":
            raise ValueError("Metric outside this delivery")
        release=self.store.release
        def record(**kwargs):
            return metric_record(metric,release,window,filters,**kwargs)

        if rejected_filters(metric,filters):
            return [record()]
        if metric in {"KPI-44","KPI-03"}:
            reason=("El extracto carece de evento definitivo y observación futura" if metric=="KPI-44"
                    else "Control semántico disponible; cálculo financiero reservado para su fase")
            return [record(state="unavailable",reason=reason)]
        if not contract_window(metric,window):
            return [record(state="incompatible_window",reason="Ventana fuera del contrato temporal")]
        if metric in {"KPI-01","KPI-02","KPI-12","KPI-48"}:
            row=self.store.query("item_series",window,filters)[-1]
            key,denom_field={
                "KPI-01":("gmv","priced_units"),"KPI-02":("freight","freight_units"),
                "KPI-12":("units","units"),"KPI-48":("gmv","priced_units"),
            }[metric]
            amount,count=row[key],row[denom_field]
            value=ratio(amount,count) if metric=="KPI-48" else amount
            observed=any(c["records"] and c["month"] in set(months(window)) for c in self.store.coverage())
            state="no_observation" if count==0 and not observed else None
            if state is not None and value==0:
                value=None
            return [record(value=value,n=count,numerator=amount if value is not None else None,
                           denominator=count if metric=="KPI-48" else (1 if value is not None else None),
                           state=state,coverage={"all_item_lines":row["units"]},
                           query="sql/phase04/item_series.sql",extra={"proxy":metric in {"KPI-12","KPI-48"}})]
        if metric in {"KPI-04","KPI-10","KPI-11"}:
            row=self.store.query("order_series",window,filters)[-1]
            if metric=="KPI-04":
                n,amount=row["complete_orders"],row["complete_amount"]
                return [record(value=ratio(amount,n),n=n,numerator=amount,denominator=n,
                               coverage={"delivered":row["delivered"]},query="sql/phase04/order_series.sql")]
            observed=any(c["records"] and c["month"] in set(months(window)) for c in self.store.coverage())
            if not observed:
                return [record(state="no_observation",reason="Sin compras observadas en el calendario bruto")]
            detail={"associated_nonadditive":filters.item_scoped()}
            if metric=="KPI-10":
                counts=defaultdict(int)
                for row in self.store.query("order_states",window,filters):
                    counts[row["status"]]+=row["orders"]
                states=[filters.status] if filters.status else sorted(counts)
                return [record(value=counts[state],n=counts[state],numerator=counts[state],denominator=1,
                        extra=dict(detail,status=state),query="sql/phase04/order_states.sql") for state in states] or [
                            record(value=0,n=0,numerator=0,denominator=1,extra=detail,query="sql/phase04/order_states.sql")]
            amount=row["delivered"]
            return [record(value=amount,n=amount,numerator=amount,denominator=1,
                           extra=detail,query="sql/phase04/order_series.sql")]
        if metric in {"KPI-06","KPI-16","KPI-19","KPI-17"}:
            buyers=self.store.query("buyers",window,filters)
            summary=buyer_summary(buyers)
            if metric=="KPI-17":
                profiles=rfm(buyers,window.end)
                groups=defaultdict(list)
                for r in profiles:
                    groups[r["segment"]].append(r)
                return [record(value=key,n=len(rows),numerator=len(rows),denominator=len(profiles),
                       coverage={"complete":sum(r["orders"]==r["complete_orders"] for r in rows)},
                       extra={"mean_recency":ratio(sum(r["recency"] for r in rows),len(rows)),
                              "mean_frequency":ratio(sum(r["orders"] for r in rows),len(rows)),
                              "mean_spend":buyer_summary(rows)["spend_per_observed"]},
                       query="sql/phase04/buyers.sql + calculations.rfm") for key,rows in sorted(groups.items())]
            observed=any(c["records"] and c["month"] in set(months(window)) for c in self.store.coverage())
            if not observed:
                return [record(state="no_observation",reason="Sin compras observadas en el calendario bruto")]
            value,n,denominator={
                "KPI-06":(summary["repeat_rate"],summary["repeat_buyers"],summary["buyers"]),
                "KPI-16":(summary["buyers"],summary["buyers"],1),
                "KPI-19":(summary["spend"],summary["spend"],1),
            }[metric]
            return [record(value=value,n=summary["buyers_with_spend"] if metric=="KPI-19" else summary["buyers"],
                           numerator=n,denominator=denominator,coverage=summary,query="sql/phase04/buyers.sql")]
        if metric=="KPI-18":
            result=[]
            for row in cohort_rows(self.store,window):
                value=ratio(row["observed"],row["cohort_size"]) if row["eligible"] else None
                result.append(metric_record(metric,release,month_window(row["active_month"]),filters,
                           value=value,n=row["cohort_size"],numerator=row["observed"] if row["eligible"] else None,
                           denominator=row["cohort_size"] if row["eligible"] else None,
                           state=None if row["eligible"] else "censored",
                           reason=None if row["eligible"] else "Mes relativo fuera de cobertura apta",
                           extra={k:row[k] for k in ("variant","cohort","month_age")},query="sql/phase04/cohorts.sql"))
            return result
        if metric=="KPI-14":
            result=[]
            rows=month_payload(self.store,window,filters)
            for row in rows:
                for name,offset in (("mom",-1),("yoy",-12)):
                    current=row["month"]
                    reference=shift_month(current,offset)
                    old=next((r.get("gmv") for r in rows if r["month"]==reference),None)
                    value=row[f"{name}_gmv"]
                    result.append(metric_record(metric,release,month_window(current),filters,value=value,
                        n=row["priced_units"],reference=month_window(reference),
                        numerator=row["gmv"]-old if value is not None else None,
                        denominator=old if value is not None else None,
                        state=None if value is not None else "no_comparable",
                        reason=None if value is not None else "Falta un par de meses completos CO-01 con base positiva",
                        extra={"metric_base":"KPI-01","comparison":name},query="sql/phase04/item_series.sql + month_payload"))
            return result
        if metric=="KPI-15":
            if dimension not in {"category","seller","uf"} or type(k) is not int or k<1:
                raise ValueError("Invalid concentration request")
            selected=[r for r in self.store.query("concentration",window,filters) if r["dimension"]==dimension]
            num,den,val,n=concentration(selected,k)
            return [record(value=val,n=n,numerator=num,denominator=den,query="sql/phase04/concentration.sql",
                           extra={"dimension":dimension,"k":k})]
        if metric=="KPI-20":
            a,b=map(Decimal,CONFIG["abc_cuts"][0])
            return [record(value=r["abc"] if r["abc"] not in {"zero","N/D"} else None,n=r["units"],
                           numerator=r["prior_gmv"],denominator=r["universe_gmv"],query="sql/phase04/products.sql + abc_products",
                           state={"zero":"outside_positive","N/D":"empty"}.get(r["abc"]),
                           extra={"product_id":r["product_id"],"classification":r["abc"]})
                    for r in abc_products(self.store.query("products",window,filters),a,b)]
        return self.basket_metric(metric,window,filters,pair,record)

    def basket_metric(self,metric,window,filters,pair,record):
        candidates=self.store.query("pairs",window)
        minimum=CONFIG["basket_pair_minima"][0]
        threshold=CONFIG["basket_element_minimum"]
        scope=basket_scope(self.store.query("basket_sizes",window))
        accepted=[r for r in candidates if min(r["n_a"],r["n_b"])>=threshold and r["together"]>=minimum]
        if pair is not None:
            if not isinstance(pair,tuple) or len(pair)!=2 or pair[0]==pair[1] or not all(isinstance(p,str) for p in pair):
                raise ValueError("Expected two distinct product keys")
            normalized=tuple(sorted(pair))
            accepted=[r for r in accepted if (r["a"],r["b"])==normalized]
        if not accepted:
            return [record(state="below_support",reason="Ningún par cumple mínimos de exposición y coocurrencia",
                       coverage=scope,query="sql/phase04/pairs.sql")]
        result=[]
        for row in accepted:
            measures=association(row,scope["baskets"])
            for direction in (("ab","ba") if metric=="KPI-22" else ("ab",)):
                num,den,value={
                    "KPI-21":(row["together"],scope["baskets"],measures["support"]),
                    "KPI-22":(row["together"],row["n_a" if direction=="ab" else "n_b"],measures[f"confidence_{direction}"]),
                    "KPI-23":(row["together"]*scope["baskets"],row["n_a"]*row["n_b"],measures["lift"]),
                }[metric]
                result.append(record(value=value,n=row["together"],numerator=num,denominator=den,coverage=scope,
                              extra={"a":row["a"],"b":row["b"],"direction":direction},
                              query="sql/phase04/pairs.sql + association"))
        return result
