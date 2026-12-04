"""Extend the Phase 07 historical regression without changing prior evidence or D59."""

import argparse
from collections import Counter
import json
from pathlib import Path

from scripts.phase04.reproduce import compare
from scripts.phase07.historical import review
from src.analytics.strategy import ROOT
from .__main__ import write_json


def verify(directory):
    historic = review(directory)
    prior = directory / "p07"
    matches = compare(ROOT / "reports" / "phase07", prior)
    tests = json.loads((prior / "contract_tests.json").read_text(encoding="utf-8-sig"))
    checks = Counter(result["status"] for result in tests["tests"])
    progress = dict(phase="07", controls_passed=checks["PASS"], controls_total=len(tests["tests"]),
                    outputs=dict(Counter(row["result"] for row in matches["files"])),
                    different=[row for row in matches["files"] if row["result"] == "different"],
                    strict_current=matches["status"])
    counts = Counter(historic["reproduced"])
    counts.update(progress["outputs"])
    compromise = historic["status"] == "PASS" and matches["status"] == "PASS" and len(matches["files"]) == 27
    pass_count = historic["controls_passed"] + progress["controls_passed"]
    status = "PASS" if compromise and sum(counts.values()) == 118 and pass_count == 98 else "FAIL"
    return dict(status=status, controls_passed=pass_count, reproduced=dict(counts),
                owner_historical_strict_D59=historic["owner_historical_strict_D59"],
                runs=[*historic["runs"], progress])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    evidence = verify(args.directory)
    write_json(args.out, evidence)
    print(evidence["status"], evidence["controls_passed"], sum(evidence["reproduced"].values()))
    raise SystemExit(evidence["status"] != "PASS")


if __name__ == "__main__":
    main()
