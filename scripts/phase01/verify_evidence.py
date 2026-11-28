"""Check evidence identities and compare two independently generated runs."""

import argparse
import csv
import json
from pathlib import Path

from audit import EXPECTED_TOTAL, sha256
from schema import RELATIONSHIPS, TABLES

EVIDENCE_FILES = (
    "audit_summary.json", "source_manifest.csv", "table_profile.csv", "column_profile.csv",
    "data_dictionary.csv", "quality_checks.csv", "key_checks.csv", "relationship_checks.csv",
    "category_frequencies.csv", "temporal_coverage.csv", "order_status_dates.csv", "date_sequence.csv",
    "payment_methods.csv", "payment_reconciliation.csv", "fanout_checks.csv",
    "review_text_coverage.csv", "translation_coverage.csv", "geolocation_diagnostics.csv",
    "funnel_diagnostics.csv",
)


def read_rows(root, name):
    with (root / f"{name}.csv").open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def require(condition, failure):
    if not condition:
        raise ValueError(failure)


def verify(root):
    summary = json.loads((root / "audit_summary.json").read_text(encoding="utf-8"))
    tables = {row["table"]: row for row in read_rows(root, "table_profile")}
    require(set(TABLES) == set(tables) and summary["tables"] == len(tables), "Table inventory changed")
    profiles = read_rows(root, "column_profile")
    dictionary = read_rows(root, "data_dictionary")
    require({(p["table"], p["column"]) for p in profiles} ==
            {(p["table"], p["original_column"]) for p in dictionary}, "Dictionary coverage mismatch")
    require(len(dictionary) == len(profiles) == summary["columns"], "Dictionary or profile width mismatch")
    require(sum(int(t["rows"]) for t in tables.values()) == summary["rows"] == EXPECTED_TOTAL,
            "Record total mismatch")
    for name, spec in TABLES.items():
        row = tables[name]
        require(int(row["rows"]) == spec[0] and int(row["columns"]) == spec[1], f"Source contract mismatch for {name}")
        require(json.loads(row["original_columns_json"]) == [p["column"] for p in profiles if p["table"] == name],
                f"Original column order mismatch for {name}")
    manifest = read_rows(root, "source_manifest")
    require(len(manifest) == summary["manifest_records"], "Manifest file count mismatch")
    require(manifest[0]["read_status"] == "CRC_VALIDATED" and manifest[0]["sha256"] == summary["archive_sha256"],
            "Missing consistent ZIP identity or CRC")
    require(len([r for r in manifest if r["kind"] == "dataset" and r["read_status"] == "READ"]) == len(tables),
            "Missing CSV in source manifest")
    checks = read_rows(root, "quality_checks")
    require(len(checks) == summary["checks"] == len({q["check_id"] for q in checks}), "Check count or IDs mismatch")
    for check in checks:
        n, d = int(check["numerator"]), int(check["denominator"])
        require(0 <= n <= d, "Quality check numerator outside its population")
        require(check["result"] == (("DETECTED" if n else "NO_CASES") if d else "NO_POPULATION"),
                "Inconsistent check status")
    require(sum(check["result"] == "DETECTED" for check in checks) == summary["detected_checks"],
            "Detected count mismatch")

    relation_rows = read_rows(root, "relationship_checks")
    require({r["relationship_id"] for r in relation_rows} == {r[0] for r in RELATIONSHIPS}, "Relation coverage changed")
    for row in relation_rows:
        for side in ("left", "right"):
            require(sum(int(row[f"{side}_{field}"]) for field in ("matched_rows", "unmatched_nonnull_rows", "null_key_rows"))
                    == int(row[f"{side}_rows"]), f"Relation partition mismatch: {row['relationship_id']} {side}")
        require(int(row["left_join_rows"]) == int(row["inner_join_rows"]) + int(row["left_rows"])
                - int(row["left_matched_rows"]), "Left join row calculation mismatch")
    scope = {row["scenario"]: row for row in read_rows(root, "fanout_checks")}
    base, pre = scope["independent_raw"], scope["preaggregated_by_order"]
    for field in ("items_total_cents", "payments_total_cents", "order_population"):
        require(base[field] == pre[field], f"Preaggregation lost {field}")
    require(pre["rows"] == pre["order_population"], "Preaggregation does not have order grain")
    amounts = read_rows(root, "payment_reconciliation")
    for row in amounts:
        require(sum(int(row[field]) for field in ("exact", "nonzero_within_one_cent", "outside_one_cent")) ==
                int(row["comparable"]), "Reconciliation buckets are not disjoint and exhaustive")
        require(sum(int(row[field]) for field in ("only_items", "only_payments", "neither", "with_both")) ==
                int(row["orders_in_union"]), "Reconciliation coverage mismatch")
    purchase = [row for row in read_rows(root, "temporal_coverage") if row["column"] == "order_purchase_timestamp"]
    require(sum(int(row["rows"]) for row in purchase) == int(tables["orders"]["rows"]), "Purchase coverage mismatch")
    for row in profiles:
        if row["column"] in {"review_comment_title", "review_comment_message"}:
            require(row["safe_example"] == "[contenido omitido]" and row["top_frequencies_json"] == "",
                    "Private review text in column profile")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--check-chart", action="store_true")
    args = parser.parse_args()
    summary = verify(args.root)
    print(f"Evidence invariants PASSED ({summary['tables']} tables, {summary['columns']} columns, {summary['checks']} checks)")
    if args.compare:
        verify(args.compare)
        names = (*EVIDENCE_FILES, "order_purchase_coverage.png") if args.check_chart else EVIDENCE_FILES
        differences = [name for name in names if sha256(args.root / name) != sha256(args.compare / name)]
        require(not differences, f"Reproducibility mismatch: {', '.join(differences)}")
        print(f"Byte-for-byte reproduction PASSED ({len(names)} evidence files)")


if __name__ == "__main__":
    main()
