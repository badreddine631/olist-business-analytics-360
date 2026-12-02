"""Contract cases using real PostgreSQL and isolated VALUES fixtures."""
import argparse
import csv
from datetime import date,datetime
from decimal import Decimal
from pathlib import Path
import re

from scripts.phase04.__main__ import EXPECTED,log_json
from src.analytics.contracts import Filters,ROOT,configured_window
from src.analytics.phase05 import rows_for
from src.analytics.phase06 import (AcquisitionFilters,MarketMetrics,conversion,cycles,day,
                                    followup_outcomes,read_relation,followup_params)
from src.analytics.phase06_geo import choose_reference,medoid,prefix
from src.analytics.store import open_store
from .charts import geometry

MATCHES="""
WITH fx(seller_id,status,purchase,amount) AS (
 VALUES ('a','delivered',timestamp '2018-02-28 23:59:59',90::numeric),
 ('a','delivered','2018-03-01 00:00:00',30),
 ('a','delivered','2018-03-01 00:00:00',50),
 ('a','delivered','2018-03-31 00:00:00',200),
 ('a','canceled','2018-03-02 00:00:00',100)
)
SELECT count(*),sum(amount),min(purchase) FROM fx
WHERE seller_id='a' AND status='delivered' AND purchase>=timestamp '2018-03-01'
AND purchase<timestamp '2018-03-31'
"""


def run(store,out):
    window=configured_window()
    service=MarketMetrics(store)
    cutoff=date(2018,11,1)
    contact=date(2018,3,1)
    def row(outcome,event,day_=contact,offset=None):
        return dict(first_contact_on=day_,outcome_state=outcome,won_at=event,has_deal=outcome!="no_observed_deal",
                    cycle_days=offset,origin=None)
    cases=[row("linked_valid",datetime(2018,3,1,20),offset=0),
           row("linked_valid",datetime(2018,3,31),offset=30),row("no_observed_deal",None),
           row("linked_invalid",datetime(2018,2,28)),row("linked_invalid",None),
           row("no_observed_deal",None,date(2018,10,25))]
    f=conversion(cases,30,cutoff)
    now=datetime(2018,3,1)
    scopes=[dict(seller_id_linked=seller,window_state=state,post_orders=n,post_lines=1 if n else 0 if n==0 else None,
                 offset_days=offset,pairs=pairs,gmv=Decimal("29.32") if n else 0 if n==0 else None,
                 common_closes=datetime(2018,6,1),cutoff=datetime(2018,9,1))
            for seller,state,n,offset,pairs in [
                 ("linked","mature",1,3,["o"]),("linked","mature",1,4,["o"]),
                 ("absent_activity","mature",0,None,None),("linked2","censored",None,None,None),
                 (None,"mature",None,None,None)]]
    follow=followup_outcomes(scopes)
    exact=store.connection.execute(MATCHES).fetchone()
    geo=read_relation(store,"geo_population")
    territory=read_relation(store,"territory",start=window.start,end=window.end)
    all_geo=next(r for r in territory if r["side"]=="global")
    geo_f=rows_for(store,"items",window)
    e={k:service.result(k)[0] for k in ("KPI-38","KPI-40","KPI-43")}
    basic={
        "TK-07": (f["converted"]==1 and f["eligible"]==3 and f["after_horizon"]==1 and f["no_deal_observed"]==1
                   and (f["censored"],f["invalid"])==(1,2),
                   "D=3, mismo día cuenta, día 30 excluido, sin acuerdo conservado, un inmaduro, dos inválidos"),
        "TK-09": (exact==(2,Decimal(80),now) and follow["offset_p50"]==Decimal("3.5"),
                  "Compra previa y al cierre excluidas; offset N/D para sin actividad"),
        "TK-29": (cycles(cases[:1],cutoff)["p50"]==0,"Acuerdo misma fecha tiene 0 días"),
        "TK-30": (follow["mature_linked"]==3 and follow["active"]==2 and follow["without_activity"]==1,
                  "Enlazado sin observación incluido en D, censurado/no enlace excluidos"),
        "TK-38": (e["KPI-38"]["value"] is None and "inversión" in e["KPI-38"]["reason_nd"],"N/D sin coste atribuible"),
        "TK-40": (e["KPI-40"]["value"] is None and "gasto" in e["KPI-40"]["reason_nd"],"N/D sin gasto ni atribución"),
        "TK-43": (e["KPI-43"]["value"] is None and "mercado" in e["KPI-43"]["reason_nd"],"N/D sin mercado comparable"),
        "TK-46": (f["observed"]==6 and len(cases)==6 and any(r["origin"] is None for r in cases),
                  "Se cuentan contactos sin acuerdo y origen desconocido"),
        "TK-02": (all_geo["freight"]==Decimal("2176408.87"),"2.176.408,87 BRL exactos en línea"),
        "TK-16": (all_geo["buyers"]==service.result("KPI-16",window)[0]["value"]==92416,
                  "92.416 compradores persistentes total DISTINCT"),
        "TK-24": (service.result("KPI-24",window)[-1]["denominator"]==95453,
                  "95.453 pares de fechas compra–entrega válidos"),
        "TK-28": (all_geo["gmv"]==service.result("KPI-28",window)[0]["value"]==Decimal("13069228.77"),
                  "13.069.228,77 BRL sin duplicaciones de atribución"),
        "TK-31": (sum(r["records"] for r in geo if r["side"]=="seller")==3095 and
                  sum(r["usable"] for r in geo if r["side"]=="seller")==3047,"3.047/3.095 registros vendedor usables"),
        "TK-32": (len(geo_f)==108967 and sum(r["distance_state"]=="usable" for r in geo_f)==107191,
                  "Todas las líneas conservadas incluso CEP no enlazado o discordante"),
    }
    rights=store.connection.execute("""
      SELECT current_setting('transaction_isolation'),current_setting('transaction_read_only'),
       has_schema_privilege('stg','USAGE'),has_schema_privilege('ops','USAGE'),has_table_privilege('core.deal','INSERT')
    """).fetchone()
    files=list((out.parent/"tables").glob("*.csv"))
    patterns=r"(?<![a-f0-9])[a-f0-9]{32}(?![a-f0-9])"
    contact_sql=read_relation(store,"followup",**followup_params())
    maturity=conversion([row("no_observed_deal",None,date(2018,10,2))],30,cutoff)
    approved=choose_reference({("SP","a",(-23.,-46.)),("SP","a",(-23.,-44.)),("RJ","b",(-23.,-42.))})
    fixture_distance=medoid(((-23.,-46.),(-23.,-44.)))
    extra={
        "P06-PERMISSIONS":(rights==("repeatable read","on",False,False,False),"Snapshot de solo lectura; no ops/stg ni escrituras"),
        "P06-FILTERS":(service.result("KPI-07",filters=Filters(uf="SP"))[0]["state"]=="incompatible_filter" and
                       service.result("KPI-30",acquisition=AcquisitionFilters(origin="unknown"))[0]["state"]=="incompatible_filter" and
                       service.result("KPI-28",window,acquisition=AcquisitionFilters(origin="unknown"))[0]["state"]=="incompatible_filter" and
                       service.result("KPI-16",window,geo_uf="RJ")[0]["state"]=="incompatible_filter",
                       "Ejes comercio, contacto, acuerdo y GEO separados"),
        "P06-EXACT-CUTOFF":(maturity["eligible"]==1 and maturity["censored"]==0 and exact[1]==80,
                           "contact+h=corte maduro; evento=cierre excluido y frontera inicial inclusiva"),
        "P06-MULTIAGREEMENT":(follow["distinct_seller_order_pairs"]==1 and follow["agreement_order_pairs"]==2 and
                              follow["repeated_sellers"]==1 and follow["order_ids_distinct"]==1,
                              "Dos acuerdos con un mismo vendedor: total único reconciliado"),
        "P06-GEO-VOTES":(approved[0:2]==("SP","a") and
                         choose_reference({("SP","a",(-23.,-46.)),("RJ","b",(-23.,-42.))})[0] is None and
                         fixture_distance==(-23.,-46.) and prefix("0123")=="00123",
                         "Mayoría estricta, empate sin UF, medioide determinista, conservación de ceros"),
        "P06-LINKS":(len(contact_sql)==842*12 and sum(r["seller_id_linked"] is None for r in contact_sql)==462*12,
                     "842 acuerdos en las 12 combinaciones; conserva 462 sin vínculo"),
        "P06-GEOMETRY":(len(geometry())==27 and {r["label"] for r in territory if r["side"]=="buyer"}==geometry().keys(),
                        "27 UF y código idéntico a cada grupo de compradores"),
        "P06-DISCLOSURE":(len(files)>=12 and all(not any(re.fullmatch(patterns,v) for r in csv.reader(
                f.read_text(encoding="utf-8").splitlines()) for v in r) for f in files)
            and all(not {"zip_prefix","mql_id","seller_id","order_id","sdr_id","sr_id","latitude","longitude"}&
                        set(f.read_text(encoding="utf-8").splitlines()[0].split(",")) for f in files),
            "CSV sin claves individuales, CEP ni coordenadas de transacciones"),
    }
    with (ROOT/"docs/phase02/contracts/tests.csv").open(encoding="utf-8-sig",newline="") as stream:
        published={r["id"]:r for r in csv.DictReader(stream)}
    assert {r["id"] for r in published.values() if r["phase"]=="06"}=={k for k in basic if published[k]["phase"]=="06"}
    report=[]
    for key,(ok,summary) in {**basic,**extra}.items():
        spec=published.get(key,{})
        report.append(dict(id=key,status="PASS" if ok else "FAIL",return_code=int(not ok),
                         expected=spec.get("expected","Control adicional Fase 06"),actual=summary,
                         tolerance=spec.get("tolerance","Exacta"),population=spec.get("covers","fixture y release exacta"),
                         environment=f"PostgreSQL {store.server}",runner="scripts/phase06/test_contracts.py"))
    failures=[r["id"] for r in report if r["status"]=="FAIL"]
    log_json(out,dict(status="FAIL" if failures else "PASS",checks=report,release_key=store.release))
    if failures:
        raise SystemExit("FAIL "+", ".join(failures))
    print(f"PASS Phase 06 {len(basic)} contractual checks including shared + {len(extra)} additional")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    with open_store(expected_release=EXPECTED) as store:
        run(store,a.out)
