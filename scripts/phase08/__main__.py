"""Generate the Business Strategy payload, tables, and charts from audited phase artifacts."""

import argparse
from datetime import date
import csv
import json
from pathlib import Path

from src.analytics.strategy import BASELINE_SHA, RELEASE, RUBRIC_SHA, SOURCE_SHA, SourceEvidence
from src.analytics.strategy import findings, portfolio, strategy_config, unique
from src.analytics.strategy_scenarios import Action, kpi_37, scenarios

from .strategy_charts import render

CUTOFF = date(2026, 12, 3)


def write_json(path, data):
    path.write_text(json.dumps(data, default=str, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8", newline="\n")


def write_csv(path, rows):
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, default=str, ensure_ascii=False, sort_keys=True)
                             if isinstance(v, (dict, list)) else v for k, v in row.items()})


def build():
    """Return records reusable by a presentation layer and independent of plotting."""
    source = SourceEvidence()
    observations = findings(source, strategy_config("findings"))
    initiatives, sensitivities, milestones = portfolio(source, observations, strategy_config("initiatives"))
    proposed = [Action(item["id"], item["activation_day"], "proposed") for item in initiatives]
    progress = kpi_37(proposed, CUTOFF)
    observe = unique(observations, "id")
    scenario_rows = scenarios(source, observe, strategy_config("scenarios"), progress)
    evidence_links = [
        {"initiative_id": row["id"], "target_question": "M12-Q01", **link,
         "source_sha256": observe[link["id"]]["source_sha256"], "kpis": row["kpis"],
         "classification": "recommendation"}
        for row in initiatives for link in row["sources"]
    ]
    tables = {
        "findings": observations, "initiatives": initiatives,
        "priority_matrix": [{k: row[k] for k in ("id", "impact", "impact_reason", "effort", "effort_reason",
                            "uncertainty", "priority", "priority_if_gate_clears", "robust_on_grid",
                            "sensitivity_outcomes", "evidence_gate", "classification")} for row in initiatives],
        "priority_sensitivity": [{**row, "classification": "hypothetical_scenario"} for row in sensitivities],
        "roadmap": milestones, "scenarios": scenario_rows,
        "assumptions": [{k: row.get(k) for k in ("id", "kpi", "mode", "parameter", "parameter_low", "parameter_high",
                         "rationale", "owner_hypothetical", "validity", "approval", "classification")} for row in scenario_rows],
        "tracking_cards": [{k: row[k] for k in ("id", "owner_hypothetical", "activation_day", "baseline", "tracking",
                              "success", "validation_rule", "discard_rule", "state", "classification")} for row in initiatives],
        "data_needs": [{k: row[k] for k in ("id", "area", "data_required", "owner_hypothetical", "evidence_gate",
                          "risks", "classification")} for row in initiatives],
        "traceability": evidence_links,
    }
    context = {
        "analysis_version": "08.1", "release_key": RELEASE, "source_sha256": SOURCE_SHA,
        "validated_manifest_sha256": BASELINE_SHA, "prioritization_rubric_sha256": RUBRIC_SHA,
        "cutoff_kpi37": CUTOFF.isoformat(), "historical_windows_per_finding": True,
        "source_mode": "versioned baseline aggregate evidence", "warehouse_access": "none for M12",
        "classifications": ["observed_validated", "statistical_association", "business_hypothesis", "hypothetical_scenario",
                            "recommendation", "pending_approval", "actual_implementation_result", "unavailable_metric"],
        "emitted_rows": {key: len(rows) for key, rows in tables.items()},
    }
    return tables, {"kpi_37": progress, "modules": 12, "catalogue_kpis": 49, "business_questions": 32,
                    "historical_business_approval": False}, context


def run(output):
    tables, metrics, context = build()
    output.mkdir(parents=True, exist_ok=True)
    (output / "tables").mkdir(exist_ok=True)
    for name, rows in tables.items():
        write_csv(output / "tables" / f"{name}.csv", rows)
    render(output / "figures", tables["initiatives"], tables["roadmap"], tables["scenarios"])
    write_json(output / "metrics.json", metrics)
    write_json(output / "run_context.json", context)
    write_json(output / "strategy_payload.json", {**tables, "metrics": metrics, "run_context": context})
    print(f"PASS M12: {len(tables)} tables, 3 figures, 3 JSON")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args().out)
