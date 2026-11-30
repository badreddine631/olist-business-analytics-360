"""Typed requests and transparent output metadata for the approved v0.4 metrics."""

import csv
from dataclasses import asdict, dataclass, fields
from datetime import date
from decimal import Decimal
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[2]
CONFIG = json.loads((ROOT / "config/phase04.json").read_text(encoding="utf-8"))
SUPPORTED = {f"KPI-{n:02d}" for n in (1,2,4,6,10,11,12,14,15,16,17,18,19,20,21,22,23,44,48)}
STATES = frozenset("approved canceled created delivered invoiced processing shipped unavailable".split())
UFS = frozenset("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split())
IDS = re.compile(r"[a-fA-F0-9]{32}")
CATEGORIES = re.compile(r"[a-z0-9_]{1,100}")
with (ROOT/"docs/phase02/contracts/kpis.csv").open(encoding="utf-8-sig", newline="") as handle:
    CATALOG = {row["id"]: row for row in csv.DictReader(handle)}
ITEM_FILTERS = frozenset({"seller","product","category"})
ORDER_ITEM_IDS = {"KPI-10","KPI-11"}
ITEM_KPIS = {"KPI-01","KPI-02","KPI-12","KPI-14","KPI-15","KPI-20","KPI-48"}
COHORT_KPIS = {"KPI-17","KPI-18","KPI-21","KPI-22","KPI-23"}


@dataclass(frozen=True)
class Window:
    start: date
    end: date

    def __post_init__(self):
        if type(self.start) is not date or type(self.end) is not date or self.end <= self.start:
            raise ValueError("Expected a nonempty civil-date interval [start,end)")

    def record(self):
        return {"start": self.start.isoformat(), "end_exclusive": self.end.isoformat()}


def configured_window(first="principal_start", last="principal_end"):
    return Window(date.fromisoformat(CONFIG[first]),date.fromisoformat(CONFIG[last]))


@dataclass(frozen=True)
class Filters:
    uf: str | None = None
    status: str | None = None
    seller: str | None = None
    product: str | None = None
    category: str | None = None
    payment_method: str | None = None

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self,field.name)
            if value is not None and not isinstance(value,str):
                raise TypeError(f"Filter {field.name} must be text")
        if self.uf is not None and self.uf not in UFS:
            raise ValueError("Unrecognized UF")
        if self.status is not None and self.status not in STATES:
            raise ValueError("Unrecognized order status")
        if any(v is not None and not IDS.fullmatch(v) for v in (self.seller,self.product)):
            raise ValueError("Seller and product filters require a valid source key format")
        if self.category is not None and not CATEGORIES.fullmatch(self.category):
            raise ValueError("Unrecognized category code format")
        if self.payment_method is not None and self.payment_method not in {
            "credit_card","boleto","voucher","debit_card","not_defined"
        }:
            raise ValueError("Unrecognized payment method")

    def present(self):
        return {k:v for k,v in asdict(self).items() if v is not None}

    def item_scoped(self):
        return bool(ITEM_FILTERS & self.present().keys())


def rejected_filters(metric, filters):
    present=filters.present()
    allowed={"uf"}
    if metric in ITEM_KPIS or metric in ORDER_ITEM_IDS:
        allowed.update(ITEM_FILTERS)
    if metric=="KPI-10" or (metric!="KPI-03" and filters.status=="delivered"):
        allowed.add("status")
    if metric in COHORT_KPIS or metric=="KPI-44":
        allowed=set()
    if metric=="KPI-03":
        allowed={"uf","status","payment_method"}
    return {k:"incompatible_filter" for k in present.keys()-allowed}


def ratio(numerator, denominator):
    if numerator is None or denominator is None or denominator<=0:
        return None
    return Decimal(numerator)/Decimal(denominator)


def metric_record(metric, release, window, filters=Filters(), *, value=None,n=None,numerator=None,
                  denominator=None, state=None, reason=None, coverage=None, exclusions=None,
                  reference=None, query=None, extra=None):
    contract=CATALOG[metric]
    rejected=rejected_filters(metric,filters)
    if rejected:
        state,reason,value,n,numerator,denominator="incompatible_filter","Filtro fuera del grano contractual",None,None,None,None
    if state is None:
        state="available" if value is not None else "empty"
    if value is None and reason is None:
        reason="Sin observaciones elegibles para este cálculo"
    return {
        "metric_id":metric,"metric_version":CONFIG["metric_version"],"release_key":release,
        "period":window.record(),"reference_period":reference.record() if reference else None,
        "attribution":"purchase_on (fecha civil de compra)",
        "applied_filters":{k:v for k,v in filters.present().items() if k not in rejected},
        "rejected_filters":dict(sorted(rejected.items())),
        "population":contract["population"],"unit":contract["unit"],"value":value,
        "n":n,"numerator":numerator,"denominator":denominator,"state":state,"reason_nd":reason,
        "exclusions":exclusions if exclusions is not None else contract["null_exclusion"],
        "coverage":coverage if coverage is not None else {},
        "source":contract["source"],"query":query or "src.analytics.service",
        "warnings":contract["limitation"],"detail":extra if extra is not None else {},
    }
