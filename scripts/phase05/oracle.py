"""Independent CSV calculations. Only presence flags are retained for comment fields."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from statistics import median
from zipfile import ZipFile
from io import TextIOWrapper
import csv
import math
import re
import unicodedata

ARCHIVE="3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057"
STATES=set("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split())
EVENTS=("order_purchase_timestamp","order_approved_at","order_delivered_carrier_date",
        "order_delivered_customer_date","order_estimated_delivery_date")


def archive_guard(path):
    if sha256(Path(path).read_bytes()).hexdigest()!=ARCHIVE:
        raise ValueError("Original archive hash differs")


def read(z,name):
    [member]=[p for p in z.namelist() if p.endswith("/"+name+".csv")]
    with z.open(member) as content:
        yield from csv.DictReader(TextIOWrapper(content,encoding="utf-8-sig",newline=""))


def time(raw):
    try:
        return datetime.fromisoformat(raw.strip())
    except ValueError:
        return None


def cents(raw):
    try:
        return int(Decimal(raw)*100)
    except (ValueError, ArithmeticError):
        return None


def postcode(raw):
    source=raw.strip()
    return source.zfill(5) if re.fullmatch(r"[0-9]{1,5}",source) else None


@lru_cache(maxsize=32768)
def city(raw):
    letters=unicodedata.normalize("NFKD",raw.casefold()).encode("ascii","ignore").decode()
    return " ".join(re.findall("[a-z0-9]+",letters)) or None


def spherical(a,b):
    # Independent formula: great-circle angular distance between unit vectors.
    lat,lon=map(math.radians,a)
    lat2,lon2=map(math.radians,b)
    delta=math.hypot(math.sin((lat-lat2)*.5),math.sqrt(max(0,math.cos(lat)*math.cos(lat2)))*
                     math.sin((lon-lon2)*.5))
    return 12742.0176*math.asin(min(delta,1))


def q90(series):
    seq=sorted(series)
    i=(len(seq)-1)*.9
    k=int(i)
    return seq[k]+(i-k)*(seq[min(k+1,len(seq)-1)]-seq[k])


def reference(tuples):
    if not tuples:
        return None,None,"no_valid_point"
    groups=Counter(t[0] for t in tuples)
    state,v=groups.most_common(1)[0]
    if 2*v<=len(tuples):
        return None,None,"no_majority_uf"
    active=[(label,point) for key,label,point in tuples if key==state]
    label,n=Counter(item[0] for item in active).most_common(1)[0]
    points={pt for c,pt in active if label is None or n*2<=len(active) or c==label}
    center=tuple(median(p[axis] for p in points) for axis in (0,1))
    point=min(points,key=lambda p:(spherical(p,center),p))
    p90=q90(spherical(p,point) for p in points)
    if p90>25:
        status="dispersed"
    elif not (-34<=point[0]<=6 and -74<=point[1]<=-25):
        status="heuristic_outside"
    else:
        status="usable"
    return state,point,status


def phase05(path,begin,end):
    archive_guard(path)
    with ZipFile(path) as z:
        orders={}
        customers={x["customer_id"]:(x["customer_unique_id"],x["customer_state"],postcode(x["customer_zip_code_prefix"]))
                   for x in read(z,"olist_customers_dataset")}
        sellers={x["seller_id"]:(x["seller_state"],postcode(x["seller_zip_code_prefix"]))
                 for x in read(z,"olist_sellers_dataset")}
        products={x["product_id"]:x["product_category_name"].strip() or None for x in read(z,"olist_products_dataset")}
        for x in read(z,"olist_orders_dataset"):
            times=tuple(time(x[k]) for k in EVENTS)
            if times[0] and begin<=times[0].date()<end:
                orders[x["order_id"]]=(x["order_status"],customers[x["customer_id"]],times)
        items={}
        associations=defaultdict(set)
        for x in read(z,"olist_order_items_dataset"):
            order=x["order_id"]
            if order not in orders:
                continue
            seller=x["seller_id"]
            associations[order].add(seller)
            if orders[order][0]=="delivered":
                items[order,int(x["order_item_id"])]=(seller,products[x["product_id"]],cents(x["price"]),cents(x["freight_value"]))
        reviews=defaultdict(list)
        for x in read(z,"olist_order_reviews_dataset"):
            if x["order_id"] in orders:
                reviews[x["order_id"]].append((x["review_id"],int(x["review_score"]) if x["review_score"] else None,
                            time(x["review_creation_date"]),time(x["review_answer_timestamp"]),
                            bool(x["review_comment_title"].strip()),bool(x["review_comment_message"].strip())))
        target=sorted(items,key=lambda k:sha256(f"phase05:{k[0]}:{k[1]}".encode()).digest())[:256]
        prefixes={orders[k[0]][1][2] for k in target}|{sellers[items[k][0]][1] for k in target}
        tuples=defaultdict(set)
        seen=set()
        for x in read(z,"olist_geolocation_dataset"):
            prefix=postcode(x["geolocation_zip_code_prefix"])
            if prefix not in prefixes:
                continue
            seen.add(prefix)
            pt=float(x["geolocation_lat"]),float(x["geolocation_lng"])
            st=x["geolocation_state"].strip()
            if st in STATES and -90<=pt[0]<=90 and -180<=pt[1]<=180:
                tuples[prefix].add((st,city(x["geolocation_city"]),pt))
    geo={k:reference(tuples[k]) for k in seen}
    return orders,items,associations,reviews,target,geo,sellers


def distance_pair(customer,seller,geo):
    st1,p1=customer
    st2,p2=seller
    g1,g2=geo.get(p1),geo.get(p2)
    if not g1 or not g2:
        return "prefix_unmatched",None
    if g1[2]!="usable" or g2[2]!="usable":
        return "reference_unusable",None
    if (st1 and st1!=g1[0]) or (st2 and st2!=g2[0]):
        return "uf_discordant",None
    return ("usable" if st1 and st2 else "uf_unchecked"),spherical(g1[1],g2[1])


def order_measures(data,reviews):
    status,customer,t=data
    p,a,c,d,e=t
    def elapsed(x,y,valid):
        return int((y-x).total_seconds()) if valid and x and y and y>=x else None
    periods=(elapsed(p,a,status in {"approved","invoiced","processing","shipped","delivered"}),
             elapsed(a,c,status in {"shipped","delivered"}),elapsed(c,d,status=="delivered"),
             elapsed(p,d,status=="delivered"))
    eligible=status=="delivered" and d is not None and d>=p and e is not None and e.date()>=p.date()
    day=(d.date()>e.date()) if eligible else None
    hour=(d>e) if eligible else None
    eligible_reviews=[(key,score,created,answer) for key,score,created,answer,*_ in reviews
                       if score in range(1,6) and created and answer and answer>=created]
    if eligible_reviews:
        dates_hi=max((v[3],v[2]) for v in eligible_reviews)
        dates_lo=min((v[3],v[2]) for v in eligible_reviews)
        scores=[min(v for v in eligible_reviews if (v[3],v[2])==dates)[1] for dates in (dates_hi,dates_lo)]
        total=sum(v[1] for v in eligible_reviews)
        alternate=Decimal(total)/len(eligible_reviews)
    else:
        scores=[None,None]
        alternate=None
    return customer[0],customer[1],status,t[0].date(),periods,day,hour,len(reviews),*scores,alternate


def profiles_from_csv(orders,items,associations,measures):
    profiles=defaultdict(lambda:dict(lines=0,orders=set(),months=set(),gmv=0,reviews=[],delays=[]))
    for (oid,_),(seller,_,amount,_) in items.items():
        row=profiles[seller]
        row["lines"]+=1
        row["orders"].add(oid)
        row["months"].add(orders[oid][2][0].strftime("%Y-%m"))
        if amount is not None and amount>=0:
            row["gmv"]+=amount
    for oid,sellers in associations.items():
        if len(sellers)==1 and orders[oid][0]=="delivered":
            seller,=sellers
            measure=measures[oid]
            if measure[8] is not None:
                profiles[seller]["reviews"].append(measure[8])
            if measure[5] is not None:
                profiles[seller]["delays"].append(measure[5])
    return profiles
