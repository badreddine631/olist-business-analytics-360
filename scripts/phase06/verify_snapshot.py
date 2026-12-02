"""Verify versioned Phase 06 ZIP paths, CRC, inventory and SHA-256."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile

from scripts.phase03.source import SourceError, checked_members, file_sha

PREFIX = "olist-business-analytics-360/"
MANIFEST = "SNAPSHOT_MANIFEST.sha256"
CSV_SCOPES = ("reports/phase01/", "reports/phase03/", "reports/phase04/", "reports/phase05/", "reports/phase06/", "docs/phase02/contracts/")
FORBIDDEN = {".git",".env",".env.local",".venv",".audit","data","upload",".secrets","backups",
             "exports","__pycache__",".pgdata","postgres-data","build"}
REQUIRED = {
    ".env.example", "Dockerfile", "compose.yaml", "PROJECT_MASTER.md", "HANDOFF.md",
    "database/migrations/001_tables.sql", "docs/phase03/WORK_EXECUTION_03.md",
    "docs/phase03/PHASE02_VALIDATED_SNAPSHOT_MANIFEST.sha256", "docs/phase03/file_changes.csv",
    "reports/phase03/technical_implementation.md", "reports/phase03/test_report.md",
    "reports/phase03/learning_guide.md", "tests/test_phase02_zip.py",
    "config/phase04.json", "requirements-phase04.txt", "src/analytics/service.py",
    "docs/phase04/WORK_EXECUTION_04.md", "docs/phase04/file_changes.csv",
    "docs/phase04/PHASE03_VALIDATED_SNAPSHOT_MANIFEST.sha256", "docs/phase04/INTEGRATION.md",
    "reports/phase04/test_report.md", "reports/phase04/learning_guide.md",
    "reports/phase04/technical_analysis.md", "reports/phase04/executive_report.md",
    "reports/phase04/findings.csv", "reports/phase04/contract_tests.json",
    "reports/phase04/release_invariance.json", "reports/phase04/reproducibility.json",
    "reports/phase04/windows_independent_validation.md",
    "docs/phase05/PHASE04_VALIDATED_SNAPSHOT_MANIFEST.sha256","docs/phase05/WORK_EXECUTION_05.md",
    "docs/phase05/WORK_EXECUTION_05_06.md","docs/phase05/file_changes.csv",
    "reports/phase05/contract_tests.json","reports/phase05/acceptance.json",
    "reports/phase05/reproducibility.json","reports/phase05/crosscheck.json",
    "reports/phase05/integration_checks.txt","src/analytics/phase05.py",
    "docs/phase06/WORK_EXECUTION_06.md","docs/phase06/brazil_states.geojson",
    "docs/phase06/PHASE05_FROZEN_SNAPSHOT_MANIFEST.sha256","docs/phase06/file_changes.csv",
    "reports/phase06/acceptance.json","reports/phase06/reproducibility.json",
    "reports/phase06/phase05_frozen_gate.json","reports/phase06/integration_checks.txt",
    "reports/phase06/crosscheck.json","reports/phase06/contract_tests.json","src/analytics/phase06.py",
}


def inspect_snapshot(archive):
    entries = checked_members(archive, max_member=10 * 1024**2, max_expanded=40 * 1024**2, max_entries=430)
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
        if lowered.endswith(".csv") and not (lowered.startswith(CSV_SCOPES) or lowered in {"docs/phase03/file_changes.csv","docs/phase04/file_changes.csv","docs/phase05/file_changes.csv","docs/phase05/review_template.csv","docs/phase06/file_changes.csv"}):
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
    for line in archive.read(paths[MANIFEST]).decode("utf-8").splitlines():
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
