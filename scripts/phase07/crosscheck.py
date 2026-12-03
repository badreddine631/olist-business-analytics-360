"""Independent finance, ranking and regression checks against original Olist CSVs."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import file_digest
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy import linalg,stats
from threadpoolctl import threadpool_limits

from scripts.phase04.__main__ import INPUT, log_json

START="2017-02-01"
END="2018-09-01"
FIT="2018-01"


def source_rows(archive,stem):
    [member]=[f for f in archive.namelist() if f.endswith("/olist_"+stem+"_dataset.csv")]
    with archive.open(member) as data, TextIOWrapper(data,encoding="utf-8-sig",newline="") as lines:
        yield from csv.DictReader(lines)


def cents(token):
    token=token.strip()
    return int(Decimal(token)*100) if token else None


def check_state(price,fee,pay):
    if not price or not pay:
        return "only_items" if price else "only_payments" if pay else "neither",None
    if None in (*price,*fee,*pay):
        return "invalid_amount",None
    delta=sum(pay)-sum(price)-sum(fee)
    return ("exact" if delta==0 else "one_cent" if abs(delta)==1 else "outside_one_cent"),delta


def finance_groups(orders,items,payments):
    results=defaultdict(Counter)
    baskets=Counter()
    for key,(dt,state,_) in orders.items():
        pools=[("historical_all_dates",state),("historical_all_dates","all")]
        inside=START<=dt[:10]<END
        if inside:
            pools += [("CO-01",state),("CO-01","all"),(dt[:7]+"-01",state),(dt[:7]+"-01","all")]
        merchandise,fees=items.get(key,([],[]))
        paid=payments.get(key,[])
        bucket,delta=check_state(merchandise,fees,paid)
        for group in pools:
            r=results[group]
            r["orders"]+=1
            r[bucket]+=1
            r["item_presence"]+=bool(merchandise)
            r["payment_presence"]+=bool(paid)
            r["complete_items"]+=bool(merchandise) and None not in (*merchandise,*fees)
            r["complete_payments"]+=bool(paid) and None not in paid
            if delta is not None:
                r["comparable"]+=1
                r["merchandise_brl"]+=sum(merchandise)
                r["freight_brl"]+=sum(fees)
                r["basket_brl"]+=sum(merchandise)+sum(fees)
                r["paid_brl"]+=sum(paid)
                r["signed_delta_brl"]+=delta
                r["abs_delta_brl"]+=abs(delta)
        if inside and state=="delivered" and merchandise and all(x is not None and x>=0 for x in merchandise+fees):
            baskets["n"]+=1
            baskets["merchandise_brl"]+=sum(merchandise)
            baskets["freight_brl"]+=sum(fees)
            baskets["basket_brl"]+=sum(merchandise)+sum(fees)
    return results,baskets


def alternative_fit(sample):
    """Frisch–Waugh–Lovell with pivoted QR via LAPACK Gelsy, independent of production fit."""
    late=np.array([r[2] for r in sample],dtype=float)
    y=np.array([r[3] for r in sample],dtype=float)
    features=[np.ones(len(sample)),np.log1p(np.array([r[4] for r in sample])/100)]
    for index,reference in ((5,"2018-01"),(6,"SP"),(7,"prior_0_9")):
        values=np.array([r[index] for r in sample])
        features.extend((values==key).astype(float) for key in sorted(set(values)-{reference}))
    controls=np.column_stack(features)
    projection,_,rank,_=linalg.lstsq(controls,np.column_stack([late,y]),lapack_driver="gelsy")
    perpendicular=np.column_stack([late,y])-controls@projection
    d,z=perpendicular.T
    beta=float((d@z)/(d@d))
    errors=z-beta*d
    scores=defaultdict(float)
    for row,di,ui in zip(sample,d,errors,strict=True):
        scores[row[0]]+=di*ui
    g=len(scores);n=len(sample);p=rank+1
    se=(g/(g-1)*(n-1)/(n-p)*sum(x*x for x in scores.values())/(d@d)**2)**.5
    ci=stats.t.ppf(.975,g-1)*se
    return dict(n=n,estimate=beta,se=float(se),low=float(beta-ci),high=float(beta+ci),buyers=g)


def verify(source,publication):
    with source.open("rb") as f:
        assert file_digest(f,"sha256").hexdigest()==INPUT
    with ZipFile(source) as a:
        orders={}
        eligibility={}
        for r in source_rows(a,"orders"):
            oid=r["order_id"]
            dt=r["order_purchase_timestamp"].strip()
            status=r["order_status"]
            orders[oid]=(dt,status,r["customer_id"])
            delivered=r["order_delivered_customer_date"]
            promise=r["order_estimated_delivery_date"]
            if status=="delivered" and delivered and promise and delivered>=dt and promise[:10]>=dt[:10] and START<=dt[:10]<END:
                eligibility[oid]=int(delivered[:10]>promise[:10])
        items={}
        sellers=defaultdict(set)
        for r in source_rows(a,"order_items"):
            oid=r["order_id"]
            merchandise,freight=items.setdefault(oid,([],[]))
            merchandise.append(cents(r["price"]));freight.append(cents(r["freight_value"]))
            sellers[oid].add(r["seller_id"])
        payment=defaultdict(list)
        methods=defaultdict(Counter)
        reach=defaultdict(set)
        installment_mix=Counter()
        for r in source_rows(a,"order_payments"):
            oid=r["order_id"]
            amount=cents(r["payment_value"])
            installments=int(r["payment_installments"]) if r["payment_installments"].strip() else None
            payment[oid].append(amount)
            dt,st,_=orders[oid]
            if START<=dt[:10]<END:
                scopes=["all_statuses","delivered"] if st=="delivered" else ["all_statuses"]
                for scope in scopes:
                    for m in {r["payment_type"].strip() or "unknown","all"}:
                        k=(scope,m)
                        c=methods[k]
                        c["lines"]+=1
                        c["valid_values"]+=amount is not None and amount>=0
                        c["paid_brl"]+=amount if amount is not None and amount>=0 else 0
                        c["zero_values"]+=amount==0
                        c["positive_installments"]+=installments is not None and installments>0
                        c["zero_installments"]+=installments==0
                        c["unknown_installments"]+=installments is None
                        c["negative_installments"]+=installments is not None and installments<0
                        reach[k].add(oid)
                        if m!="all" and installments is not None and installments>0:
                            installment_mix[scope,m,installments]+=1
        buyers={r["customer_id"]:(r["customer_unique_id"],r["customer_state"]) for r in source_rows(a,"customers")}
        latest={}
        for r in source_rows(a,"order_reviews"):
            oid=r["order_id"]
            score=int(r["review_score"]) if r["review_score"].strip() else 0
            c,h=r["review_creation_date"],r["review_answer_timestamp"]
            if oid not in eligibility or not 1<=score<=5 or not c or not h or h<c:
                continue
            key=(h,c)
            old=latest.get(oid)
            if old is None or key>old[0] or key==old[0] and r["review_id"]<old[1]:
                latest[oid]=(key,r["review_id"],score)
    financial,basket=finance_groups(orders,items,payment)
    def read(name):
        with (publication/"tables"/(name+".csv")).open(encoding="utf-8",newline="") as f:
            return list(csv.DictReader(f))
    verifiable=0
    fields=("orders","comparable","merchandise_brl","freight_brl","basket_brl","paid_brl","signed_delta_brl","abs_delta_brl",
        "exact","one_cent","outside_one_cent","only_items","only_payments","neither","invalid_amount",
        "item_presence","payment_presence","complete_items","complete_payments")
    for row in [*read("reconciliation_summary"),*read("reconciliation_month")]:
        if row["state"]!="reported":
            continue
        counter=financial[(row.get("scope") or row["period"],row["status"])]
        for field in fields:
            value=row[field]
            if field.endswith("_brl"):
                assert cents(value)==(counter[field] if counter["comparable"] else None), (field,row["status"])
            else:
                assert int(value)==counter[field],(field,row["status"])
        verifiable+=1
    for row in read("payment_methods"):
        k=(row["scope"],row["method"])
        for f,v in methods[k].items():
            if f=="paid_brl":
                assert cents(row[f])==v
            else:
                assert int(row[f])==v
        assert int(row["orders"])==len(reach[k])
    reported_installments={(r["scope"],r["method"],int(r["installments"])):int(r["lines"])
                           for r in read("payment_installments")}
    assert reported_installments==dict(installment_mix)
    for field in ("freight_brl","merchandise_brl","basket_brl"):
        assert sum(cents(r[field]) for r in read("basket_month"))==basket[field]
    assert sum(int(r["n"]) for r in read("basket_month"))==basket["n"]
    daily_history=Counter()
    for oid,(dt,status,_) in orders.items():
        if status=="delivered" and START<=dt[:10]<"2018-01-01":
            daily_history.update(sellers[oid])
    observations=[]
    fit=[]
    for oid,m in sorted(latest.items()):
        late=eligibility[oid]
        customer=buyers[orders[oid][2]]
        score=m[2]
        if customer[0]:
            observations.append((customer[0],late,score))
        dt=orders[oid][0]
        if dt[:7]>=FIT and len(sellers[oid])==1 and customer[1] and customer[0]:
            [seller]=sellers[oid]
            c=daily_history[seller]
            band="prior_0_9" if c<10 else "prior_10_99" if c<100 else "prior_100_plus"
            merch,fee=items[oid]
            if all(x is not None and x>=0 for x in merch+fee):
                fit.append((customer[0],seller,late,score,sum(merch)+sum(fee),dt[:7],customer[1],band))
    groups=[list(filter(lambda r:r[1]==flag,observations)) for flag in (1,0)]
    n1,n0=map(len,groups)
    averages=[sum(row[2] for row in g)/len(g) for g in groups]
    expected=averages[0]-averages[1]
    row=next(r for r in read("stat_confirmatory") if r["scope"]=="all")
    assert (n1,n0)==(int(row["n_late"]),int(row["n_on_time"]))
    assert abs(float(row["estimate"])-expected)<=.0000005
    # Alternative Poisson-cluster bootstrap for the same unadjusted estimand.
    buckets=defaultdict(lambda:[0,0,0,0])
    for k,a,v in observations:
        j=0 if a else 2
        buckets[k][j]+=v
        buckets[k][j+1]+=1
    table=np.array([buckets[k] for k in sorted(buckets)])
    rng=np.random.default_rng(11308)
    values=[]
    for _ in range(75):
        weights=rng.poisson(1,size=(32,len(table)))
        sums=weights@table
        values.extend(sums[:,0]/sums[:,1]-sums[:,2]/sums[:,3])
    lo,hi=np.quantile(values,[.025,.975])
    assert abs(float(row["ci_low"])-lo)<.02 and abs(float(row["ci_high"])-hi)<.02
    fit_ind=alternative_fit(fit)
    model=next(r for r in read("model_coefficients") if r["model"]=="score" and r["term"]=="late_by_day")
    assert int(model["clusters"])==fit_ind["buyers"]
    for field,other in (("estimate","estimate"),("se","se"),("ci_low","low"),("ci_high","high")):
        assert abs(float(model[field])-fit_ind[other])<=.0000005,field
    return dict(status="PASS",source_sha256=INPUT,financial_sections_verified=verifiable,
                independently_reconciled_orders=len(orders),method_cells=len(methods),
                valid_baskets=basket["n"],installment_cells=len(installment_mix),monetary_tolerance_cent=0,
                statistical=dict(n_late=n1,n_on_time=n0,score_gap=expected,
                                 alternative_poisson_ci=[float(lo),float(hi)],poisson_replicates=len(values),
                                 prespecified_different_bootstrap_comparison_points=.02,
                                 model=fit_ind,publication_rounding_tolerance_points=.0000005))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--zip",type=Path,required=True)
    p.add_argument("--evidence",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    with threadpool_limits(limits=1):
        output=verify(args.zip,args.evidence)
    log_json(args.out,output)
    print("PASS independent financial CSV and alternative statistical verification")
