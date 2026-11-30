"""Pure analytics transformations. Currency remains Decimal or exact rational arithmetic."""

from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import groupby
from statistics import median

from .contracts import ratio

ZERO = Decimal(0)


def shift_month(month,offset):
    year,index=divmod(month.year*12+month.month-1+offset,12)
    return date(year,index+1,1)


def relative_change(current,base,ready):
    return ratio(current-base,base) if ready and current is not None and base is not None else None


def trailing_anomaly(history,current,score_limit=Decimal("3.5")):
    if len(history)!=3 or current is None or any(value is None for value in history):
        return None,"history_insufficient"
    center=median(history)
    mad=median([abs(x-center) for x in history])
    if not mad:
        return None,"dispersion_zero"
    score=abs(current-center)/(Decimal("1.4826")*mad)
    return score,"flagged" if score>=score_limit else "within_threshold"


def decompose(baseline,current):
    """Return exact Fraction components under the contractual order of effects."""
    common=[key for key in sorted(baseline.keys() & current.keys(),key=lambda k:k or "")
            if baseline[key]["priced_units"] and current[key]["priced_units"]]
    total_q0=sum(baseline[k]["priced_units"] for k in common)
    total_q1=sum(current[k]["priced_units"] for k in common)
    components={"volume":Fraction(0),"mix":Fraction(0),"price":Fraction(0),
                "new":Fraction(0),"discontinued":Fraction(0)}
    detail=[]
    for key in common:
        reads=[(int(p[key]["priced_units"]),Fraction(p[key]["gmv"])) for p in (baseline,current)]
        (n0,v0),(n1,v1)=reads
        s0,s1=Fraction(n0,total_q0),Fraction(n1,total_q1)
        p0,p1=v0/n0,v1/n1
        terms=dict(volume=(total_q1-total_q0)*s0*p0,mix=total_q1*(s1-s0)*p0,price=total_q1*s1*(p1-p0))
        for term,value in terms.items():
            components[term]+=value
        detail.append(dict(label=key,status="common",q0=n0,q1=n1,s0=s0,s1=s1,p0=p0,p1=p1,
                           gmv0=v0,gmv1=v1,**terms))
    for key in sorted((baseline.keys()|current.keys())-set(common),key=lambda k:k or ""):
        b,c=baseline.get(key,{}),current.get(key,{})
        v0,v1=Fraction(b.get("gmv") or 0),Fraction(c.get("gmv") or 0)
        status="new" if c.get("priced_units") else "discontinued" if b.get("priced_units") else "unknown"
        if status in components:
            components[status]+=v1-v0
        detail.append(dict(label=key,status=status,q0=b.get("priced_units",0),q1=c.get("priced_units",0),
                           s0=None,s1=None,p0=None,p1=None,gmv0=v0,gmv1=v1,volume=None,mix=None,price=None))
    delta=sum(Fraction(x["gmv"] or 0) for x in current.values())-sum(Fraction(x["gmv"] or 0) for x in baseline.values())
    return {**components,"delta":delta,"residual":delta-sum(components.values()),
            "common_categories":len(common),"base_priced_common":total_q0,"current_priced_common":total_q1},detail


def ranked_groups(rows):
    return sorted((r for r in rows if r["gmv"] is not None),
                  key=lambda r:(-r["gmv"], r["label"] is None,r["label"] or ""))


def concentration(rows,k):
    ranked=ranked_groups(rows)
    denominator=sum((x["gmv"] for x in ranked),ZERO)
    numerator=sum((x["gmv"] for x in ranked[:k]),ZERO)
    return numerator,denominator,ratio(numerator,denominator),len(ranked)


def score_values(values,prefer_high=True):
    """Midrank p=(rank_first+rank_last)/(2*n), rank 1=least preferred."""
    counts=Counter(values)
    if len(counts)==1:
        return {next(iter(counts)):3}
    n=sum(counts.values())
    scores={}
    prior=0
    for value in sorted(counts,reverse=not prefer_high):
        count=counts[value]
        numerator=5*(2*prior+count+1)
        scores[value]=(numerator+2*n-1)//(2*n)
        prior+=count
    return scores


def rfm(rows,reference,only_complete=False):
    points=[dict(r,recency=(reference-r["last_in_window"]).days) for r in rows]
    if only_complete:
        points=[r for r in points if r["complete_orders"]==r["orders"]]
    ranks=(score_values([r["recency"] for r in points],False),
           score_values([r["orders"] for r in points]),
           score_values([r["spend"] for r in points if r["spend"] is not None]))
    for row in points:
        r,f,m=ranks[0][row["recency"]],ranks[1][row["orders"]],ranks[2].get(row["spend"])
        if row["complete_orders"]<row["orders"] or m is None:
            segment="incomplete"
        elif r>=4 and f>=4:
            segment="recent_frequent"
        elif r>=4 and row["orders"]==1:
            segment="recent_one"
        elif r<=2:
            segment="more_distant"
        elif m>=4:
            segment="higher_observed_spend"
        else:
            segment="intermediate"
        row.update(r=r,f=f,m=m,segment=segment)
    return points


def buyer_summary(rows):
    owned=[r for r in rows if r["spend"] is not None]
    spend=sum((r["spend"] for r in owned),ZERO) if owned else None
    orders=sum(r["orders"] for r in rows)
    complete=sum(r["complete_orders"] for r in rows)
    repeats=sum(r["orders"]>=2 for r in rows)
    prior=sum(r["has_prior"] for r in rows)
    return {"buyers":len(rows),"repeat_buyers":repeats,"repeat_rate":ratio(repeats,len(rows)),
            "orders":orders,"complete_orders":complete,"complete_share":ratio(complete,orders),
            "buyers_with_spend":len(owned),"spend":spend,"spend_per_observed":ratio(spend,len(owned)),
            "prior_observed":prior,"first_observed_in_window":len(rows)-prior,
            "spend_median":median(r["spend"] for r in owned) if owned else None}


def abc_products(rows,threshold_a,threshold_b):
    positive=sorted((r for r in rows if r["gmv"] is not None and r["gmv"]>0),
                    key=lambda r:(-r["gmv"],r["product_id"]))
    total=sum((r["gmv"] for r in positive),ZERO)
    prior=ZERO
    assigned=[]
    for gmv,block in groupby(positive,key=lambda r:r["gmv"]):
        block=list(block)
        cls="A" if prior<=threshold_a*total else "B" if prior<=threshold_b*total else "C"
        assigned.extend(dict(r,abc=cls,prior_gmv=prior,universe_gmv=total) for r in block)
        prior+=gmv*len(block)
    assigned.extend(dict(r,abc="N/D" if r["gmv"] is None else "zero",prior_gmv=None,universe_gmv=total)
                    for r in rows if r["gmv"] is None or r["gmv"]<=0)
    return assigned


def association(pair,number_of_baskets):
    together,a,b=(pair[field] for field in ("together","n_a","n_b"))
    return dict(pair,support=ratio(together,number_of_baskets),confidence_ab=ratio(together,a),
                confidence_ba=ratio(together,b),lift=ratio(together*number_of_baskets,a*b))


def basket_scope(rows):
    return {"baskets":sum(r["baskets"] for r in rows),"unit_baskets":sum(r["baskets"] for r in rows if r["distinct_products"]==1),
            "combinations":sum(r["baskets"]*r["distinct_products"]*(r["distinct_products"]-1)//2 for r in rows),
            "lines":sum(r["lines"] for r in rows)}


def suppress_partition(rows,contributor_field,fields_to_mask,minimum=10):
    """Suppress positive small cells and add a disjoint companion if exactly one is hidden."""
    hidden={index for index,row in enumerate(rows) if 0<row[contributor_field]<minimum}
    if len(hidden)==1:
        candidates=[(row[contributor_field],i) for i,row in enumerate(rows)
                    if i not in hidden and row[contributor_field]>=minimum]
        if candidates:
            hidden.add(min(candidates)[1])
    return [({**r,**dict.fromkeys(fields_to_mask),"privacy_state":"suppressed"} if i in hidden
             else {**r,"privacy_state":"reported"}) for i,r in enumerate(rows)]
