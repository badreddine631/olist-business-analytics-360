"""Compare every relevant SQL partition against independently parsed original CSVs."""

import argparse
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
from time import perf_counter

from src.analytics.calculations import abc_products, rfm
from src.analytics.contracts import CONFIG, Window, configured_window
from src.analytics.service import cohort_rows
from src.analytics.store import open_store

from .csv_oracle import Oracle, quantile
from .__main__ import EXPECTED


def money(value):
    return value*100 if value is not None else None


def total(values):
    return sum(values) if values else None


def agree(left,right,label):
    if left!=right:
        raise AssertionError(f"Independent calculation differs: {label}")


def verify(store,oracle):
    main=configured_window()
    source_months=store.coverage()
    active=[m["month"] for m in source_months if m["records"]]
    from src.analytics.calculations import shift_month
    full=Window(min(active),shift_month(max(active),1))
    scopes={}
    checks={}
    for name,w in (("CO-01",main),("extracto",full),("RFM6",configured_window("rfm_6_start","rfm_reference")),
                   ("RFM3",configured_window("rfm_3_start","rfm_reference"))):
        scopes[name]=oracle.select(w.start,w.end)
        baseline=scopes[name]
        expected=baseline["monthly"]
        orders=store.query("order_series",w)
        items=store.query("item_series",w)
        agree({m["month"] for m in orders[:-1]},set(expected),"observed month inventory")
        for row in orders[:-1]:
            reference=expected[row["month"]]
            agree((row["orders"],row["delivered"],row["canceled"],row["complete_orders"],money(row["complete_amount"])),
                  (reference["orders"],reference["delivered"],reference["canceled"],reference["complete_orders"],
                   total(reference["amounts"])),"monthly orders/ticket")
        for row in items[:-1]:
            reference=expected[row["month"]]
            agree((row["units"],row["priced_units"],row["freight_units"],money(row["gmv"]),money(row["freight"])),
                  (reference["units"],len(reference["prices"]),len(reference["freights"]),
                   total(reference["prices"]),total(reference["freights"])),"monthly item quantities/amounts")
        agree({(r["month"],r["status"]):r["orders"] for r in store.query("order_states",w)},dict(baseline["states"]),
              "all status partitions")
        sql_b={r["buyer_id"]:(r["first_in_window"],r["last_in_window"],r["orders"],r["complete_orders"],
                              money(r["spend"]),r["has_prior"]) for r in store.query("buyers",w)}
        agree(sql_b,oracle.buyer_data(baseline,w.start),"buyer persistence, recurrence and complete-order spend")
        grand={"orders":sum(r["orders"] for r in expected.values()),"delivered":sum(r["delivered"] for r in expected.values()),
               "complete_orders":sum(r["complete_orders"] for r in expected.values()),
               "amount_cents":sum(sum(r["amounts"]) for r in expected.values())}
        agree((orders[-1]["orders"],orders[-1]["delivered"],orders[-1]["complete_orders"],money(orders[-1]["complete_amount"])),
              tuple(grand.values()),"grand order measures")
        checks[name]={"months":len(expected),"monthly_status_rows":len(baseline["states"]),
                      "validated_buyers":len(sql_b),"orders":grand["orders"],"complete_orders":grand["complete_orders"]}
        if name in {"RFM6","RFM3"}:
            for variant in (False,True):
                from_sql={r["buyer_id"]:(r["r"],r["f"],r["m"],r["segment"])
                          for r in rfm(store.query("buyers",w),w.end,variant)}
                agree(from_sql,oracle.rfm(baseline,w.end,variant),"RFM scores, ties and priority")

    baseline=scopes["CO-01"]
    tiers=cohort_rows(store,main)
    agree({(r["variant"],r["cohort"],r["month_age"]):(r["cohort_size"],r["eligible"],r["observed"]) for r in tiers},
          oracle.cohorts(baseline,main.start,main.end),"cohorts, fixed denominator and sensitivities")
    prices=store.query("category_month",main)
    agree({(r["month"],r["label"]) for r in prices},set(baseline["category_month"]),"category month inventory")
    for row in prices:
        expected=baseline["category_month"][row["month"],row["label"]]
        agree((row["units"],row["priced_units"],money(row["gmv"])),
              (expected["units"],len(expected["prices"]),total(expected["prices"])),"category month money")
        for column,q in (("p50",".5"),("p90",".9")):
            quant=quantile(expected["prices"],q)
            if quant is None:
                agree(row[column],None,"quantile empty")
            elif abs(Decimal(str(row[column]))-quant)>Decimal("0.00000001"):
                raise AssertionError("Price quantile differs beyond 1e-8 BRL")
    groups=store.query("concentration",main)
    agree({(r["dimension"],r["label"]):money(r["gmv"]) for r in groups if r["gmv"] is not None},
          {k:sum(v) for k,v in baseline["concentration"].items()},"concentration grouped sources")
    products=store.query("products",main)
    agree({r["product_id"]:(r["units"],r["priced_units"],money(r["gmv"])) for r in products},
          {p:(info["units"],len(info["prices"]),total(info["prices"])) for p,info in baseline["products"].items()},
          "all product amounts and quantities")
    for a,b in CONFIG["abc_cuts"]:
        a,b=Decimal(a),Decimal(b)
        classification={r["product_id"]:(money(r["gmv"]),r["abc"],money(r["prior_gmv"]))
                       for r in abc_products(products,a,b)}
        agree(classification,oracle.abc(baseline,a,b),"ABC classes and exact block accumulated GMV")
    pairsizes=store.query("basket_sizes",main)
    eligible=store.query("pairs",main)
    from_csv,counts=oracle.basket_counts(baseline)
    agree({(r["a"],r["b"]):(r["together"],r["n_a"],r["n_b"]) for r in eligible},from_csv,
          "all unordered pairs and marginals")
    agree({r["distinct_products"]:r["baskets"] for r in pairsizes},dict(counts),"all basket sizes")
    return {"status":"PASS","release_key":store.release,"source_sha256":oracle_digest(),
            "absolute_currency_tolerance_cent":0,"count_tolerance":0,"price_quantile_tolerance_brl":"0.00000001",
            "periods":checks,"cohort_cells":len(tiers),"category_month_cells":len(prices),
            "concentration_groups":len(groups),"abc_products":len(products),"abc_scenarios":len(CONFIG["abc_cuts"]),
            "unordered_pairs":len(eligible),"pair_baskets":sum(counts.values())}


def oracle_digest():
    from .csv_oracle import DIGEST
    return DIGEST


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    started=perf_counter()
    reference=Oracle(args.zip)
    with open_store(expected_release=EXPECTED) as capacity:
        report=verify(capacity,reference)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(f"Independent PostgreSQL/CSV comparison PASS in {perf_counter()-started:.3f}s")
