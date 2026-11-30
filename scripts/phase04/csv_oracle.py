"""Independent standard-library baseline. No imports from the analytic SQL or service."""

from bisect import bisect_left, bisect_right
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from hashlib import file_digest
from io import TextIOWrapper
from itertools import combinations
import json
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
DIGEST="3d87919847dcd7f454f53d86fc243598fdc42a8d814bd5c9afd9434b7bd52057"
SOURCE="Proyecto1/datasets/brazilian_ecommerce/olist_"


def parse_money(value):
    return int(Decimal(value)*100) if value.strip() else None


def read(archive,table):
    path=f"{SOURCE}{table}_dataset.csv"
    with archive.open(path) as raw,TextIOWrapper(raw,encoding="utf-8-sig",newline="") as text:
        yield from csv.DictReader(text, strict=True)


def month_date(day):
    return date(day.year,day.month,1)


def offset(month,steps):
    index=month.month-1+steps
    return date(month.year+index//12,index%12+1,1)


def quantile(values,percent):
    if not values:
        return None
    sorted_values=sorted(values)
    i=(len(values)-1)*Decimal(percent)
    whole=int(i)
    amount=Decimal(sorted_values[whole])
    if whole+1<len(values):
        amount+=(i-whole)*(sorted_values[whole+1]-sorted_values[whole])
    return amount/100


class Oracle:
    def __init__(self,source):
        with source.open("rb") as stream:
            if file_digest(stream,"sha256").hexdigest()!=DIGEST:
                raise ValueError("Oracle requires the exact original ZIP")
        self.config=json.loads((ROOT/"config/phase04.json").read_text(encoding="utf-8"))
        with ZipFile(source) as archive:
            customers={r["customer_id"]:(r["customer_unique_id"],r["customer_state"]) for r in read(archive,"customers")}
            self.orders={}
            self.history=defaultdict(set)
            for r in read(archive,"orders"):
                buyer,uf=customers[r["customer_id"]]
                day=date.fromisoformat(r["order_purchase_timestamp"][:10])
                status=r["order_status"]
                self.orders[r["order_id"]]=(day,status,buyer,uf)
                if status=="delivered" and buyer:
                    self.history[buyer].add(day)
            self.products={r["product_id"]:r["product_category_name"].strip() or None for r in read(archive,"products")}
            self.items=defaultdict(list)
            for r in read(archive,"order_items"):
                self.items[r["order_id"]].append((r["product_id"],r["seller_id"],parse_money(r["price"]),
                                                  parse_money(r["freight_value"])))

    def select(self,start,end):
        months=defaultdict(lambda:{"orders":0,"delivered":0,"canceled":0,"units":0,"prices":[],"freights":[],
                                   "complete_orders":0,"amounts":[]})
        states=Counter()
        categories=defaultdict(lambda:{"units":0,"prices":[]})
        values=defaultdict(list)
        buyers=defaultdict(list)
        products=defaultdict(lambda:{"units":0,"prices":[]})
        baskets={}
        for order,(day,state,buyer,uf) in self.orders.items():
            if not (start<=day<end):
                continue
            month=month_date(day)
            bucket=months[month]
            bucket["orders"]+=1
            states[(month,state)]+=1
            bucket["canceled"]+=state=="canceled"
            if state!="delivered":
                continue
            bucket["delivered"]+=1
            selected=self.items.get(order,[])
            price_total=None
            if selected and all(p is not None and p>=0 and freight is not None and freight>=0
                                for _,_,p,freight in selected):
                price_total=sum(p+freight for _,_,p,freight in selected)
                bucket["complete_orders"]+=1
                bucket["amounts"].append(price_total)
            if buyer:
                buyers[buyer].append((day,price_total))
            basket=set()
            for product,seller,price,freight in selected:
                category=self.products[product]
                basket.add(product)
                products[product]["units"]+=1
                categories[month,category]["units"]+=1
                bucket["units"]+=1
                if price is not None and price>=0:
                    bucket["prices"].append(price)
                    categories[month,category]["prices"].append(price)
                    products[product]["prices"].append(price)
                    for dimension,category_key in (("category",category),("uf",uf),("seller",seller)):
                        values[dimension,category_key].append(price)
                if freight is not None and freight>=0:
                    bucket["freights"].append(freight)
            if basket:
                baskets[order]=basket
        return {"monthly":months,"states":states,"category_month":categories,"concentration":values,
                "buyers":buyers,"products":products,"baskets":baskets}

    def buyer_data(self,scope,start):
        output={}
        for buyer,triples in scope["buyers"].items():
            spends=[p for day,p in triples if p is not None]
            output[buyer]=(min(d for d,p in triples),max(d for d,p in triples),len(triples),len(spends),
                           sum(spends) if spends else None,min(self.history[buyer])<start)
        return output

    def rfm(self,scope,end,complete_only=False):
        values={buyer:((end-max(d for d,p in rows)).days,len(rows),sum(p for d,p in rows if p is not None),
                       sum(p is not None for d,p in rows)) for buyer,rows in scope["buyers"].items()}
        if complete_only:
            values={b:t for b,t in values.items() if t[1]==t[3]}
        axes=[sorted([-q[0] for q in values.values()]),sorted(q[1] for q in values.values()),
              sorted(q[2] for q in values.values() if q[3])]
        def points(array,value):
            if array[0]==array[-1]:
                return 3
            first=bisect_left(array,value)+1
            last=bisect_right(array,value)
            return -(-5*(first+last)//(2*len(array)))
        results={}
        for buyer,(r,f,m,valid) in values.items():
            rs,fs=points(axes[0],-r),points(axes[1],f)
            ms=points(axes[2],m) if valid else None
            if valid<f:
                segment="incomplete"
            else:
                rule=((rs>=4 and fs>=4,"recent_frequent"),(rs>=4 and f==1,"recent_one"),
                      (rs<=2,"more_distant"),(ms>=4,"higher_observed_spend"),(True,"intermediate"))
                segment=next(label for yes,label in rule if yes)
            results[buyer]=(rs,fs,ms,segment)
        return results

    def cohorts(self,scope,start,end):
        group_sizes=Counter()
        activity=Counter()
        ready=defaultdict(set)
        for day,_,_,_ in self.orders.values():
            ready[month_date(day)].add(day)
        for rows in scope["buyers"].values():
            dates=sorted({r[0] for r in rows})
            options=[("baseline",dates[0])]
            if dates[0]>=offset(start,self.config["early_cohort_months"]):
                options.append(("exclude_first_quarter",dates[0]))
            for i,day in enumerate(dates):
                boundary=day-timedelta(days=self.config["washout_days"])
                if boundary>=start and (i==0 or dates[i-1]<boundary):
                    options.append(("washout_60d",day))
                    break
            for variant,first in options:
                group=month_date(first)
                group_sizes[variant,group]+=1
                for month in {month_date(day) for day in dates if day>=first}:
                    activity[variant,group,month]+=1
        horizon=(end.year-start.year)*12+end.month-start.month
        records={}
        for (variant,cohort),n in group_sizes.items():
            for age in range(horizon):
                observed_month=offset(cohort,age)
                eligible=(offset(observed_month,1)<=end
                          and len(ready[observed_month])==(offset(observed_month,1)-observed_month).days)
                records[variant,cohort,age]=(n,eligible,activity[variant,cohort,observed_month])
        return records

    @staticmethod
    def abc(scope,a,b):
        scores={p:sum(info["prices"]) if info["prices"] else None for p,info in scope["products"].items()}
        groups=Counter(v for v in scores.values() if v is not None and v>0)
        total=sum(v*n for v,n in groups.items())
        class_by_value={}
        descending=sorted(groups,reverse=True)
        cumulative_after=[]
        cumulative=0
        for score in descending:
            cumulative+=score*groups[score]
            cumulative_after.append(cumulative)
        for score,cum in zip(descending,cumulative_after):
            before=cum-score*groups[score]
            portion=Decimal(before)/total
            class_by_value[score]=("A" if portion<=a else "B" if portion<=b else "C",before)
        return {p:(v,*class_by_value.get(v,("N/D" if v is None else "zero",None)))
                for p,v in scores.items()}

    @staticmethod
    def basket_counts(scope):
        product_freq=Counter()
        co_seen=Counter()
        sizes=Counter()
        for basket in scope["baskets"].values():
            product_freq.update(basket)
            co_seen.update(combinations(sorted(basket),2))
            sizes[len(basket)]+=1
        return ({p:(freq,product_freq[p[0]],product_freq[p[1]]) for p,freq in co_seen.items()},sizes)
