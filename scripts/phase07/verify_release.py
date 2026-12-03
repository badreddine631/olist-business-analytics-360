"""Check historical and before/after PostgreSQL Phase 03 verifier reports."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from src.analytics.contracts import ROOT


def read_evidence(path):
    data = path.read_bytes()
    return json.loads(data.decode("utf-8-sig")), sha256(data).hexdigest()


def semantic_version(evidence):
    return evidence.get("version", "").partition(" ")[0]


def comparable(evidence):
    normalized = {key: value for key, value in evidence.items() if key != "run_id"}
    normalized["version"] = semantic_version(evidence)
    return normalized


def review(before, after, official):
    evidence_before, sha_before = read_evidence(before)
    evidence_after, sha_after = read_evidence(after)
    expected, sha_expected = read_evidence(official)
    unchanged = evidence_before == evidence_after
    same_release = comparable(evidence_before) == comparable(evidence_after) == comparable(expected)
    fingerprints = evidence_after.get("fingerprint", {})
    version = semantic_version(evidence_after)
    ok = unchanged and same_release and len(fingerprints) == 37 and version == "17.12"
    return {
        "status": "PASS" if ok else "FAIL",
        "postgresql_version": version,
        "postgresql_build": evidence_after.get("version"),
        "historical_postgresql_build": expected.get("version"),
        "source_sha256": evidence_after.get("archive_sha256"),
        "fingerprints_matched": len(fingerprints) if same_release else None,
        "fingerprints": fingerprints,
        "historical_equivalence_except_installation_run_id_and_build_suffix": same_release,
        "phase07_before_after_including_run_id": unchanged,
        "economics": evidence_after.get("economics") or evidence_after.get("money"),
        "rules_version": evidence_after.get("rules_version") or evidence_after.get("rule_version"),
        "release_key": evidence_after.get("release_key"),
        "verification_report_sha256": {"before": sha_before, "after": sha_after, "historical": sha_expected},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        evidence = review(args.before, args.after, ROOT / "reports/phase03/release_verification.json")
    except (OSError, ValueError) as error:
        parser.exit(1, f"FAIL: could not read verification reports: {error}\n")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(evidence["status"])
    raise SystemExit(evidence["status"] != "PASS")


if __name__ == "__main__":
    main()
