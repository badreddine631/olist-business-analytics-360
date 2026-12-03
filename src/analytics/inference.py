"""Prespecified clustered inference and diagnostics for the historical STAT population."""
from collections import Counter
from datetime import date
import math

import numpy as np
from scipy import stats

from .finance import CONFIG, grouping

ALPHA=CONFIG["alpha"]
MIN_ARM=CONFIG["min_per_arm"]
MIN_CLUSTERS=CONFIG["min_clusters_per_arm"]
REPLICATES=CONFIG["bootstrap_replicates"]
SEED=CONFIG["seed"]
HISTORY_CUT=date.fromisoformat(CONFIG["seller_history_cut"])
REGIONS={
    **dict.fromkeys(("AC","AP","AM","PA","RO","RR","TO"),"north"),
    **dict.fromkeys(("AL","BA","CE","MA","PB","PE","PI","RN","SE"),"northeast"),
    **dict.fromkeys(("DF","GO","MT","MS"),"center_west"),
    **dict.fromkeys(("ES","MG","RJ","SP"),"southeast"),
    **dict.fromkeys(("PR","RS","SC"),"south"),
}


def adjust_p(values,method):
    if method not in {"holm","bh"}:
        raise ValueError("Unknown multiplicity correction")
    # Keep the full prespecified family size even when an estimate is unavailable.
    ordered=sorted(((i,p) for i,p in enumerate(values) if p is not None),key=lambda pair:pair[1])
    out=[None]*len(values)
    last=0.0 if method=="holm" else 1.0
    iterator=range(len(ordered)) if method=="holm" else range(len(ordered)-1,-1,-1)
    for rank in iterator:
        index,p=ordered[rank]
        if method=="holm":
            last=max(last,p*(len(values)-rank))
        else:
            last=min(last,p*len(values)/(rank+1))
        out[index]=min(last,1.0)
    return out


def _bootstrap(cluster_totals,seed,replicates):
    rng=np.random.default_rng(seed)
    n=len(cluster_totals)
    output=[]
    for start in range(0,replicates,32):
        indices=rng.integers(n,size=(min(32,replicates-start),n),dtype=np.int32)
        values=cluster_totals[indices,:].sum(axis=1)
        valid=values[(values[:,1]>0)&(values[:,3]>0)]
        output.extend(valid[:,0]/valid[:,1]-valid[:,2]/valid[:,3])
    return np.asarray(output)


def effect(rows,score="order_review_score",late="late_by_day",cluster="buyer_id",seed=SEED,replicates=REPLICATES):
    usable=[(r[cluster],bool(r[late]),float(r[score])) for r in rows
            if r[cluster] is not None and r[late] is not None and r[score] is not None]
    clusters=sorted({key for key,_,_ in usable})
    lookup={key:index for index,key in enumerate(clusters)}
    totals=np.zeros((len(clusters),4))
    scores={False:[],True:[]}
    for key,arm,value in usable:
        offset=0 if arm else 2
        totals[lookup[key],offset:offset+2]+=(value,1)
        scores[arm].append(value)
    g=len(clusters)
    n1,n0=len(scores[True]),len(scores[False])
    c1,c0=(int(np.count_nonzero(totals[:,i])) for i in (1,3))
    row=dict(n_late=n1,n_on_time=n0,clusters=g,clusters_late=c1,clusters_on_time=c0,
             n_excluded=len(rows)-n1-n0,cluster=cluster,replicates=0,estimate=None,
             ci_low=None,ci_high=None,p=None,state="insufficient_support")
    if min(n1,n0)<MIN_ARM or min(c1,c0)<MIN_CLUSTERS:
        return row
    if replicates<2000:
        raise ValueError("The statistical plan requires at least 2000 replicates")
    sum1,_,sum0,_=totals.sum(axis=0)
    m1,m0=sum1/n1,sum0/n0
    delta=m1-m0
    influence=(totals[:,0]-m1*totals[:,1])/n1-(totals[:,2]-m0*totals[:,3])/n0
    se=math.sqrt(float(influence@influence)*g/(g-1))
    sample=_bootstrap(totals,seed,replicates)
    lo,hi=np.quantile(sample,(ALPHA/2,1-ALPHA/2)) if len(sample)>=2000 else (None,None)
    pooled_var=(np.var(scores[True],ddof=1)*(n1-1)+np.var(scores[False],ddof=1)*(n0-1))/(n1+n0-2)
    g_hedges=(delta/math.sqrt(pooled_var))*(1-3/(4*(n1+n0)-9)) if pooled_var>0 else None
    trimmed=float(stats.trim_mean(scores[True],0.1)-stats.trim_mean(scores[False],0.1))
    return dict(row,mean_late=m1,mean_on_time=m0,estimate=delta,ci_low=float(lo) if lo is not None else None,
                ci_high=float(hi) if hi is not None else None,se=se,replicates=len(sample),
                trimmed_delta_10pct=trimmed,hedges_g=g_hedges,
                p=float(2*stats.t.sf(abs(delta/se),g-1)) if se else None,
                state="estimated" if lo is not None and se else "degenerate_variance")


def _cluster_meat(xu,identifiers):
    index={value:i for i,value in enumerate(sorted(set(identifiers)))}
    g=len(index)
    sums=np.zeros((g,xu.shape[1]))
    np.add.at(sums,[index[v] for v in identifiers],xu)
    return sums.T@sums, g


def cluster_covariance(x,residual,bread,identifiers):
    meat,g=_cluster_meat(x*residual[:,None],identifiers)
    n,p=x.shape
    if g<=p:
        return None,g
    correction=(g/(g-1))*((n-1)/(n-p))
    return correction*(bread@meat@bread),g


def _coef_row(beta,cov,index,df):
    estimate=float(beta[index])
    variance=cov[index,index] if cov is not None else float("nan")
    if not np.isfinite(variance) or variance<=0:
        return dict(estimate=estimate,se=None,ci_low=None,ci_high=None,p=None)
    se=math.sqrt(variance)
    band=float(stats.t.ppf(1-ALPHA/2,df))*se
    return dict(estimate=estimate,se=se,ci_low=estimate-band,ci_high=estimate+band,
                p=float(2*stats.t.sf(abs(estimate/se),df)))


def _seller_level(row):
    x=row["seller_history"]
    a,b=CONFIG["seller_group_breaks"]
    return "prior_0_9" if x<a else "prior_10_99" if x<b else "prior_100_plus"


def model_data(orders,winsor=False,low=False):
    sample=[r for r in orders if r["purchase_on"]>=HISTORY_CUT and r["seller_count"]==1 and
            r["seller_id"] is not None and r["buyer_id"] is not None and r["buyer_state"] in REGIONS and
            r["basket"] is not None and r["late_by_day"] is not None and r["order_review_score"] is not None]
    n=len(sample)
    if not n:
        return [],None,None,[],None
    raw=np.array([float(r["basket"]) for r in sample])
    cap=float(np.quantile(raw,CONFIG["sensitivity_winsor_quantile"])) if winsor else None
    amount=np.minimum(raw,cap) if winsor else raw
    names=["intercept","late_by_day","log1p_basket"]
    x=[np.ones(n),np.array([r["late_by_day"] for r in sample],dtype=float),np.log1p(amount)]
    features=[
        ("month","2018-01",np.array([r["purchase_on"].isoformat()[:7] for r in sample])),
        ("uf","SP",np.array([r["buyer_state"] for r in sample])),
        ("volume","prior_0_9",np.array([_seller_level(r) for r in sample])),
    ]
    for family,reference,values in features:
        if reference not in values:
            raise ValueError("Prespecified reference level absent")
        for value in sorted(set(values)-{reference}):
            names.append(f"{family}:{value}")
            x.append((values==value).astype(float))
    y=np.array([r["order_review_score"]<=2 if low else r["order_review_score"] for r in sample],dtype=float)
    return sample,np.column_stack(x),y,names,cap


def fit_linear(orders,kind="score"):
    sample,x,y,names,cap=model_data(orders,winsor=kind=="winsor",low=kind=="low")
    if x is None:
        return [],[],dict(state="empty")
    n,p=x.shape
    buyer=[r["buyer_id"] for r in sample]
    seller=[r["seller_id"] for r in sample]
    arm=x[:,1].astype(bool)
    if min(arm.sum(),(~arm).sum())<MIN_ARM or min(len({b for b,l in zip(buyer,arm) if l==a}) for a in (False,True))<MIN_CLUSTERS:
        return [],[],dict(state="insufficient_support",n=n)
    beta,_,rank,_=np.linalg.lstsq(x,y,rcond=None)
    if rank!=p or n<=p:
        return [],[],dict(state="rank_deficient",n=n,parameters=p,rank=int(rank))
    residual=y-x@beta
    bread=np.linalg.inv(x.T@x)
    leverage=np.sum((x@bread)*x,axis=1)
    # A singleton factor level can have h=1 exactly. Report unsupported HC3/Cook for that row.
    valid_h=(1-leverage)>1e-10
    u_hc3=np.divide(residual,1-leverage,out=np.zeros(n),where=valid_h)
    hc3=bread@((x*u_hc3[:,None]).T@(x*u_hc3[:,None]))@bread if valid_h.all() else None
    cb,gb=cluster_covariance(x,residual,bread,buyer)
    cs,gs=cluster_covariance(x,residual,bread,seller)
    intersection,gi=cluster_covariance(x,residual,bread,list(zip(buyer,seller)))
    both=cb+cs-intersection if all(v is not None for v in (cb,cs,intersection)) else None
    coefficients=[dict(model=kind,term=name,clusters=gb,**_coef_row(beta,cb,i,gb-1)) for i,name in enumerate(names)]
    sensitivity=[dict(model=kind,covariance=label,clusters=g,**_coef_row(beta,cov,1,g-1))
                 for label,cov,g in (("buyer_CR1",cb,gb),("seller_CR1",cs,gs),("two_way",both,min(gb,gs)),("HC3",hc3,n))]
    error=float(residual@residual)
    ss=float((y-y.mean())@(y-y.mean()))
    rms=math.sqrt(error/n)
    fitted=x@beta
    vif=np.diag(bread)[1:]*np.sum((x[:,1:]-x[:,1:].mean(axis=0))**2,axis=0)
    vif_max=int(np.argmax(vif))
    normed=(x[:,1:]-x[:,1:].mean(axis=0))/x[:,1:].std(axis=0)
    cooks=(u_hc3**2)*leverage/(p*(error/(n-p))) if error>0 else np.zeros(n)
    squared=residual**2
    aux=np.linalg.lstsq(x,squared,rcond=None)[0]
    ss_aux=float(np.sum((squared-squared.mean())**2))
    lm=n*(1-float(np.sum((squared-x@aux)**2))/ss_aux) if ss_aux else None
    predictions_bounds=(0,1) if kind=="low" else (1,5)
    ordered=np.argsort(fitted,kind="stable")
    decile=[dict(decile=i+1,n=len(idx),fitted_mean=float(np.mean(fitted[idx])),
                 residual_mean=float(np.mean(residual[idx])),residual_sd=float(np.std(residual[idx])))
            for i,idx in enumerate(np.array_split(ordered,10))]
    support=[dict(level=term,n=int(x[:,i].sum()),late=int((x[:,i]>0).dot(arm.astype(int))))
             for i,term in enumerate(names) if ":" in term]
    diag=dict(state="estimated" if cb is not None else "insufficient_buyer_clusters",model=kind,n=n,parameters=p,
              rank=int(rank),n_late=int(arm.sum()),n_on_time=int((~arm).sum()),buyer_clusters=gb,
              seller_clusters=gs,buyer_seller_clusters=gi,
              unadjusted_same_sample=float(y[arm].mean()-y[~arm].mean()),
              mean_late=float(y[arm].mean()),mean_on_time=float(y[~arm].mean()),
              r2=1-error/ss if ss else None,rmse=rms,
              bp_lm_descriptive=lm,bp_df=p-1,condition_standardized=float(np.linalg.cond(normed)),
              max_vif=float(vif[vif_max]),max_vif_term=names[vif_max+1],leverage_max=float(leverage.max()),
              hc3_no_support=int((~valid_h).sum()),cook_max=float(cooks[valid_h].max()) if valid_h.any() else None,
              cook_above_4_over_n=int((cooks[valid_h]>4/n).sum()),
              outside_prediction=int(((fitted<predictions_bounds[0])|(fitted>predictions_bounds[1])).sum()),
              residual_quantiles=np.quantile(residual,[.01,.25,.5,.75,.99]).tolist(),
              amount_cap=cap,deciles=decile,support=support)
    return coefficients,sensitivity,diag


def response_coverage(rows):
    results=[]
    for level,scope in [("all",rows),*grouping(rows,lambda r:REGIONS.get(r["buyer_state"],"unknown")).items()]:
        for late in (False,True):
            subset=[r for r in scope if r["late_by_day"] is late]
            scored=[r["order_review_score"] for r in subset if r["order_review_score"] is not None]
            missing=len(subset)-len(scored)
            summarise=lambda group: float(np.median([float(r["basket"]) for r in group
                                                     if r["basket"] is not None])) if any(
                r["basket"] is not None for r in group) else None
            if len(subset)<CONFIG["min_reporting_cell"]:
                continue
            results.append(dict(region=level,late=late,orders=len(subset),with_review=sum(bool(r["review_rows"]) for r in subset),
                scored=len(scored),missing=missing,coverage=len(scored)/len(subset),
                median_basket_scored=summarise([r for r in subset if r["order_review_score"] is not None]),
                median_basket_missing=summarise([r for r in subset if r["order_review_score"] is None]),
                bound_low=(sum(scored)+missing)/len(subset),bound_high=(sum(scored)+5*missing)/len(subset)))
    all_groups={x["late"]:x for x in results if x["region"]=="all"}
    bounds={}
    if all_groups.keys()=={False,True}:
        bounds={"delta_lower":all_groups[True]["bound_low"]-all_groups[False]["bound_high"],
                "delta_upper":all_groups[True]["bound_high"]-all_groups[False]["bound_low"]}
    return results,bounds
