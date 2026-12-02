"""Independent CSV oracle for acquisition, dated outcomes and geographic samples."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from bisect import bisect_left
from fractions import Fraction
from hashlib import sha256
from zipfile import ZipFile
from statistics import median
from math import acos,cos,fsum,radians,sin

from scripts.phase05.oracle import archive_guard, cents, city, postcode, read, reference, spherical, STATES, time


def lead_data(archive):
    return ({r["mql_id"]:r for r in read(archive,"olist_marketing_qualified_leads_dataset")},
            {r["mql_id"]:r for r in read(archive,"olist_closed_deals_dataset")})


def date_contact(lead):
    return date.fromisoformat(lead["first_contact_date"])


def timing(lead,deal):
    if deal is None:
        return None,"no_observed_deal"
    event=time(deal["won_date"])
    return event, "missing_date" if event is None else "before_contact" if event.date()<date_contact(lead) else "valid"


def funnel(leads,deals,cutoff,horizon,mature=None):
    counts=Counter()
    for key,lead in leads.items():
        contact=date_contact(lead)
        won,quality=timing(lead,deals.get(key))
        days=(won.date()-contact).days if won is not None else None
        # An invalid published agreement is excluded before evaluating chronology.
        if quality in ("before_contact","missing_date"):
            counts["invalid"]+=1
            continue
        if (cutoff-contact).days<(mature or horizon):
            counts["censored"]+=1
            continue
        counts["eligible"]+=1
        if days is None:
            counts["no_deal_observed"]+=1
        elif days<horizon and won.date()<cutoff:
            counts["converted"]+=1
        elif won.date()>=cutoff:
            counts["outside_observation"]+=1
        else:
            counts["after_horizon"]+=1
    return counts


def read_commerce(archive,co_start,co_end):
    customers={r["customer_id"]:r for r in read(archive,"olist_customers_dataset")}
    sellers={r["seller_id"]:r for r in read(archive,"olist_sellers_dataset")}
    facts={}
    purchases={}
    for row in read(archive,"olist_orders_dataset"):
        purchased=time(row["order_purchase_timestamp"])
        purchases[row["order_id"]]=(purchased,row["order_status"],row["customer_id"])
        if purchased and co_start<=purchased.date()<co_end and row["order_status"]=="delivered":
            facts[row["order_id"]]=customers[row["customer_id"]]
    items={}
    seller_orders=defaultdict(dict)
    for row in read(archive,"olist_order_items_dataset"):
        oid,seller,ordinal=row["order_id"],row["seller_id"],int(row["order_item_id"])
        price,freight=cents(row["price"]),cents(row["freight_value"])
        if oid in facts:
            items[oid,ordinal]=(seller,price,freight)
        s=seller_orders[seller]
        n,amount=s.get(oid,(0,None))
        if price is not None and price>=0:
            amount=(amount or 0)+price
        s[oid]=(n+1,amount)
    activity={}
    for seller,by_order in seller_orders.items():
        source=sorted((purchases[k][0],k,purchases[k][1],n,gmv) for k,(n,gmv) in by_order.items() if purchases[k][0])
        activity[seller]=([v[0] for v in source],source)
    return customers,sellers,facts,items,purchases,activity


def territory(sellers,facts,items):
    records=defaultdict(lambda:dict(buyers=set(),sellers=set(),orders=set(),associated=set(),units=0,gmv=0,freight=0))
    for oid,customer in facts.items():
        for key in (("buyer",customer["customer_state"]),("global","global")):
            records[key]["orders"].add(oid)
            records[key]["buyers"].add(customer["customer_unique_id"])
    for (oid,_),(seller,price,freight) in items.items():
        for key in (("buyer",facts[oid]["customer_state"]),("seller",sellers[seller]["seller_state"]),("global","global")):
            scope=records[key]
            scope["associated"].add(oid)
            scope["sellers"].add(seller)
            scope["units"]+=1
            scope["gmv"]+=max(price or 0,0)
            scope["freight"]+=max(freight or 0,0)
    return records


def follow(lead,deal,sellers,activity,h,cutoff,start,any_state):
    won,state=timing(lead,deal)
    seller=deal["seller_id"] if deal["seller_id"] in sellers else None
    end=won+timedelta(days=h) if won is not None else None
    scope="invalid" if state!="valid" else "before_co01" if won<start else "censored" if end>cutoff else "mature"
    if scope!="mature" or seller is None:
        return seller,scope,None,None,None,None,()
    times,events=activity.get(seller,([],[]))
    in_window=[x for x in events[bisect_left(times,won):bisect_left(times,end)] if any_state or x[2]=="delivered"]
    amount=[v[4] for v in in_window if v[4] is not None]
    at=in_window[0][0] if in_window else None
    cents_observed=sum(amount) if amount or not in_window else None
    return (seller,scope,len(in_window),sum(x[3] for x in in_window),cents_observed,at,
            tuple(sorted(v[1] for v in in_window)))


def all_references(archive):
    buckets=defaultdict(set)
    prefixes=set()
    for row in read(archive,"olist_geolocation_dataset"):
        key=postcode(row["geolocation_zip_code_prefix"])
        if key is None:
            continue
        prefixes.add(key)
        try:
            lat,lon=float(row["geolocation_lat"]),float(row["geolocation_lng"])
        except ValueError:
            continue
        state=row["geolocation_state"].strip()
        if state in STATES and abs(lat)<=90 and abs(lon)<=180:
            buckets[key].add((state,city(row["geolocation_city"]),(lat,lon)))
    return {key:reference(buckets[key]) for key in sorted(prefixes)},buckets


def medoid_reference(tuples):
    state_counts=Counter(s for s,_,_ in tuples)
    state,max_n=state_counts.most_common(1)[0]
    if max_n*2<=len(tuples):
        return None,()
    selected=[(name,pt) for s,name,pt in tuples if s==state]
    names=Counter(c for c,_ in selected)
    major,num=names.most_common(1)[0]
    points=tuple(sorted({point for name,point in selected if not major or 2*num<=len(selected) or name==major}))
    scores=[(fsum(spherical(p,q) for q in points),p) for p in points]
    best=min(x[0] for x in scores)
    return min(pt for val,pt in scores if val<=best+1e-10),points


def coverage_by_side(customers,sellers,refs):
    result=defaultdict(Counter)
    for side,dct,field in (("customer_record",customers,"customer"),("seller",sellers,"seller")):
        for r in dct.values():
            state=r[field+"_state"] or "unknown"
            key=postcode(r[field+"_zip_code_prefix"])
            c=result[side,state]
            c["records"]+=1
            c["uf_unknown"]+=state=="unknown"
            value=refs.get(key)
            if value is None:
                c["unmatched"]+=1
            else:
                c["matched"]+=1
                if value[2]!="usable":
                    c["bad_reference"]+=1
                elif value[0]!=state and state!="unknown":
                    c["uf_discordant"]+=1
                else:
                    c["usable"]+=1
                    c["confirmed_uf"]+=value[0]==state
    return result
