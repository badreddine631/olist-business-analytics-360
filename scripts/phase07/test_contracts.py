"""Phase 07 fixtures, analytical contracts, role restrictions and historical semantics."""
import argparse
from collections import defaultdict
import csv
import json
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from PIL import Image

import numpy as np
from scripts.phase04.__main__ import EXPECTED, log_json
from src.analytics.contracts import Filters, configured_window
from src.analytics.finance import FinanceMetrics,payments,baskets,reconciliation,scenarios
from src.analytics.inference import _bootstrap, adjust_p, effect, fit_linear
from src.analytics.store import open_store


def fixture(**opts):
    return dict(dict(status="delivered",item_rows=1,payment_rows=1,reconciliation_state="one_cent",
                     item_price_brl=D("100"),freight_brl=D("0"),item_total_brl=D("100"),
                     payment_total_brl=D("100.01"),payment_delta_brl=D(".01"),is_u=True),**opts)


def run(store, evidence):
    window=configured_window()
    kpi=FinanceMetrics(store)
    results=[]
    def test(id_,ok):
        results.append({"id":id_,"status":"PASS" if ok else "FAIL"})
    pay=[dict(order_id="fixture",value=D("30.01"),installments=0),dict(order_id="fixture",value=D("69.99"),installments=2)]
    receipt=payments(pay)
    known=baskets([fixture(),fixture(is_u=False,item_total_brl=None,freight_brl=None)])
    test("TK-03",receipt["paid_brl"]==100 and receipt["orders"]==1 and payments(pay[:1])["paid_brl"]==D("30.01"))
    test("TK-13",known["basket_brl"]==100 and known["n"]==1)
    test("TK-33",receipt["lines"]==2 and receipt["positive_installments"]==receipt["zero_installments"]==1)
    plus=fixture()
    minus=fixture(payment_total_brl=D("99.99"),payment_delta_brl=D("-.01"))
    absent=fixture(item_rows=None,item_price_brl=None,freight_brl=None,item_total_brl=None,
                   is_u=False,reconciliation_state="only_payments",payment_delta_brl=None)
    r=reconciliation([plus,minus,absent])
    test("TK-34",r["one_cent"]==2 and r["outside_one_cent"]==0 and r["only_payments"]==1 and
         r["signed_delta_brl"]==0 and r["abs_delta_brl"]==D(".02"))
    for number in (39,41,42,45):
        row=kpi.result(f"KPI-{number}",window)[0]
        test(f"TK-{number}",row["value"] is None and row["state"]=="unavailable" and bool(row["reason_nd"]))
    unknown=payments([dict(order_id="fixture",value=None,installments=None)])
    zero=payments([dict(order_id="fixture",value=D("0"),installments=0)])
    test("P07-null-zero",unknown["paid_brl"] is None and zero["paid_brl"]==0 and unknown["unknown_installments"]==1)
    test("P07-filter",kpi.result("KPI-03",window,Filters(category="x"))[0]["state"]=="incompatible_filter" and
         kpi.result("KPI-34",window,Filters(payment_method="boleto"))[0]["state"]=="incompatible_filter")
    test("P07-no-fanout",r["comparable"]==2 and r["paid_brl"]==200 and receipt["lines"]==2 and receipt["orders"]==1)
    base=next(r for r in scenarios(dict(known,freight_brl=D("10.03"))) if r["scenario"]=="base")
    test("P07-scenario",base["change_brl"]==0)
    test("TK-36",effect([dict(buyer_id="fixture",late_by_day=True,order_review_score=1)])["estimate"] is None)
    a=np.array([[4,2,1,1],[1,1,4,1],[3,1,2,1]],dtype=float)
    b=_bootstrap(a,113,2200)
    test("P07-determinism",len(b)==2200 and np.array_equal(b,_bootstrap(a,113,2200)) and not np.array_equal(b,_bootstrap(a,114,2200)))
    planned=adjust_p([.01,.04,.03,.002],"holm")
    exploratory=adjust_p([.01,.04,.03,.002],"bh")
    test("P07-multiplicity",np.allclose(planned,[.03,.06,.06,.008]) and np.allclose(exploratory,[.02,.04,.04,.008]))
    example=[dict(buyer_id=str(i),late_by_day=bool(i%2),order_review_score=(1 if i%2 else 4)+(i%3==0)) for i in range(120)]
    gap=effect(example)
    test("P07-effect-interval",gap["estimate"]==-3 and gap["ci_low"]<=-3<=gap["ci_high"] and gap["replicates"]==2200)
    test("P07-empty-model",fit_linear([])[2]["state"]=="empty")
    test("P07-role-and-release",store.connection.execute("SHOW transaction_read_only").fetchone()[0]=="on" and
         store.connection.execute("SHOW transaction_isolation").fetchone()[0]=="repeatable read" and
         store.connection.execute("SELECT has_schema_privilege('stg','USAGE')").fetchone()[0] is False and
         store.release==EXPECTED)
    # Live database cross-grain conservation. Independent subqueries never join raw items to payments.
    own=store.connection.execute("""
         WITH p AS (SELECT order_id,sum(payment_value) AS paid FROM core.payment
                   GROUP BY order_id HAVING count(*)=count(payment_value)),
              i AS (SELECT order_id,sum(price+freight_value) AS basket FROM core.order_item
                   GROUP BY order_id HAVING count(*)=count(price+freight_value))
         SELECT count(*),sum(p.paid)-sum(i.basket) FROM core.orders o JOIN i USING(order_id) JOIN p USING(order_id)
         WHERE o.purchased_at >= %s AND o.purchased_at < %s
    """,(window.start,window.end)).fetchone()
    covered=kpi.result("KPI-34",window)[0]["coverage"]
    test("P07-live-reconciliation",own==(covered["comparable"],covered["signed_delta_brl"]))
    empty=kpi.result("KPI-03",type(window)(date(2019,1,1),date(2019,2,1)))[0]
    test("P07-live-empty",empty["value"] is None and empty["coverage"]["lines"]==0)
    if evidence is not None:
        def table(name):
            with (evidence / "tables" / f"{name}.csv").open(encoding="utf-8-sig", newline="") as stream:
                return list(csv.DictReader(stream))

        metrics = json.loads((evidence / "metrics.json").read_text(encoding="utf-8"))
        monthly = [r for r in table("reconciliation_month") if r["status"] == "all"]
        test("P07-evidence-reconciliation-chart", len(monthly) == 19 and
             all(D(r["merchandise_brl"]) + D(r["freight_brl"]) == D(r["basket_brl"]) for r in monthly) and
             sum(D(r["paid_brl"]) for r in monthly) == D(metrics["financial"]["order_reconciliation"]["paid_brl"]))
        installment_totals = defaultdict(D)
        for row in table("payment_installments"):
            installment_totals[row["scope"], row["method"]] += D(row["share"])
        test("P07-evidence-installments-chart", len(installment_totals) == 9 and all(
             abs(share - 1) <= D("1e-25") for share in installment_totals.values()))
        gap = table("stat_confirmatory")[0]
        record = metrics["inference"]["gap"]
        test("P07-evidence-interval-chart", gap["id"] == "C01" and all(
             float(gap[col]) == record[col] for col in ("estimate", "ci_low", "ci_high")))
        figures = sorted((evidence / "figures").glob("*.png"))
        usable = 0
        for path in figures:
            with Image.open(path) as figure:
                if figure.format == "PNG" and figure.width > 800 and figure.height > 400:
                    figure.load()
                    usable += 1
        test("P07-evidence-figure-files", usable == len(figures) == 6)
    return {"status":"PASS" if all(r["status"]=="PASS" for r in results) else "FAIL","tests":results}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--evidence",required=True,type=Path)
    a=p.parse_args()
    with open_store(expected_release=EXPECTED) as store:
        report=run(store,a.evidence)
    log_json(a.out,report)
    print(report["status"],len(report["tests"]))
    raise SystemExit(report["status"]!="PASS")
