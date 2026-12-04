"""Verify versioned Phase 08 ZIP paths, CRC, inventory and SHA-256."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile

from scripts.phase03.source import SourceError, checked_members, file_sha

from scripts.phase07.verify_snapshot import (
    CSV_SCOPES as PRIOR_CSV, FORBIDDEN, MANIFEST, MAX_EXPANDED, MAX_MEMBER, PREFIX,
    REQUIRED as PRIOR_REQUIRED,
)

MAX_ENTRIES = 620
CSV_SCOPES = (*PRIOR_CSV, "reports/phase08/tables/")
APPROVED_CSV = {
    "docs/phase03/file_changes.csv", "docs/phase04/file_changes.csv", "docs/phase05/file_changes.csv",
    "docs/phase05/review_template.csv", "docs/phase06/file_changes.csv", "docs/phase07/file_changes.csv",
    "reports/phase07/findings.csv", "docs/phase08/file_changes.csv",
}
REQUIRED = PRIOR_REQUIRED | {
    "docs/phase08/WORK_EXECUTION_08.md", "docs/phase08/PRIORITIZATION_RUBRIC.md",
    "docs/phase08/PHASE07_VALIDATED_SNAPSHOT_MANIFEST.sha256", "docs/phase08/file_changes.csv",
    "docs/phase08/LOCAL_RUN.md", "docs/phase08/INTEGRATION.md", "docs/phase08/TRACEABILITY.md",
    "config/phase08_findings.json", "config/phase08_initiatives.json", "config/phase08_scenarios.json",
    "src/analytics/strategy.py", "src/analytics/strategy_scenarios.py",
    "scripts/phase08/verify_outputs.py", "scripts/phase08/test_contracts.py",
    "scripts/phase08/verify_snapshot.py", "scripts/phase08/integrate_snapshot.py", "scripts/phase08/test_snapshot.py",
    "reports/phase08/strategy_payload.json", "reports/phase08/metrics.json", "reports/phase08/run_context.json",
    "reports/phase08/acceptance.json", "reports/phase08/diagnostic.md",
    "reports/phase08/executive_report.md", "reports/phase08/technical_analysis.md",
    "reports/phase08/test_report.md", "reports/phase08/learning_guide.md",
    "reports/phase08/integration_checks.txt", "reports/phase08/contract_tests.json",
    "reports/phase08/crosscheck.json", "reports/phase08/release_invariance.json",
    "reports/phase08/reproducibility.json", "reports/phase08/historical_reproduction.json",
} | {"reports/phase07/windows_" + name for name in (
    "independent_validation.md", "contract_tests.json", "crosscheck.json", "reproducibility.json",
    "cross_platform_reproducibility.json", "historical_reproduction.json", "release_invariance.json",
)}



def inspect_snapshot(archive):
    entries = checked_members(archive, max_member=MAX_MEMBER, max_expanded=MAX_EXPANDED, max_entries=MAX_ENTRIES)
    paths = {}
    for entry in entries:
        name = entry.filename
        if not name.startswith(PREFIX):
            raise SourceError("Invalid snapshot root")
        relative = name.removeprefix(PREFIX)
        if any(part.casefold() in FORBIDDEN for part in relative.split("/")):
            raise SourceError(f"Unexpected snapshot content: {relative}")
        if entry.is_dir():
            continue
        lowered = relative.lower()
        if lowered.endswith((".zip",".dump",".backup",".db",".parquet",".pyc",".key",".pem")):
            raise SourceError("Input, secret or private artifact in snapshot")
        if lowered.endswith(".csv") and not (lowered.startswith(CSV_SCOPES) or lowered in APPROVED_CSV):
            raise SourceError("CSV outside approved evidence/contract directories")
        if lowered.endswith(".csv") and "olist_" in Path(lowered).name:
            raise SourceError("Raw-looking Olist CSV")
        if lowered.endswith(".pdf") and relative!="reports/phase01/business_research.pdf":
            raise SourceError("Unexpected PDF")
        if Path(lowered).name.startswith(".env") and relative!=".env.example":
            raise SourceError("Private environment file")
        paths[relative] = entry
    if not REQUIRED <= paths.keys() or MANIFEST not in paths:
        raise SourceError("Missing mandatory versioned files")
    if archive.testzip() is not None:
        raise SourceError("Snapshot CRC failed")
    manifest = {}
    for line in archive.read(paths[MANIFEST]).decode("utf-8-sig").splitlines():
        digest, delimiter, rel = line.partition("  ")
        if not delimiter or not re.fullmatch("[0-9a-f]{64}",digest) or rel in manifest:
            raise SourceError("Malformed snapshot manifest")
        manifest[rel] = digest
    if manifest.keys() != paths.keys() - {MANIFEST}:
        raise SourceError("File inventory differs from snapshot manifest")
    for rel,digest in manifest.items():
        if sha256(archive.read(paths[rel])).hexdigest()!=digest:
            raise SourceError(f"Snapshot member mismatches: {rel}")
    return paths, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    with ZipFile(args.snapshot) as archive:
        paths, _ = inspect_snapshot(archive)
    print(f"PASS: {len(paths)} files, CRC, paths, exact SHA-256 manifest")
    print(f"SHA-256: {file_sha(args.snapshot)}")


if __name__=="__main__":
    main()
