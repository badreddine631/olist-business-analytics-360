"""Publish aggregate finance and inference tables without record-level identifiers."""
from collections import Counter
from datetime import date
from decimal import Decimal
import math

from .contracts import Filters, Window
from .finance import CONFIG, ZERO, FinanceMetrics, baskets, fraction, grouping, payments, read_query, reconciliation, scenarios
from .inference import REGIONS, SEED, adjust_p, effect, fit_linear, response_coverage


def month(row):
    return row["purchase_on"].replace(day=1)


def _payment_type(rows, total, method):
    data=payments(rows)
    return dict(method=method,**data,line_share=fraction(data["lines"],total["lines"]),
                order_reach=fraction(data["orders"],total["orders"]),
                amount_share=fraction(data["paid_brl"],total["paid_brl"]) if data["paid_brl"] is not None else None)


def _concentration(lines, method_rows):
    results=[]
    for scope,rows in [("all",lines),*grouping(lines,lambda r:r["status"]).items()]:
        if len({r["order_id"] for r in rows})<CONFIG["min_reporting_cell"]:
            continue
        by_order=grouping(rows,lambda r:r["order_id"])
        order_total=sorted((r["paid_brl"] for group in by_order.values()
                            if (r:=payments(group))["paid_brl"] is not None),reverse=True)
        amount=sum(order_total,ZERO)
        for share in (.01,.05,.10):
            count=math.ceil(len(order_total)*share)
            top=sum(order_total[:count],ZERO)
            results.append(dict(scope=scope,eligible_orders=len(order_total),share=f"{share:.2f}",top_orders=count,
                                total_brl=amount,top_brl=top,amount_share=fraction(top,amount)))
    common=[r for r in method_rows if r["method"]!="all" and r["amount_share"] is not None]
    return results, sum((r["amount_share"]**2 for r in common),ZERO)


def _stratum_money(row):
    if row["orders"]<CONFIG["min_reporting_cell"]:
        for key in list(row):
            if key not in {"period","scope","status"}:
                row[key]=None
        row["state"]="suppressed_small_cell"
    else:
        row["state"]="reported"
    return row


def financial_tables(store,window,overrides=None):
    rows=read_query(store,"finance_orders",window)
    full=read_query(store,"finance_orders",Window(date(2016,1,1),date(2019,1,1)))
    lines=read_query(store,"payments",window)
    delivered=read_query(store,"payments",window,Filters(status="delivered"))
    summary=[]
    for scope,orders in (("CO-01",rows),("historical_all_dates",full)):
        summary.extend([_stratum_money(dict(scope=scope,status=status,**reconciliation(part))) for status,part in
                        [("all",orders),*grouping(orders,lambda r:r["status"]).items()]])
    monthly=[]
    for dt,part in grouping(rows,month).items():
        monthly.extend(_stratum_money(dict(period=dt,status=status,**reconciliation(sub)))
                       for status,sub in [("all",part),*grouping(part,lambda r:r["status"]).items()])
    basket=baskets(rows)
    baskets_month=[dict(period=dt,**baskets(part)) for dt,part in grouping(rows,month).items()]
    method=[]; installments=[]; methods_month=[]; multiple=[]; amount_concentration=[]
    metrics={}
    for name,pool in (("all_statuses",lines),("delivered",delivered)):
        total=payments(pool)
        methods=grouping(pool,lambda r:r["method"])
        by_method=[_payment_type(part,total,key) for key,part in [("all",pool),*methods.items()]]
        method.extend(dict(scope=name,**row) for row in by_method)
        for key,part in methods.items():
            n=payments(part)["positive_installments"]
            for k,v in sorted(Counter(p["installments"] for p in part if p["installments"] and p["installments"]>0).items()):
                installments.append(dict(scope=name,method=key,installments=k,lines=v,positive_method_lines=n,share=fraction(v,n)))
        for dt,part in grouping(pool,month).items():
            methods_month.extend(dict(scope=name,period=dt,**_payment_type(sub,payments(part),k))
                                 for k,sub in [("all",part),*grouping(part,lambda r:r["method"]).items()])
        order_groups=grouping(pool,lambda r:r["order_id"])
        mix=Counter()
        for sub in order_groups.values():
            mix[(len(sub)>1,len({r["method"] for r in sub})>1)]+=1
        for (split,mixed),n in sorted(mix.items()):
            multiple.append(dict(scope=name,has_multiple_lines=split,has_multiple_methods=mixed,
                                 orders=n,total_paid_orders=total["orders"],share=fraction(n,total["orders"])))
        concentrations,hhi=_concentration(pool,by_method)
        amount_concentration.extend(dict(payment_scope=name,**r) for r in concentrations)
        metrics[name]={"payment":total,"payment_method_amount_hhi":hhi,"paying_orders_multiple_lines":sum(n for (k,_),n in mix.items() if k)}
    money=reconciliation(rows)
    delta_bands=Counter()
    for r in rows:
        d=r["payment_delta_brl"]
        if d is not None:
            label=("less_than_minus_100" if d< -100 else "minus_100_to_minus_1" if d< -1 else
                   "minus_1_to_minus_cent" if d<Decimal("-0.01") else "minus_cent" if d<0 else
                   "exact" if d==0 else "plus_cent" if d==Decimal(".01") else
                   "plus_cent_to_1" if d<=1 else "above_1_to_100" if d<=100 else "above_100")
            delta_bands[label]+=1
    kpis=FinanceMetrics(store)
    codes=("01","02","03","05","08","13","24","26","27","33","34","36","39","41","42","45","47")
    contract=[result for i in codes for result in kpis.result("KPI-"+i,window)]
    tables=dict(reconciliation_summary=summary,reconciliation_month=monthly,basket_month=baskets_month,
                payment_methods=method,payment_installments=installments,payment_month=methods_month,
                multiple_payments=multiple,payment_concentration=amount_concentration,
                signed_delta_bands=[dict(band=k,orders=v) for k,v in sorted(delta_bands.items())],
                freight_scenarios=scenarios(basket,overrides))
    return tables,dict(order_reconciliation=money,complete_basket=basket,payments=metrics,kpi_records=contract)


def inferential_tables(store,window):
    orders=read_query(store,"stat_orders",window,history_cut=CONFIG["seller_history_cut"])
    reviews=read_query(store,"stat_reviews",window)
    by_order={r["order_id"]:r for r in orders}
    multi_reviews=[dict(by_order[r["order_id"]],review_score=r["review_score"]) for r in reviews if r["order_id"] in by_order]
    analysis=[dict(id="C01",family="confirmatory",scope="all",**effect(orders))]
    for j,(region,rows) in enumerate(grouping(orders,lambda r:REGIONS.get(r["buyer_state"],"unknown")).items(),2):
        analysis.append(dict(id=f"C{j:02}",family="confirmatory",scope=region,**effect(rows,seed=SEED+j)))
    models=[]; sensitivity=[]; diagnoses=[]
    for kind in ("score","winsor","low"):
        coef,compare,diag=fit_linear(orders,kind)
        models.extend(coef);sensitivity.extend(compare);diagnoses.append(diag)
    headline=next((r for r in models if r["model"]=="score" and r["term"]=="late_by_day"),{})
    p=[r["p"] for r in analysis]+[headline.get("p")]
    adj=adjust_p(p,"holm")
    for row,value in zip(analysis,adj[:-1],strict=True):
        row["p_adjusted"]=value
        row["business_threshold"]=CONFIG["interest_score_points"]
    headline["p_adjusted"]=adj[-1]
    mono=[r for r in orders if r["seller_count"]==1]
    analyses=[
        ("first_score",orders,{"score":"review_alt_first"}),
        ("mean_score",orders,{"score":"review_alt_mean"}),
        ("late_timestamp",orders,{"late":"late_by_timestamp"}),
        ("complete_intervals",[r for r in orders if r["basket"] is not None and
                              all(r[k+"_seconds"] is not None for k in ("approval","preparation","transit","delivery"))],{}),
        ("review_line",multi_reviews,{"score":"review_score"}),
        ("mono_buyer",mono,{}),("mono_seller",mono,{"cluster":"seller_id"}),
    ]
    exploration=[dict(id=f"E{n+1:02}" if n<5 else f"S{n-4:02}",
        family="exploratory" if n<5 else "sensitivity",scope=scope,**effect(rows,seed=SEED+20+n,**options))
        for n,(scope,rows,options) in enumerate(analyses)]
    for row,adjusted in zip(exploration[:5],adjust_p([r["p"] for r in exploration[:5]],"bh"),strict=True):
        row["p_adjusted"]=adjusted
    coverage,bounds=response_coverage(orders)
    population=dict(delivered=len(orders),promise_eligible=sum(r["late_by_day"] is not None for r in orders),
                    reviewed_in_eligible=sum(r["late_by_day"] is not None and r["order_review_score"] is not None for r in orders),
                    eligible_known_buyer=sum(r["late_by_day"] is not None and r["order_review_score"] is not None
                                             and r["buyer_id"] is not None for r in orders),
                    order_reviews=len(multi_reviews),
                    mono_delivered=len(mono), model_estimated=diagnoses[0].get("n"))
    diagnostics=[]; residuals=[]; supports=[]
    for diag in diagnoses:
        model=diag.get("model")
        residuals.extend(dict(model=model,**r) for r in diag.get("deciles",[]))
        supports.extend(dict(model=model,**r) for r in diag.get("support",[]))
        diagnostics.append({k:v for k,v in diag.items() if k not in {"deciles","support"}})
    tables=dict(stat_confirmatory=analysis,stat_exploration=exploration,model_coefficients=models,model_sensitivity=sensitivity,
                model_diagnostics=diagnostics,model_support=supports,residual_deciles=residuals,
                response_coverage=coverage,nonresponse_bounds=[bounds])
    return tables,dict(population=population,bounds=bounds,gap=analysis[0],primary_model=headline)


def precision(value,key=""):
    if isinstance(value,dict):
        return {k:precision(v,k) for k,v in value.items()}
    if isinstance(value,(list,tuple)):
        return [precision(v,key) for v in value]
    if isinstance(value,float):
        if not math.isfinite(value):
            return None
        if key in {"p","p_adjusted"}:
            return f"{value:.5e}" if value>=1e-300 else "<1e-300"
        rounded=round(value,CONFIG["statistic_decimals"])
        return 0.0 if rounded==0 else rounded
    return value
