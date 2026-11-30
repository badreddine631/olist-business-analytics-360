"""Exercise approved contracts against isolated SQL fixtures and the real read-only release."""
import argparse
import csv
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import re

from scripts.phase03.db import query_rows
from src.analytics.calculations import (
    abc_products, association, decompose, ranked_groups, relative_change, rfm, score_values,
    suppress_partition,
)
from src.analytics.contracts import CONFIG, Filters, ROOT, Window, configured_window
from src.analytics.service import Metrics
from src.analytics.store import SQL_DIR, Store, open_store
from .__main__ import EXPECTED

SELLER_A, SELLER_B, PRODUCT_A, PRODUCT_B = ("a"*32, "b"*32, "c"*32, "d"*32)
FIXTURE = """
WITH fx_orders(order_id,customer_id,status,purchased_at,delivered_at) AS (
 VALUES ('o1','c1','delivered',timestamp '2018-06-02',NULL::timestamp),
 ('o2','c2','delivered',timestamp '2018-06-25',NULL),
 ('o3','c3','delivered',timestamp '2018-08-01',NULL),
 ('o4','c1','delivered',timestamp '2018-07-01',NULL),
 ('o5','c3','delivered',timestamp '2018-06-10',NULL),
 ('o6','c4','delivered',timestamp '2018-05-31 23:59:59',NULL),
 ('o7','c1','canceled',timestamp '2018-06-12',NULL)
), fx_customer(customer_id,customer_unique_id,state) AS (
 VALUES ('c1','persistentA','SP'),('c2','persistentA','SP'),
 ('c3','persistentB','RJ'),('c4','persistentC','SP')
), fx_product(product_id,category_code,product_weight_g,product_length_cm,product_height_cm,product_width_cm) AS (
 VALUES (%(pa)s::text,'cat',1,1,1,1),(%(pb)s::text,'cat',1,1,1,1)
), fx_items(order_id,order_item_id,product_id,seller_id,price,freight_value) AS (
 VALUES ('o1',1,%(pa)s::text,%(sa)s::text,0::numeric,0::numeric),
 ('o1',2,%(pa)s,%(sb)s,10,0),('o1',3,%(pb)s,%(sa)s,20,2),
 ('o4',1,%(pa)s,%(sa)s,8,1),('o5',1,%(pb)s,%(sa)s,NULL,0)
), fx_coverage(series,month_start,records,observed_days,calendar_days,coverage_status,comparison_ready) AS (
 VALUES ('purchase',date '2018-05-01',1,1,31,'partial',false),
 ('purchase',date '2018-06-01',4,30,30,'complete',true),
 ('purchase',date '2018-07-01',1,31,31,'complete',true),
 ('purchase',date '2018-08-01',1,1,31,'partial',false)
), fx_payment(order_id,ord,amount) AS (
 VALUES ('o1',1,10),('o1',2,22)
)
"""
MAPPING = {
    "core.orders":"fx_orders", "core.customer":"fx_customer", "core.order_item":"fx_items",
    "core.product":"fx_product", "mart.coverage_month":"fx_coverage",
}


class FixtureStore(Store):
    def run_fixture(self, statement, params):
        for name, alias in MAPPING.items():
            statement = statement.replace(name, alias)
        keys = {"pa":PRODUCT_A,"pb":PRODUCT_B,"sa":SELLER_A,"sb":SELLER_B}
        return query_rows(self.connection,FIXTURE+statement,{**params,**keys})

    def query(self,name,window,filters=Filters(),**extra):
        shared = (SQL_DIR/"grains.sql").read_text().split("WITH selected_orders",1)[1]
        query = (SQL_DIR/f"{name}.sql").read_text()
        return self.run_fixture(", selected_orders"+shared+"\n"+query,self.params(window,filters,**extra))

    def coverage(self):
        return self.run_fixture("SELECT month_start AS month,records,observed_days,calendar_days,comparison_ready FROM fx_coverage",{})


def run(store,out):
    fixture=FixtureStore(store.connection,store.release,store.server)
    choose=Metrics(fixture)
    june=Window(date(2018,6,1),date(2018,7,1))
    june_july=Window(june.start,date(2018,8,1))
    through_august=Window(june.start,date(2018,9,1))
    only_sp=Filters(uf="SP")
    only_rj=Filters(uf="RJ")
    def metric(code,period=june,filters=Filters()):
        return choose.result(code,period,filters)[0]

    fixture_items=fixture.query("item_series",june)[-1]
    duplicate=store.connection.execute("""
       SELECT pg_get_constraintdef(oid) FROM pg_constraint
       WHERE conrelid='core.order_item'::regclass AND contype='p'
    """).fetchone()[0]
    pair,=fixture.query("pairs",june_july)
    a=association(pair,3)
    cohort=choose.result("KPI-18",through_august)
    naive=fixture.run_fixture("SELECT count(*) AS lines,sum(amount) AS naive "
            "FROM fx_items JOIN fx_payment USING(order_id)",{})[0]
    abcs=abc_products([{"product_id":str(i),"gmv":Decimal(v)} for i,v in enumerate((76,9,9,6))],
                      Decimal(".8"),Decimal(".95"))
    metadata=metric("KPI-01")
    window_grains=fixture.query("order_series",june)[-1]
    shared=fixture.query("buyers",june_july)
    rfm_ties=rfm(shared,date(2018,9,1))
    matches={
        "T04-01": (all(metric(code,filters=filters)["state"]=="incompatible_filter"
                        for code in ("KPI-03","KPI-04") for filters in
                        (Filters(seller=SELLER_A),Filters(category="cat"),Filters(product=PRODUCT_A)))
                    and metric("KPI-10",filters=Filters(status="delivered",seller=SELLER_A))["value"]==2
                    and all(r["value"] is None for r in choose.result("KPI-14",through_august)
                            if r["period"]["start"]=="2018-08-01")
                    and naive=={"lines":6,"naive":96},
                    "Filtro por ítem bloquea pagos/ticket; asociados=2; agosto N/D; unión ingenua 6 filas/96 BRL"),
        "TK-01": (metric("KPI-01",filters=Filters(seller=SELLER_A,product=PRODUCT_A))["value"]==0
                  and metric("KPI-01",filters=only_rj)["value"] is None,"Cero válido separado de precio no observado"),
        "TK-02": (metric("KPI-02",filters=Filters(product=PRODUCT_A))["value"]==0
                  and metric("KPI-02",filters=Filters(product=PRODUCT_A))["n"]==2,"2 líneas de flete cero cubiertas"),
        "TK-04": (metric("KPI-04",filters=only_sp)["denominator"]==1 and
                  metric("KPI-04",filters=only_sp)["value"]==32,"Dos D en SP, una U de 32 BRL"),
        "TK-06": (metric("KPI-06",filters=only_sp)["numerator"]==1 and
                  metric("KPI-06",filters=only_sp)["denominator"]==1,"Dos customer_id, un comprador, dos pedidos D"),
        "TK-10": (metric("KPI-10",filters=Filters(product=PRODUCT_A,status="delivered"))["value"]==1,
                  "Dos ordinales del mismo producto; un pedido asociado"),
        "TK-11": (metric("KPI-11")["value"]==3,"3 estados delivered con fecha real nula"),
        "TK-12": (metric("KPI-12",filters=Filters(product=PRODUCT_A))["value"]==2 and
                  duplicate=="PRIMARY KEY (order_id, order_item_id)","Dos ordinales válidos, PK compuesta real"),
        "TK-14": (all(r["value"] is None for r in choose.result("KPI-14",through_august)
                      if r["period"]["start"]=="2018-08-01") and relative_change(8,0,True) is None and
                  relative_change(8,-1,True) is None and window_grains["orders"]==4,
                  "Agosto parcial y base no positiva N/D; extremos de junio excluidos"),
        "TK-15": ([x["label"] for x in ranked_groups([{"label":k,"gmv":Decimal(2)} for k in "BA"])]==["A","B"],
                  "Empate 2,00 BRL resuelto por clave ascendente"),
        "TK-16": (metric("KPI-16",june_july,only_sp)["value"]==1,"Un comprador persistente en junio y julio"),
        "TK-17": (score_values([1,1,2])[1]==3 and score_values([1,1])=={1:3}
                  and {p["orders"] for p in rfm_ties}=={1,3},"Empate de frecuencia comparte score; distribución constante=3"),
        "TK-18": (any(r["state"]=="censored" and r["value"] is None for r in cohort)
                  and any(r["detail"]["variant"]=="baseline" and r["detail"]["month_age"]==1
                          and r["value"]==Decimal(".5") and r["denominator"]==2 for r in cohort),
                  "Julio 1/2, agosto no comparable censurado, sin imputación de cero"),
        "TK-19": (metric("KPI-19",june_july,only_sp)["value"]==41,"32+9 BRL; se excluye pedido sin ítems"),
        "TK-20": ([r["abc"] for r in abcs]==["A","A","A","B"],"76, 9 y 9 quedan en A; bloque no dividido"),
        "TK-21": (pair["together"]==1 and a["support"]==Decimal(1)/3,"A,A,B genera una coocurrencia; soporte 1/3"),
        "TK-22": (a["confidence_ab"]==a["confidence_ba"]==Decimal(".5") and
                  association(dict(together=1,n_a=2,n_b=3),4)["confidence_ba"]==Decimal(1)/3,
                  "Fixture real 1/2 en ambos sentidos; fixture asimétrico 1/2 frente a 1/3"),
        "TK-23": (association(dict(together=1,n_a=2,n_b=2),4)["lift"]==1,"1×4/(2×2)=1"),
        "TK-44": (metric("KPI-44")["value"] is None and "definitivo" in metric("KPI-44")["reason_nd"],
                  "N/D motivado aunque haya clientes sin recompra al corte"),
        "TK-48": (metric("KPI-48")["denominator"]==3 and metric("KPI-48")["value"]==10
                  and fixture_items["units"]==4,"4 líneas, 3 precios válidos, 30/3 BRL"),
    }
    connection=store.connection
    permissions=connection.execute("""
       SELECT current_setting('transaction_isolation'),current_setting('transaction_read_only'),
       has_schema_privilege('stg','USAGE'),has_schema_privilege('ops','USAGE'),
       has_table_privilege('consume.release_status','SELECT'),
       has_table_privilege('core.orders','INSERT')
    """).fetchone()
    cells=suppress_partition([{"n":4},{"n":22},{"n":80}],"n",["n"])
    exact,_=decompose({"x":{"priced_units":3,"gmv":Decimal("1.01")}},
                    {"x":{"priced_units":4,"gmv":Decimal("2.11")},"y":{"priced_units":1,"gmv":Decimal("3.60")}})
    def subtotal_guard():
        table=out.parent/"tables"/"sales_month.csv"
        if not table.is_file():
            return False
        with table.open(encoding="utf-8",newline="") as handle:
            rows=list(csv.DictReader(handle))
        pre=[r for r in rows if r["month"]<CONFIG["principal_start"] and r["privacy_state"]=="suppressed"]
        post=[r for r in rows if r["month"]>=CONFIG["principal_end"] and r["privacy_state"]=="suppressed"]
        with (table.parent/"sales_status.csv").open(encoding="utf-8",newline="") as handle:
            months_in_status={r["month"] for r in csv.DictReader(handle)}
        return len(pre)>=3 and len(post)>=2 and all(
            r["month"] not in months_in_status and not r["orders"] and not r["source_records"] for r in pre+post)
    checks={
        "A04-METADATA":metadata["release_key"]==store.release and metadata["period"]==june.record()
             and metadata["metric_version"]==CONFIG["metric_version"] and len(metadata)>=18,
        "A04-PERMISSIONS":permissions==("repeatable read","on",False,False,True,False),
        "A04-SUPPRESSION": [x["n"] for x in cells]==[None,None,80],
        "A04-PRIVACY-TOTALS": subtotal_guard(),
        "A04-EXACT":exact["residual"]==0 and exact["delta"]==Decimal("4.70"),
        "A04-PRIVATE-KEYS":all(not re.search(r'(?<![a-f0-9])[a-f0-9]{32}(?![a-f0-9])',p.read_text())
            for p in [out.parent/"metrics.json", *out.parent.glob("tables/*.csv")] if p.exists()),
    }
    with (ROOT/"docs/phase02/contracts/tests.csv").open(encoding="utf-8-sig",newline="") as f:
        approved=[row for row in csv.DictReader(f) if row["phase"]=="04"]
    reference={row["id"]:row for row in approved}
    assert set(reference)==set(matches)
    results=[dict(id=k,approved_expected=reference[k]["expected"],actual=actual,result="PASS" if ok else "FAIL",
                  tolerance=reference[k]["tolerance"],return_code=int(not ok),
                  runner="scripts/phase04/test_contracts.py",environment=f"PostgreSQL {store.server}; read-only VALUES and real catalog")
             for k,(ok,actual) in matches.items()]
    results.extend(dict(id=k,result="PASS" if ok else "FAIL",return_code=int(not ok)) for k,ok in checks.items())
    out.write_text(json.dumps(dict(release_key=store.release,checks=results),ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    failures=[r["id"] for r in results if r["result"]=="FAIL"]
    if failures:
        raise SystemExit("FAIL "+", ".join(failures))
    print(f"PASS {len(matches)} contractual + {len(checks)} additional assertions")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    flags=parser.parse_args()
    with open_store(expected_release=EXPECTED) as active:
        run(active,flags.out)
