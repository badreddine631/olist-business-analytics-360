"""Validate the Phase 02 design contracts and independent calculation examples."""

import argparse
import csv
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import Decimal
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

SVG = "{http://www.w3.org/2000/svg}"
DIAGRAMS = {"architecture", "data_flow", "conceptual", "logical", "physical_commerce", "physical_support"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        result = list(csv.DictReader(stream, strict=True))
    require(result and all(None not in row and None not in row.values() for row in result),
            f"Invalid CSV dimensions: {path}")
    return result


def unique(data, field):
    keys = [line[field] for line in data]
    require(all(keys) and len(set(keys)) == len(keys), f"Non-unique or empty {field}")
    return set(keys)


def model_checks(contracts, historical):
    columns = rows(contracts / "source_columns.csv")
    pilot = rows(historical / "data_dictionary.csv")
    require({(x["table"], x["original_column"]) for x in pilot} ==
            {(x["source_table"], x["source_column"]) for x in columns} and len(columns) == 70,
            "Missing or renamed original column in mapping")
    require(len({x["source_table"] for x in columns}) == 11, "Unexpected source table coverage")
    unique(columns, "rule_id")
    derived = rows(contracts / "derived_fields.csv")
    model = json.loads((contracts / "objects.json").read_text(encoding="utf-8"))
    types = {name: {field["name"]: field["type"] for field in obj["columns"]} for name, obj in model.items()}
    for source in columns:
        require(all(source.values()), "Empty source contract field")
        stage, target = source["staging_object"], source["destination_object"]
        require(types[stage][source["staging_column"]] == source["staging_type"], "Stage type mismatch")
        require(types[target][source["destination_column"]] == source["destination_type"], "Mapped type mismatch")
    for row in derived:
        require(row["name"] in types[row["object"]] and row["type"] == types[row["object"]][row["name"]],
                "Derived field does not match model")
    for name, obj in model.items():
        fields = unique(obj["columns"], "name")
        require(obj["key"] and set(obj["key"]).issubset(fields), f"Invalid PK/logical key: {name}")
        require(all(not x["nullable"] for x in obj["columns"] if x["name"] in obj["key"]),
                f"Nullable key: {name}")
        require(all(set(key).issubset(fields) for key in obj["unique"]), f"Invalid UK in {name}")
        require(all(x in model for x in obj.get("parents", [])), f"Unknown dependency in {name}")
        for relation in obj["foreign_keys"]:
            target = relation["target"]
            require(relation["target_columns"] in [model[target]["key"], *model[target]["unique"]],
                    f"Reference target is not a unique key: {name}")
            require([types[name][x] for x in relation["columns"]] ==
                    [types[target][x] for x in relation["target_columns"]], f"FK type mismatch: {name}")
    require(not any(fk["columns"] == ["seller_id"] for fk in model["core.deal"]["foreign_keys"]),
            "Closed deal accidentally constrained to observed seller")
    require(model["core.review"]["key"] == ["review_id", "order_id"], "Review changed grain")
    require(model["stg.geolocation"]["key"] == ["load_run_id", "source_record_no"], "Postal prefix is not raw PK")
    return model, types, len(derived)


def references(contracts, historical, types):
    kpis = rows(contracts / "kpis.csv")
    questions = rows(contracts / "questions.csv")
    issues = rows(contracts / "issues.csv")
    pages = rows(contracts / "pages.csv")
    tests = rows(contracts / "tests.csv")
    kpi_ids, question_ids, test_ids = (unique(table, "id") for table in (kpis, questions, tests))
    require({x["id"] for x in issues} == {f"I{i:02d}" for i in range(1, 16)} and len(issues) == 15,
            "Issue traceability incomplete")
    require({x["id"][:3] for x in questions} == {f"M{i:02d}" for i in range(1, 13)}, "Module coverage incomplete")
    require(all(re.fullmatch(r"M\d{2}-Q\d{2}", i) for i in question_ids), "Invalid question ID")
    require({f"KPI-{i:02d}" for i in range(1, 10)} <= kpi_ids, "Phase 01 KPI IDs lost")
    discovered_kpis = {key for question in questions for key in question["kpis"].split(",")}
    require(discovered_kpis == kpi_ids, "KPI not covered in questions or unknown KPI reference")
    for row in kpis:
        require(all(row.values()), f"Incomplete KPI: {row['id']}")
        require(row["tests"] in test_ids and set(row["questions"].split(",")) <= question_ids,
                f"Broken KPI question or test reference: {row['id']}")
        for src in row["source"].split(";"):
            name, colon, fields = src.partition(":")
            if re.fullmatch(r"(?:mart|core|stg)\.\w+", name):
                require(colon and name in types and set(fields.split(",")) <= types[name].keys(),
                        f"KPI source field mismatch: {row['id']} {src}")
    for item in issues:
        require(all((historical / name).is_file() for name in item["evidence_files"].split(";")),
                f"Missing issue evidence: {item['id']}")
        require(set(item["tests"].split(",")) <= test_ids, f"Unknown issue test: {item['id']}")
        if item["kpis"].startswith("KPI-"):
            require(set(item["kpis"].split(",")) <= kpi_ids, f"Unknown issue KPI: {item['id']}")
    for row in questions + pages:
        views = re.findall(r"\b(?:mart|core|stg|ops)\.\w+\b", row.get("sources", row.get("source", "")))
        require(set(views) <= types.keys(), f"Unknown object reference: {row['id']}")
    page_names = {
        "Home", "Executive Overview", "Sales", "Customer", "Product", "Logistics", "Customer Experience",
        "Seller Performance", "Marketing", "Sales Intelligence", "Geospatial", "Financial", "Statistical Insights",
        "Business Strategy", "Data Quality", "Metodología/Limitaciones",
    }
    unique(pages, "id")
    require(unique(pages, "page") == page_names, "Master navigation incomplete")
    for page in pages:
        require(set(page["kpis"].split()) <= kpi_ids, f"Unknown KPI in page {page['id']}")
    require(all(x["status"] == "NOT_RUN" for x in tests if x["phase"] != "02"),
            "Future tests incorrectly marked executed")
    return len(kpis), len(questions), len(issues), len(pages), len(tests)


def diagrams(root, model, render_check):
    files = root / "docs/phase02/diagrams"
    require({file.stem for file in files.glob("*.dot")} == DIAGRAMS, "Missing editable diagram")
    for name in sorted(DIAGRAMS):
        svg_file = files / f"{name}.svg"
        tree = ET.parse(svg_file).getroot()
        require(tree.tag == SVG + "svg" and len(tree.findall(".//" + SVG + "text")) >= 5,
                f"Incomplete SVG: {name}")
        if render_check:
            rendered = subprocess.check_output(["dot", "-Tsvg", str(files / f"{name}.dot")])
            require(rendered == svg_file.read_bytes(), f"DOT and SVG do not match: {name}")
    labels = {node.text for node in ET.parse(files / "logical.svg").findall(".//" + SVG + "text")}
    require({key for key in model if not key.startswith("ops.")} <= labels, "Logical diagram omitted contractual entities")


def evidence(historical):
    month = [r for r in rows(historical / "temporal_coverage.csv")
             if r["table"] == "orders" and r["column"] == "order_purchase_timestamp"]
    months = [r["month"] for r in month if "2017-02" <= r["month"] <= "2018-08"
              and int(r["observed_days"]) == int(r["calendar_days"])]
    require(len(months) == 19, "CO-01 not anchored in baseline")
    fanout = {r["scenario"]: r for r in rows(historical / "fanout_checks.csv")}
    for mode in ("independent_raw", "preaggregated_by_order"):
        row = fanout[mode]
        require((row["order_population"], row["items_total_cents"], row["payments_total_cents"])
                == ("98665", "1584340978", "1584628017"), "Baseline common population or conservation changed")
    reconciliation = next(r for r in rows(historical / "payment_reconciliation.csv") if r["status"] == "ALL")
    require(tuple(reconciliation[key] for key in
                  ("exact", "nonzero_within_one_cent", "outside_one_cent", "only_payments", "only_items"))
            == ("98089", "273", "303", "775", "1"), "Reconciliation evidence mismatch")
    return len(months)


def examples():
    """Synthetic edge cases for contract math only, never Olist results."""
    money = Decimal
    item_values = [money("5.10"), money("4.90")]
    payments = [money("9.50"), money("0.51")]
    toy_order = (sum(item_values), sum(payments))
    require(toy_order == (money("10.00"), money("10.01")), "Independent aggregation")
    require(sum(a for a in payments for _ in item_values) != toy_order[1], "Fan-out example failed")
    require(abs(toy_order[1] - toy_order[0]) == money(".01"), "Exact tolerance boundary")
    sample_payments = {"amount_zero": money("0.00"), "absent": None}
    require(sample_payments["amount_zero"] == 0 and sample_payments["absent"] is None, "Zero is distinct from NULL")
    approve, deliver = datetime(2020, 1, 1), datetime(2020, 1, 1, 11)
    require(deliver > approve and not deliver.date() > approve.date(), "Day and timestamp sensitivity")
    reviews = [(deliver, approve, "b", 4), (deliver, approve, "a", 5), (approve, approve, "a", 3)]
    winner = min(reviews, key=lambda r: (-r[0].timestamp(), -r[1].timestamp(), r[2]))
    require(winner[-1] == 5, "Review total ordering")
    contact = date(2020, 1, 1)
    end = contact + timedelta(days=30)
    require(contact <= contact < end and not contact <= end < end, "Lead horizon boundary")
    purchase_end = deliver + timedelta(days=30)
    cutoff = purchase_end - timedelta(seconds=1)
    require(not purchase_end <= cutoff and purchase_end <= purchase_end, "Follow-up censoring")
    votes = Counter(uf for _, uf in {("point_a", "SP"), ("point_a", "SP"), ("point_b", "RJ")})
    require(max(votes.values()) * 2 == sum(votes.values()), "Equal UF votes have no majority")
    counts = [5, 25]
    require(counts[0] < 10 and sum(counts) - counts[1] == counts[0], "Complementary disclosure test")
    review_whitespace = " \t\n "
    require(not review_whitespace.strip(), "Whitespace-only review is absent for presence flags")
    return 11


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--render-check", action="store_true", help="Check SVG byte equality with the local Graphviz version")
    args = parser.parse_args()
    historical = args.root / "reports/phase01"
    contracts = args.root / "docs/phase02/contracts"
    model, types, derived = model_checks(contracts, historical)
    kpis, questions, issues, pages, tests = references(contracts, historical, types)
    diagrams(args.root, model, args.render_check)
    months = evidence(historical)
    controlled = examples()
    print(f"PASS schema: 11 source tables, 70 original columns, {len(model)} objects, {derived} mapped derived fields")
    print(f"PASS references: {kpis} KPIs, {questions} questions, {issues} issues, {pages} pages, {tests} plan rows")
    print(f"PASS diagrams: {len(DIAGRAMS)} source/SVG pairs")
    print(f"PASS evidence and fixtures: {months} calendar candidates; {controlled} controlled checks; historical sums and buckets exact")


if __name__ == "__main__":
    main()
