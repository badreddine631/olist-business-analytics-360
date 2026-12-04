"""Independently recover original CSV cells and recompute M12 using integer fractions."""

import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read_csv(relative):
    with (ROOT / relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def round_half_up(value, quantum):
    scaled = abs(value / quantum)
    rounded = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    return rounded * quantum * (1 if value >= 0 else -1)


def lookup(path, selector):
    [row] = [row for row in read_csv(path) if all(row[k] == value for k, value in selector.items())]
    return row


def verify(evidence):
    data = json.loads((evidence / "strategy_payload.json").read_bytes())
    specs = json.loads((ROOT / "config/phase08_findings.json").read_bytes())
    by_id = {published["id"]: published for published in data["findings"]}
    assert len(specs) == len(by_id) == len(data["findings"])
    cells = 0
    for spec in specs:
        published = by_id[spec["id"]]
        for field in ("original_finding", "question", "module", "source", "selector", "population", "period", "classification"):
            assert published[field] == spec[field], (field, spec["id"])
        original = lookup(spec["source"], spec["selector"])
        historic = lookup(published["original_registry"], {"id": spec["original_finding"]})
        assert historic["question"] == spec["question"]
        assert published["values"] == {k: original[k] for k in spec["fields"]}, spec["id"]
        assert sha256((ROOT / spec["source"]).read_bytes()).hexdigest() == published["source_sha256"]
        cells += len(spec["fields"])

    cohort = {
        "KPI-05": ("reports/phase05/tables/promise.csv", {"scope": "all", "label": "all"}, "late", "eligible", 1),
        "KPI-07": ("reports/phase06/tables/conversion_horizons.csv",
                   {"scenario": "principal", "base": "dynamic", "horizon": "90"}, "converted", "eligible", 100),
        "KPI-30": ("reports/phase06/tables/followup_scenarios.csv",
                   {"variant": "principal", "base": "fixed_90", "horizon": "90"}, "active", "mature_linked", 100),
    }
    counts = {key: 0 for key in (*cohort, "KPI-02", "KPI-37", "KPI-39")}
    unit = Fraction(1, 1_000_000)
    for row in data["scenarios"]:
        kpi = row["kpi"]
        counts[kpi] += 1
        if kpi in {"KPI-37", "KPI-39"}:
            assert row["simulated_value"] is row["baseline_n"] is None
            assert row["classification"] == "unavailable_metric"
        elif kpi == "KPI-02":
            record = lookup("reports/phase07/tables/freight_scenarios.csv", row["selector"])
            orig = lookup("reports/phase07/tables/freight_scenarios.csv", {"scenario": "base"})
            amount = Fraction(orig["observed_freight_brl"])
            multiplier = Fraction(record["factor"])
            rounded = round_half_up(amount * multiplier, Fraction(1, 100))
            assert Fraction(row["baseline_n"]) == amount and row["coverage_orders"] == int(orig["n"])
            assert Fraction(row["parameter"]) == multiplier
            assert Fraction(row["simulated_value"]) == rounded and Fraction(row["change_brl"]) == rounded - amount
            approved = record["assumptions"] == "owner_approved_for_simulation"
            assert (row["approval"] == "owner_approved_D61") == approved
        else:
            path, scope, field_n, field_d, multiplier = cohort[kpi]
            record = lookup(path, scope)
            original, denominator = int(record[field_n]), int(record[field_d])
            shift = Fraction(row["parameter"]) * (original if multiplier == 1 else Fraction(denominator, multiplier))
            numerator = round_half_up(original + shift, Fraction(1))
            assert (row["baseline_n"], row["denominator"], row["simulated_n"]) == (original, denominator, numerator)
            assert Fraction(row["baseline_value"]) == round_half_up(Fraction(original, denominator), unit)
            assert Fraction(row["simulated_value"]) == round_half_up(Fraction(numerator, denominator), unit)
            assert Fraction(row["change_pp"]) == round_half_up(Fraction(100 * (numerator - original), denominator), unit)
            assert row["approval"] == ("identity_control" if shift == 0 else "illustrative_unapproved")
    assert set(counts.values()) == {1, 5}

    rules = {
        (1, 1): "lower_priority", (1, 2): "lower_priority", (1, 3): "lower_priority",
        (2, 1): "quick_action", (2, 2): "strategic", (2, 3): "lower_priority",
        (3, 1): "quick_action", (3, 2): "quick_action", (3, 3): "strategic",
    }
    checked = 0
    for item in data["initiatives"]:
        eligible = {(i, e) for i, e in product(range(1, 4), repeat=2)
                    if abs(i - item["impact"]) <= 1 and abs(e - item["effort"]) <= 1}
        expected = {(i, e): ("evidence_conditioned" if item["evidence_gate"] else rules[i, e], rules[i, e])
                    for i, e in eligible}
        actual = {(r["impact"], r["effort"]): (r["priority"], r["priority_if_gate_clears"])
                  for r in data["priority_sensitivity"] if r["initiative_id"] == item["id"]}
        assert actual == expected
        checked += len(actual)
    return {
        "status": "PASS", "baseline_observations": len(specs), "original_cells_recovered": cells,
        "scenarios_verified_by_kpi": counts, "priority_grid_cells": checked,
        "method": "Independent CSV selectors, Fraction rounding, and explicit decision matrix",
        "comparison_tolerance": "none; exact at declared publication precision",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    evidence = verify(args.evidence)
    args.out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(evidence["status"], evidence["original_cells_recovered"], evidence["priority_grid_cells"])
