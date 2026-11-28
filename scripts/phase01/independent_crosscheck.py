"""Independently verify selected Phase 01 facts with the standard library."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

DATA_PREFIX = "Proyecto1/datasets/brazilian_ecommerce/"

def records(archive, file):
    with archive.open(DATA_PREFIX + f"olist_{file}_dataset.csv") as stream:
        yield from csv.DictReader(TextIOWrapper(stream, encoding="utf-8", newline=""))

def aggregated(root, file):
    with (root / f"{file}.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))



def verify(archive, root):
    items, payments = defaultdict(Decimal), defaultdict(Decimal)
    i_counts, p_counts, r_counts = Counter(), Counter(), Counter()
    for r in records(archive, "order_items"):
        items[r["order_id"]] += Decimal(r["price"]) + Decimal(r["freight_value"])
        i_counts[r["order_id"]] += 1
    for r in records(archive, "order_payments"):
        payments[r["order_id"]] += Decimal(r["payment_value"])
        p_counts[r["order_id"]] += 1
    for r in records(archive, "order_reviews"):
        r_counts[r["order_id"]] += 1
    shared = items.keys() & payments.keys()
    base = aggregated(root, "fanout_checks")[0]
    latest = aggregated(root, "fanout_checks")[2]
    recon = aggregated(root, "payment_reconciliation")[0]
    assert len(shared) == int(base["order_population"]) == int(recon["comparable"])
    deltas = Counter(payments[key] - items[key] for key in shared)
    assert deltas[Decimal(0)] == int(recon["exact"])
    assert sum(n for d, n in deltas.items() if abs(d) == Decimal(".01")) == int(recon["nonzero_within_one_cent"])
    assert sum(n for d, n in deltas.items() if abs(d) > Decimal(".01")) == int(recon["outside_one_cent"])
    for field, totals, other in (("items", items, p_counts), ("payments", payments, i_counts)):
        assert sum(totals[key] for key in shared)*100 == int(base[field+"_total_cents"])
        assert sum(totals[key]*other[key]*max(1,r_counts[key]) for key in shared)*100 == int(latest[field+"_total_cents"])
    assert sum(i_counts[k]*p_counts[k]*max(1,r_counts[k]) for k in shared) == int(latest["rows"])

    eta_count = 0
    late_only_within_day = 0
    monthly = Counter()
    for r in records(archive, "orders"):
        eta = datetime.fromisoformat(r["order_estimated_delivery_date"])
        assert (eta.hour, eta.minute, eta.second) == (0, 0, 0)
        eta_count += 1
        monthly[r["order_purchase_timestamp"][:7]] += 1
        if r["order_delivered_customer_date"]:
            actual = datetime.fromisoformat(r["order_delivered_customer_date"])
            late_only_within_day += int(actual > eta and actual.date() == eta.date())
    assert eta_count == 99441
    expected_check = next(r for r in aggregated(root, "quality_checks") if r["check_id"] == "ETA_HOUR_SENSITIVITY")
    assert late_only_within_day == int(expected_check["numerator"])
    for r in aggregated(root, "temporal_coverage"):
        if r["column"] == "order_purchase_timestamp":
            assert monthly[r["month"]] == int(r["rows"])
    print(f"Independent CSV/Decimal: PASSED (reconciliation, fan-out totals and {eta_count} purchase and promise records)")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--zip", type=Path, required=True)
    cli.add_argument("--evidence", type=Path, required=True)
    args = cli.parse_args()
    with ZipFile(args.zip) as archive:
        verify(archive, args.evidence)


if __name__ == "__main__":
    main()
