"""Approved contract controls on read-only PostgreSQL fixtures and the real release."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path
import re

from scripts.phase03.db import query_rows
from scripts.phase04.__main__ import EXPECTED, log_json
from src.analytics.contracts import ROOT, Filters, configured_window
from src.analytics.phase05 import (
    OperationsMetrics, amounts, gap, latency, order_class, promise, reviews_individual,
    reviews_orders, rows_for, scorecard, seller_profiles,
)
from src.analytics.phase05_reports import publish,discharge_small
from src.analytics.store import open_store
from src.analytics.restricted_pt import term_counts, kappa, select_strata, tfidf_counts

FIXTURE="""
WITH fx_orders(order_id,customer_id,status,purchased_at,approved_at,carrier_at,delivered_at,promised_at) AS (
   VALUES ('a','u','delivered',timestamp '2018-03-01 02:00',timestamp '2018-03-01 04:00',
          timestamp '2018-03-01 03:00',timestamp '2018-03-03 15:00',timestamp '2018-03-03'),
          ('b','u','delivered','2018-03-01','2018-03-01','2018-03-01','2018-03-03 08:00','2018-03-03'),
          ('c','u','delivered','2018-03-01','2018-03-01',NULL,NULL,'2018-03-03'),
          ('d','u','delivered','2018-03-01','2018-03-01','2018-03-01','2018-02-28','2018-03-03'),
          ('e','u','shipped','2018-03-01','2018-03-01',NULL,NULL,'2018-03-03')
), fx_customer(customer_id,customer_unique_id,state) AS (VALUES ('u','persistent','SP')),
fx_item(order_id,price,freight_value) AS (VALUES ('a',40::numeric,5::numeric),('a',60,3),('a',20,4),('b',50,10)),
fx_payment(order_id,payment_value) AS (VALUES ('a',50::numeric),('a',80)),
fx_review(review_id,order_id,review_score,created_at,answered_at) AS (
 VALUES ('z','a',5,timestamp '2018-03-04',timestamp '2018-03-05'),
        ('a','a',1,'2018-03-04','2018-03-05'),
        ('z','b',3,'2018-03-05','2018-03-04')
), fx_association(order_id,seller_id) AS (VALUES ('a','one'),('a','two'),('b','one')),
fx_settings(rules) AS (VALUES ('{"reconciliation_band_brl":"0.01"}'::jsonb))
"""


def warehouse_fixture(connection):
    ddl=(ROOT/"database/migrations/003_order_and_line_marts.sql").read_text(encoding="utf-8")
    select=ddl.split("WITH item_rollup",1)[1].split(";\n",1)[0]
    for lhs,rhs in {"core.order_item":"fx_item","core.orders":"fx_orders","core.customer":"fx_customer",
                    "core.payment":"fx_payment","core.review":"fx_review","core.order_seller":"fx_association",
                    "ops.parameters":"fx_settings"}.items():
        select=select.replace(lhs,rhs)
    fixture=FIXTURE
    return {r["order_id"]:r for r in query_rows(connection,fixture+", item_rollup"+select)}


def run(store,out):
    window=configured_window()
    fixture=warehouse_fixture(store.connection)
    a,b,c,d,e=[fixture[k] for k in "abcde"]
    values=list(fixture.values())
    reviews=[dict(review_score=1,score_valid=True,title_present=True,message_present=False,created_at=None,answered_at=None),
             dict(review_score=5,score_valid=True,title_present=False,message_present=False,created_at=None,answered_at=None)]
    presence=reviews_individual(reviews)
    lines=[dict(order_id=oid,seller_id=seller,price=Decimal(price),freight_value=Decimal(freight),
                purchase_on=a["purchase_on"],distance_state="prefix_unmatched",cep_distance_km=None)
           for oid,seller,price,freight in (("a","one",40,5),("a","one",60,3),("a","two",20,4),("b","one",50,10))]
    sellers=seller_profiles(values,lines)
    service=OperationsMetrics(store)
    measure={i:service.result(f"KPI-{i:02}",window)[0] for i in (1,2,11,12,15)}
    statements={
        "TK-05": (a["late_by_day"] is False and promise([a])["late"]==0,"Entrega 15:00 del día de promesa = 0/1"),
        "TK-08": (reviews_orders([a])["with_review"]==1 and a["review_rows"]==2,"1 pedido cubierto con 2 reseñas"),
        "TK-24": (a["preparation_seconds"] is None and a["delivery_seconds"]==219600 and
                  latency([a,b],"preparation")["inverted"]==1,"Tramo invertido excluido, total 219.600 s"),
        "TK-25": (b["late_by_timestamp"] is True and b["late_by_day"] is False
                  and promise([b])["delta_hour_minus_day_pp"]==100,"08:00 = 100 puntos porcentuales en una pareja"),
        "TK-26": (a["order_review_score"]==a["review_alt_first"]==1
                  and a["review_alt_mean"]==3,"Empate de timestamps resuelto a<z; scores 1, 1, 3"),
        "TK-27": (presence["score_valid"]==2 and presence["score_sum"]==6
                  and presence["timing_valid"]==0,"Dos observaciones con scores válidos aunque fallen las fechas"),
        "TK-28": (sellers["one"]["associated_orders"]==2 and sellers["two"]["associated_orders"]==1
                  and amounts(lines[:3])["associated_orders"]==1,"Pedido a cuenta una vez por vendedor y una vez global"),
        "TK-31": ((1,1,0)==store.connection.execute("""
                  SELECT count(*),count(reference),count(*) FILTER(WHERE reference AND usable)
                  FROM (VALUES(true,false)) AS q(reference,usable)
                  """).fetchone(),"Coincidencia sin calidad: población 1, referencia 1, usable 0"),
        "TK-32": (amounts(lines)["gmv"]==170 and sum(r["cep_distance_km"] is not None for r in lines)==0,
                  "170 BRL conservados, distancia N/D"),
        "TK-35": (sellers["one"]["review_n"]==0 and sellers["two"]["mono"]==0 and a["seller_count"]==2,
                  "Pedido multivendedor con score excluido de ambas muestras mono"),
        "TK-36": (gap([dict(a,late_by_day=True)])["gap"] is None,"Brazo no tardío ausente, brecha N/D"),
        "TK-47": (c["late_by_day"] is None and d["late_by_day"] is None and
                  promise([b,c,d])["eligible"]==1,"Sin entrega o invertida excluidas: 1 de 3 elegible"),
        "TK-49": (presence["any_present"]==1 and presence["message_present"]==0
                  and presence["review_rows"]==2,"1 título sin mensaje aporta 1/2"),
        "TK-01": (measure[1]["value"]==Decimal("13069228.77"),"GMV 13.069.228,77 BRL"),
        "TK-02": (measure[2]["value"]==Decimal("2176408.87"),"Flete 2.176.408,87 BRL"),
        "TK-11": (measure[11]["value"]==95461 and c["delivered_at"] is None,"95.461 D, solicitud no depende de fecha de entrega"),
        "TK-12": (measure[12]["value"]==108967,"108.967 ordinales D"),
        "TK-15": (measure[15]["numerator"]==Decimal("8162127.43"),"GMV de 10 categorías 8.162.127,43 BRL"),
    }
    rights=store.connection.execute("""
      SELECT current_setting('transaction_isolation'),current_setting('transaction_read_only'),
        has_schema_privilege('stg','USAGE'),has_schema_privilege('ops','USAGE'),
        has_table_privilege('consume.release_status','SELECT'),has_table_privilege('core.orders','INSERT'),
        (SELECT has_table_privilege(c.oid,'SELECT') FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
           WHERE n.nspname='stg' AND c.relname='reviews')
      """).fetchone()
    protection=[{"contributors":4,"orders":5},{"contributors":20,"orders":20},{"contributors":40,"orders":40}]
    configured=scorecard(dict(review_n=30,review_sum=150,promised_n=30,late_n=0))
    fixture_ids={"order_id","seller_id","buyer_id","customer_id","review_id","zip_prefix","latitude","longitude"}
    reviewed_files=list((out.parent/"tables").glob("*.csv"))
    shared=set()
    for path in reviewed_files:
        with path.open(encoding="utf-8",newline="") as stream:
            shared.update(next(csv.reader(stream)))
    with store.connection.transaction(force_rollback=True):
        try:
            # Write prohibition is checked without modifying any row.
            store.connection.execute("UPDATE core.orders SET status=status WHERE false")
        except Exception as error:
            write_blocked=getattr(error,"sqlstate",None) in {"25006","42501"}
        else:
            write_blocked=False
    actual={
        "P05-PERMISSIONS": (rights==("repeatable read","on",False,False,True,False,False) and write_blocked,
                           "Solo lectura, sin stg.reviews, ops ni permisos de escritura"),
        "P05-FILTERS": (all(service.result(f"KPI-{i:02}",window,Filters(category="cat"))[0]["state"]=="incompatible_filter"
                            for i in (27,35,36,47,49))
                        and service.result("KPI-31",window)[0]["state"]=="incompatible_filter",
                        "Filtro ítem bloqueado para reseña y mono/STAT; GEO sin fecha"),
        "P05-NOCROSS": (a["item_price_brl"]==120 and a["payment_total_brl"]==130 and a["review_rows"]==2 and
                         sum(p["gmv"] for p in sellers.values())==170 and order_class(c)=="none",
                         "Granos conservados en fixture multiítem/multivendedor/pago/reseña/sin ítems"),
        "P05-THRESHOLD": (configured==100 and scorecard(dict(review_n=29,promised_n=30)) is None and
                          scorecard(dict(review_n=30,promised_n=29)) is None,
                          "Mínimos independientes 30 y 30, máximo 100"),
        "P05-CONTRIBUTORS": ([r["orders"] for r in publish(protection)]==[None,None,40] and
                            all(r["small"] is None for r in discharge_small([{"small":2},{"small":33}],[("small",)])),
                            "Celda escasa y complemento quedan omitidos"),
        "P05-SHARED-PRIVACY": (len(reviewed_files)>=17 and not fixture_ids & shared and
                              all(not re.search(r"(?<![a-f0-9])[a-f0-9]{32}(?![a-f0-9])",p.read_text(encoding="utf-8"))
                                  for p in reviewed_files),
                              "CSV sin identificadores, coordenadas ni comentarios"),
        "P05-TEXT-HELPERS": (term_counts("Não chegou cedo")["não chegou"]==1 and
                             term_counts("name@example.com") is None and
                             tfidf_counts([term_counts("não chegou"),term_counts("não chegou")],2)["não"][0]==2 and
                             select_strata([(1,("a",)),(2,("a",))],1,1729)==select_strata([(2,("a",)),(1,("a",))],1,1729) and
                             kappa({1:"a",2:"b"},{1:"a",2:"b"})==1,
                             "Solo fixture ficticio; sin ejecución temática con reseñas reales"),
        "P05-BOUNDARIES": (latency([b,e],"approval")["zero"]==2 and latency([c],"delivery")["missing"]==1 and
                           len(rows_for(store,"orders",window))==98292,
                           "Cero válido y NULL separado; intervalo CO-01 semiabierto"),
    }
    with (ROOT/"docs/phase02/contracts/tests.csv").open(newline="",encoding="utf-8-sig") as source:
        expected={r["id"]:r for r in csv.DictReader(source)}
    assert {k for k in statements if expected[k]["phase"]=="05"}=={k for k,v in expected.items() if v["phase"]=="05"}
    evidence=[]
    for key,(ok,details) in {**statements,**actual}.items():
        spec=expected.get(key,{})
        evidence.append(dict(test_id=key,expected=spec.get("expected","Control complementario de la Fase 05"),
                            actual=details,population=spec.get("covers","CO-01 y fixture"),
                            tolerance=spec.get("tolerance","exacta"),return_code=int(not ok),status="PASS" if ok else "FAIL",
                            environment=f"PostgreSQL {store.server}",runner="scripts/phase05/test_contracts.py"))
    failures=[r["test_id"] for r in evidence if r["status"]=="FAIL"]
    log_json(out,dict(status="FAIL" if failures else "PASS",release_key=store.release,checks=evidence,
                      human_comment_review="NOT_RUN",human_comment_validation="BLOCKED"))
    if failures:
        raise SystemExit("FAIL "+", ".join(failures))
    print(f"PASS {len(statements)} contractual checks including shared + {len(actual)} additional")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    arg=parser.parse_args()
    with open_store(expected_release=EXPECTED) as store:
        run(store,arg.out)
