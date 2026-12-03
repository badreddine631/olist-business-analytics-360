"""Financial metrics by contractual grain. Amounts stay in PostgreSQL NUMERIC or Decimal."""
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import partial
import json

from scripts.phase03.db import query_rows
from .contracts import ROOT, Filters, metric_record
from .service import Metrics
from .phase05 import OperationsMetrics

CONFIG = json.loads((ROOT / "config/phase07.json").read_text(encoding="utf-8"))
ASSUMPTIONS = json.loads((ROOT / "config/phase07_scenarios.json").read_text(encoding="utf-8"))
SQL_DIR = ROOT / "sql/phase07"
CENT = Decimal("0.01")
ZERO = Decimal(0)
COMPARABLE = ("exact", "one_cent", "outside_one_cent")
STATES = (*COMPARABLE, "only_items", "only_payments", "neither", "invalid_amount")
UNAVAILABLE = {
    "KPI-39": "No hay beneficio incremental atribuible, contrafactual ni inversión.",
    "KPI-41": "No hay liquidaciones netas, costes atribuibles, impuestos ni devoluciones.",
    "KPI-42": "No hay libro de liquidaciones, contratos ni ajustes de comisiones.",
    "KPI-45": "No hay eventos de devolución verificables ni su liquidación.",
}
PAYMENT_CODES = {"KPI-03", "KPI-33"}


def read_query(store, name, window, filters=Filters(), **extra):
    if name not in ("finance_orders", "payments", "stat_orders", "stat_reviews"):
        raise ValueError("Unknown Phase 07 query")
    parameters = dict(start=window.start, end=window.end, uf=filters.uf,
                      status=filters.status, payment_method=filters.payment_method, **extra)
    key = ("phase07:" + name, tuple(sorted(parameters.items())))
    if key not in store.cache:
        statement = (SQL_DIR / (name + ".sql")).read_text(encoding="utf-8")
        store.cache[key] = query_rows(store.connection, statement, parameters)
    return store.cache[key]


def fraction(numerator, denominator):
    return Decimal(numerator) / Decimal(denominator) if denominator else None


def reconciliation(rows):
    comparable = [r for r in rows if r["reconciliation_state"] in COMPARABLE]
    if any((r["payment_delta_brl"] is not None) != (r["reconciliation_state"] in COMPARABLE) for r in rows):
        raise AssertionError("Unexpected reconciliation scope")
    states = Counter(row["reconciliation_state"] for row in rows)
    def amount(field):
        return sum((row[field] for row in comparable), ZERO) if comparable else None
    price, freight, items, paid, delta = map(
        amount, ("item_price_brl","freight_brl","item_total_brl","payment_total_brl","payment_delta_brl")
    )
    if comparable and (price + freight != items or paid - items != delta):
        raise AssertionError("Monetary reconciliation failed")
    return dict(orders=len(rows), comparable=len(comparable), merchandise_brl=price,
                freight_brl=freight, basket_brl=items, paid_brl=paid, signed_delta_brl=delta,
                abs_delta_brl=sum((abs(row["payment_delta_brl"]) for row in comparable), ZERO) if comparable else None,
                outside_rate=fraction(states["outside_one_cent"], len(comparable)),
                item_presence=sum(bool(r["item_rows"]) for r in rows),
                payment_presence=sum(bool(r["payment_rows"]) for r in rows),
                complete_items=sum(r["item_total_brl"] is not None for r in rows),
                complete_payments=sum(r["payment_total_brl"] is not None for r in rows),
                **{state:states[state] for state in STATES})


def baskets(rows):
    eligible = [r for r in rows if r["is_u"]]
    return dict(delivered=sum(r["status"]=="delivered" for r in rows), n=len(eligible),
                merchandise_brl=sum((r["item_price_brl"] for r in eligible), ZERO) if eligible else None,
                freight_brl=sum((r["freight_brl"] for r in eligible), ZERO) if eligible else None,
                basket_brl=sum((r["item_total_brl"] for r in eligible), ZERO) if eligible else None)


def payments(rows):
    valid = [r["value"] for r in rows if r["value"] is not None and r["value"]>=0]
    return dict(lines=len(rows), orders=len({r["order_id"] for r in rows}), valid_values=len(valid),
                zero_values=valid.count(ZERO), invalid_values=len(rows)-len(valid),
                paid_brl=sum(valid,ZERO) if valid else None,
                positive_installments=sum(r["installments"] is not None and r["installments"]>0 for r in rows),
                zero_installments=sum(r["installments"]==0 for r in rows),
                unknown_installments=sum(r["installments"] is None for r in rows),
                negative_installments=sum(r["installments"] is not None and r["installments"]<0 for r in rows))


def grouping(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return dict(sorted(groups.items()))


def scenarios(basket, multipliers=None):
    if basket["freight_brl"] is None:
        return []
    chosen=ASSUMPTIONS["owner_approved_multipliers"] if multipliers is None else multipliers
    if len(chosen)!=3 or any(not Decimal(x).is_finite() or Decimal(x)<0 for x in chosen):
        raise ValueError("Expected three nonnegative finite multipliers")
    values=[*chosen,ASSUMPTIONS["baseline_multiplier"],ASSUMPTIONS["extra_unapproved_sensitivity_multiplier"]]
    labels=("conservative","central","favorable","base","upside_freight")
    origin=("owner_approved_for_simulation" if multipliers is None else "user_parameter_unverified")
    origins=[origin]*3+["arithmetic_control","illustrative_sensitivity"]
    rows=[]
    for label,value,provenance in zip(labels,values,origins,strict=True):
        factor=Decimal(value)
        total=(basket["freight_brl"]*factor).quantize(CENT,rounding=ROUND_HALF_UP)
        rows.append(dict(scenario=label,n=basket["n"],factor=factor,observed_freight_brl=basket["freight_brl"],
                         simulated_freight_brl=total,change_brl=total-basket["freight_brl"],
                         simulated_basket_brl=total+basket["merchandise_brl"],assumptions=provenance))
    return rows


class FinanceMetrics:
    """Expose the Phase 07 additions without modifying historical semantic APIs."""
    def __init__(self,store):
        self.store=store

    def result(self,code,window,filters=Filters()):
        if code in {"KPI-01","KPI-02"}:
            return Metrics(self.store).result(code,window,filters)
        if code in {"KPI-05","KPI-08","KPI-24","KPI-26","KPI-27","KPI-36","KPI-47"}:
            return OperationsMetrics(self.store).result(code,window,filters)
        if code not in PAYMENT_CODES | {"KPI-13","KPI-34"} | UNAVAILABLE.keys():
            raise ValueError("Unknown Phase 07 metric")
        allowed = {"uf","status"} if code not in UNAVAILABLE else set()
        if code in PAYMENT_CODES:
            allowed.add("payment_method")
        refused = {name:"incompatible_filter" for name in filters.present() if name not in allowed}
        result = partial(metric_record,code,self.store.release,window,query="sql/phase07")
        if refused:
            return [{**result(state="incompatible_filter",reason="Filtro incompatible con la población o el grano."),
                     "metric_version":CONFIG["version"],"applied_filters":{},"rejected_filters":refused}]
        if code in UNAVAILABLE:
            return [{**result(state="unavailable",reason=UNAVAILABLE[code]),"metric_version":CONFIG["version"]}]
        if code in PAYMENT_CODES:
            lines = read_query(self.store,"payments",window,filters)
            group = grouping(lines,lambda r:r["method"])
            candidates = [("all", lines), *group.items()] if filters.payment_method is None else [(filters.payment_method,lines)]
            snapshots = []
            for method,rows in candidates:
                data = payments(rows)
                if code=="KPI-03":
                    value = data["paid_brl"]
                    snapshots.append(result(value=value,n=data["valid_values"],numerator=value,
                                            denominator=1 if value is not None else None,
                                            coverage=data,extra={"method":method}))
                else:
                    installments=Counter(r["installments"] for r in rows if r["installments"] is not None and r["installments"]>0)
                    snapshots.append(result(value=len(rows),n=len(rows),numerator=len(rows),denominator=len(lines),
                        coverage=data,extra={"method":method,"line_share":fraction(len(rows),len(lines)),
                        "installment_distribution":[{"k":k,"n":n,"denominator":data["positive_installments"],
                                        "share":fraction(n,data["positive_installments"])} for k,n in sorted(installments.items())]}))
            return [{**r,"metric_version":CONFIG["version"],"applied_filters":filters.present()} for r in snapshots]
        rows = read_query(self.store,"finance_orders",window,filters)
        if code=="KPI-13":
            data = baskets(rows)
            out = result(value=data["basket_brl"],n=data["n"],numerator=data["basket_brl"],
                         denominator=1 if data["n"] else None,coverage=data)
        else:
            data = reconciliation(rows)
            out = result(value=data["outside_rate"],n=data["comparable"],numerator=data["outside_one_cent"],
                         denominator=data["comparable"],coverage=data)
        return [{**out,"metric_version":CONFIG["version"],"applied_filters":filters.present()}]
