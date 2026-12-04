"""Contract checks and controlled fixtures for Phase 08. No fixture is exported as business evidence."""

import argparse
from dataclasses import replace
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import unittest

from PIL import Image

from src.analytics.strategy import RELEASE, SourceEvidence, priority, roadmap
from src.analytics.strategy_scenarios import Action, Review, kpi_37, rate_outcome
from .__main__ import write_json

CUTOFF = date(2026, 12, 3)
APPROVAL = date(2026, 11, 1)
DUE = date(2026, 12, 1)
FUTURE = date(2026, 12, 4)


def fixture(id_="case", **changes):
    instance = Action(id_, 30, "active", "test function", "fixture", "olist_business",
                      APPROVAL, "fixture approval", DUE)
    return replace(instance, **changes)


def reviewed(**changes):
    return replace(Review(DUE, APPROVAL, DUE, "fixture baseline", "fixture evidence"), **changes)


class StrategyContract(unittest.TestCase):
    def test_TK37_two_proposals(self):
        value = kpi_37([Action("A", 30, "proposed"), Action("B", 90, "proposed")], CUTOFF)
        self.assertEqual(value["metric_id"], "KPI-37")
        self.assertEqual(value["population"], "STR")
        self.assertEqual(value["availability_contract"], "REQUIERE_DATOS_EXTERNOS")
        self.assertEqual(value["denominator"], 0)
        self.assertIsNone(value["value"])

    def test_TK37_absent(self):
        self.assertEqual(kpi_37([], CUTOFF)["state"], "unavailable")

    def test_TK37_approval_after_cut(self):
        value = kpi_37([fixture(approved_on=FUTURE, review_due_on=FUTURE)], CUTOFF)
        self.assertEqual(value["denominator"], 0)

    def test_TK37_future_due(self):
        self.assertIsNone(kpi_37([fixture(review_due_on=FUTURE)], CUTOFF)["numerator"])

    def test_TK37_incomplete_evidence(self):
        value = kpi_37([fixture(reviews=(reviewed(evidence_ref=None),))], CUTOFF)
        self.assertEqual((value["value"], value["denominator"]), (Decimal(0), 1))

    def test_TK37_incomplete_baseline(self):
        value = kpi_37([fixture(reviews=(reviewed(baseline_verified_on=None),))], CUTOFF)
        self.assertEqual(value["numerator"], 0)

    def test_TK37_verified_one_of_two(self):
        value = kpi_37([fixture("A", reviews=(reviewed(), reviewed())), fixture("B")], CUTOFF)
        self.assertEqual((value["numerator"], value["denominator"], value["value"]), (1, 2, Decimal("0.5")))

    def test_TK37_duplicate(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            kpi_37([fixture(), Action("case", 90, "proposed")], CUTOFF)

    def test_TK37_exact_cut(self):
        value = kpi_37([fixture(reviews=(reviewed(),))], DUE)
        self.assertEqual((value["value"], value["cutoff"]), (Decimal(1), DUE.isoformat()))

    def test_TK37_future_verification(self):
        value = kpi_37([fixture(reviews=(reviewed(evidence_verified_on=FUTURE),))], CUTOFF)
        self.assertEqual(value["numerator"], 0)

    def test_TK37_approval_is_not_project_owner(self):
        value = kpi_37([fixture(approval_authority="project_owner", reviews=(reviewed(),))], CUTOFF)
        self.assertIsNone(value["value"])

    def test_TK37_hypothetical_excluded(self):
        self.assertEqual(kpi_37([fixture(reviews=(reviewed(kind="hypothetical"),))], CUTOFF)["numerator"], 0)

    def test_TK37_withdrawal_as_of(self):
        sample = [fixture(state="withdrawn", withdrawn_on=CUTOFF, reviews=(reviewed(),))]
        self.assertEqual(kpi_37(sample, DUE, state="active")["value"], Decimal(1))
        self.assertIsNone(kpi_37(sample, CUTOFF)["value"])

    def test_TK37_completion_as_of(self):
        sample = [fixture(state="completed", completed_on=FUTURE, reviews=(reviewed(),))]
        self.assertEqual(kpi_37(sample, CUTOFF, state="active")["denominator"], 1)
        self.assertIsNone(kpi_37(sample, CUTOFF, state="completed")["value"])
        self.assertEqual(kpi_37(sample, FUTURE, state="completed")["denominator"], 1)

    def test_TK37_filters_and_zero_denominator(self):
        value = kpi_37([fixture()], CUTOFF, horizon=90, state="active")
        self.assertEqual(value["applied_filters"], {"horizon": 90, "state": "active"})
        self.assertEqual(value["denominator"], 0)
        self.assertIsNone(value["value"])

    def test_rate_bounds(self):
        for inputs in ((5, 0, "relative", 0), (3, 10, "percentage_points", 80),
                       (3, 10, "percentage_points", -40), (3, 10, "relative", "-1.01"),
                       (3, 10, "BRL", "0.1"), (3, 10, "relative", "NaN")):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                rate_outcome(*inputs)

    def test_rate_base_missing_or_actual_zero(self):
        self.assertIsNone(rate_outcome(None, None, "relative", 0))
        self.assertEqual(rate_outcome(0, 7, "relative", 0), (0, Decimal(0), Decimal(0)))

    def test_rate_types_and_rounding(self):
        self.assertEqual(rate_outcome(2, 10, "percentage_points", 5)[:2], (3, Decimal("0.3")))
        self.assertEqual(rate_outcome(2, 10, "relative", "0.05")[:2], (2, Decimal("0.2")))
        self.assertEqual(rate_outcome(10, 10, "relative", 0)[:2], (10, Decimal(1)))

    def test_rubric_bounds_and_gate(self):
        with self.assertRaises(ValueError):
            priority(True, 2, None)
        with self.assertRaises(ValueError):
            priority(2, 4, None)
        self.assertEqual(priority(3, 1, None), "quick_action")
        self.assertEqual(priority(3, 1, "verified data needed"), "evidence_conditioned")

    def test_roadmap_rejects_late_dependency(self):
        bad = [{"id":"STR-00", "owner_hypothetical":"fixture", "evidence_gate":None, "roadmap":[
            {"day":30, "prerequisites":["STR-00@180"]}, {"day":90, "prerequisites":[]},
            {"day":180, "prerequisites":[]}]}]
        with self.assertRaisesRegex(ValueError, "non-prior"):
            roadmap(bad)


class PublicationContract(unittest.TestCase):
    evidence = None

    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((cls.evidence / "strategy_payload.json").read_bytes())

    def test_M12_requires_all_modules(self):
        self.assertEqual({row["module"] for row in self.data["findings"]}, {f"M{n:02d}" for n in range(1,12)})
        self.assertEqual(self.data["run_context"]["release_key"], RELEASE)

    def test_M12_published_ids_and_references(self):
        data = self.data
        links = data["traceability"]
        for field in ("findings","initiatives","scenarios","roadmap"):
            self.assertEqual(len(data[field]), len({r["id"] for r in data[field]}))
        findings = {row["id"]:row for row in data["findings"]}
        self.assertEqual(len(links), sum(len(row["findings"]) for row in data["initiatives"]))
        for link in links:
            self.assertEqual(link["source"], findings[link["id"]]["source"])
            self.assertEqual(link["source_sha256"], findings[link["id"]]["source_sha256"])

    def test_M12_no_implementation_claim(self):
        self.assertTrue(all(r["state"] == "proposal_only" and r["classification"] == "pending_approval"
                            for r in self.data["initiatives"]))
        self.assertFalse(self.data["metrics"]["historical_business_approval"])
        self.assertIsNone(self.data["metrics"]["kpi_37"]["value"])

    def test_M12_fixed_rates_and_approved_freight_only(self):
        data = self.data["scenarios"]
        approved = [s for s in data if s["approval"] == "owner_approved_D61"]
        self.assertEqual({x["kpi"] for x in approved}, {"KPI-02"})
        self.assertEqual({x["parameter"] for x in approved}, {"0.98", "0.95", "0.90"})
        for kpi in ("KPI-05","KPI-07","KPI-30"):
            rows = [r for r in data if r["kpi"] == kpi]
            self.assertEqual(len({(r["denominator"], r["cohort"], r["period"], r["baseline_n"]) for r in rows}),1)
            ref, = (r for r in rows if r["approval"] == "identity_control")
            self.assertEqual((ref["baseline_n"], ref["baseline_value"]), (ref["simulated_n"], ref["simulated_value"]))
            for row in rows:
                self.assertGreaterEqual(row["simulated_n"], 0)
                self.assertLessEqual(row["simulated_n"], row["denominator"])

    def test_M12_roadmap_published_dependency_order(self):
        days = {step["id"]:step["day"] for step in self.data["roadmap"]}
        self.assertEqual(len(days), len(self.data["initiatives"])*3)
        self.assertTrue(all(days[key] < step["day"] for step in self.data["roadmap"] for key in step["dependencies"]))

    def test_M12_figures_and_output_inventory(self):
        expected = {"m12_prioridades.png","m12_roadmap.png","m12_escenarios.png"}
        files = {path.name for path in (self.evidence / "figures").glob("*.png")}
        self.assertEqual(files, expected)
        for name in sorted(files):
            with Image.open(self.evidence / "figures" / name) as f:
                self.assertGreater(f.width, 1200)
                f.load()

    def test_M12_historic_hash_rejection(self):
        with self.assertRaisesRegex(ValueError, "Evidence differs"):
            SourceEvidence().text("docs/phase08/WORK_EXECUTION_08.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    PublicationContract.evidence = args.evidence
    suite = unittest.defaultTestLoader.loadTestsFromModule(__import__("__main__"))
    cases = [case.id().split(".")[-1] for group in suite for case in group]
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    errors = {case.id().split(".")[-1] for case, _ in [*result.errors, *result.failures]}
    report = {"status": "PASS" if result.wasSuccessful() else "FAIL", "total": result.testsRun,
              "tests": [{"id": name, "status": "FAIL" if name in errors else "PASS"} for name in cases]}
    write_json(args.out, report)
    raise SystemExit(not result.wasSuccessful())
