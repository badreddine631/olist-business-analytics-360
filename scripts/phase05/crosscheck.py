"""Compare Phase 05 PostgreSQL projections and scores with original CSV calculations."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter

from scripts.phase04.__main__ import EXPECTED, log_json
from src.analytics.contracts import configured_window
from src.analytics.phase05 import STAGES, rows_for, scorecard, seller_profiles
from src.analytics.store import open_store

from .oracle import ARCHIVE, distance_pair, order_measures, phase05, profiles_from_csv


def expect(yes,check):
    if not yes:
        raise AssertionError(f"CSV comparison differs in {check}")


def verify(store,path):
    window=configured_window()
    raw,lines,associations,raw_reviews,sample,reference,sellers=phase05(path,window.start,window.end)
    orders=rows_for(store,"orders",window)
    items=rows_for(store,"items",window)
    reviews=rows_for(store,"reviews",window)
    expect(len(raw)==len(orders),"orders and dates")
    expect(len(lines)==len(items),"lines and dates")
    chosen={}
    state_month=Counter()
    for r in orders:
        oid=r["order_id"]
        comparison=order_measures(raw[oid],raw_reviews[oid])
        chosen[oid]=comparison
        state_month[r["purchase_on"].replace(day=1),r["status"]]+=1
        a=(r["buyer_id"],r["buyer_state"],r["status"],r["purchase_on"],
           tuple(r[f"{k}_seconds"] for k in STAGES),r["late_by_day"],r["late_by_timestamp"],
           r["review_rows"],r["order_review_score"],r["review_alt_first"])
        expect(a==comparison[:-1],"per-order timing, promises, joins and review choice")
        mean,reference_mean=r["review_alt_mean"],comparison[-1]
        expect(mean==reference_mean or mean is not None and reference_mean is not None and
               abs(mean-reference_mean)<=Decimal("0.000000000001"),"eligible mean")
        expect((r["seller_count"] or 0)==len(associations[oid]),"seller count classification")
    raw_projection={(oid,*rr) for oid,rs in raw_reviews.items() for rr in rs}
    view_projection={(r["order_id"],r["review_id"],r["review_score"],r["created_at"],r["answered_at"],
                       r["title_present"],r["message_present"]) for r in reviews}
    expect(view_projection==raw_projection and len(reviews)==len(raw_projection),"compounded review key and presence flags")
    def money(value):
        return None if value is None else int(value*100)
    projected={(r["order_id"],r["order_item_id"]):(r["seller_id"],r["category_code"],money(r["price"]),money(r["freight_value"])) for r in items}
    expect(projected==lines,"money, ordinal, seller and category")
    raw_sellers=profiles_from_csv(raw,lines,associations,chosen)
    sql_sellers=seller_profiles(orders,items)
    expect(raw_sellers.keys()==sql_sellers.keys(),"seller inventory")
    for key,p in raw_sellers.items():
        sql=sql_sellers[key]
        reviews=p["reviews"]
        flags=p["delays"]
        a=(sql["item_rows"],sql["associated_orders"],sql["active_months"],money(sql["gmv"]),
           sql["review_n"],sql["review_sum"],sql["promised_n"],sql["late_n"])
        b=(p["lines"],len(p["orders"]),len(p["months"]),p["gmv"],len(reviews),sum(reviews),len(flags),sum(flags))
        expect(a==b,"seller denominators, activity and sums")
        for minimum in (20,30,50):
            for weight in (30,50,70):
                observed=scorecard(sql,minimum,weight)
                if min(len(reviews),len(flags))<minimum:
                    expect(observed is None,"seller missing minimum")
                else:
                    expected=(weight*Fraction(len(flags)-sum(flags),len(flags))
                              +(100-weight)*Fraction(sum(reviews)-len(reviews),4*len(reviews)))
                    decimal=Decimal(expected.numerator)/expected.denominator
                    expect(abs(observed-decimal)<Decimal("1e-22"),"scorecard weighted sensitivity")
    sql_lines={(r["order_id"],r["order_item_id"]):r for r in items}
    valid=0
    max_error=0
    for key in sample:
        seller=lines[key][0]
        distance_state,distance=distance_pair(raw[key[0]][1][1:],sellers[seller],reference)
        projected=sql_lines[key]
        expect(projected["distance_state"]==distance_state,"independent sampled references")
        observed=projected["cep_distance_km"]
        if observed is not None and distance is not None:
            err=abs(observed-distance)
            expect(err<1e-7,"Haversine sampled distances")
            max_error=max(max_error,err)
            valid+=1
        else:
            expect(observed==distance,"distance NULL")
    return dict(status="PASS",release_key=store.release,source_sha256=ARCHIVE,orders=len(orders),reviews=len(raw_projection),
                lines=len(lines),month_state_cells=len(state_month),sellers=len(raw_sellers),scorecard_scenarios=9,
                geo_item_sample=len(sample),geo_sample_distances_valid=valid,geo_sample_references=len(reference),
                distance_max_error_km=max_error,distance_tolerance_km=1e-7,review_mean_tolerance_points="1e-12",
                money_tolerance_cent=0,count_tolerance=0,privacy="Only presence booleans from comment fields")


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--zip",type=Path,required=True)
    arg.add_argument("--out",type=Path,required=True)
    a=arg.parse_args()
    start=perf_counter()
    with open_store(expected_release=EXPECTED) as store:
        report=verify(store,a.zip)
    log_json(a.out,report)
    print(f"PASS independent Phase 05 CSV/PostgreSQL in {perf_counter()-start:.3f}s")
