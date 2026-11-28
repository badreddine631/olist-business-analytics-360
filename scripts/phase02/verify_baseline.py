"""Verify Phase 01 snapshot and original ZIP without extracting any input files."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

PREFIX = "olist-business-analytics-360/"
BASELINE_SHA = "77e9702557657227f9c1cedfe5e534306f5affd24268758cd348e6ce2330bf7b"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(snapshot, original, master=None):
    archive_digest = digest(snapshot.read_bytes())
    require(archive_digest == BASELINE_SHA, "Phase 01 snapshot hash differs from the approved ZIP")
    with ZipFile(snapshot) as archive:
        require(all(m.orig_filename == m.filename and "\\" not in m.orig_filename for m in archive.infolist()), "Unsafe ZIP member name")
        require(archive.testzip() is None, "Phase 01 snapshot CRC failure")
        members = {member.filename for member in archive.infolist() if not member.is_dir()}
        source_text = archive.read(PREFIX + "SNAPSHOT_MANIFEST.sha256").decode("utf-8")
        items = dict(line.split("  ", 1)[::-1] for line in source_text.splitlines())
        require(members == {PREFIX + name for name in items} | {PREFIX + "SNAPSHOT_MANIFEST.sha256"},
                "Phase 01 inventory differs from manifest")
        for path, sha in items.items():
            require(digest(archive.read(PREFIX + path)) == sha, f"Changed Phase 01 snapshot member: {path}")
        master_digest = digest(archive.read(PREFIX + "PROJECT_MASTER.md"))
        if master:
            require(master_digest == digest(master.read_bytes()), "PROJECT_MASTER.md changed")
        metadata = archive.read(PREFIX + "reports/phase01/source_manifest.csv").decode("utf-8-sig")
        expected = list(csv.DictReader(io.StringIO(metadata)))
        comment = archive.comment.decode().strip()

    raw_digest = digest(original.read_bytes())
    changes = []
    with ZipFile(original) as archive:
        require(all(m.orig_filename == m.filename and "\\" not in m.orig_filename for m in archive.infolist()), "Unsafe ZIP member name")
        require(archive.testzip() is None, "Original ZIP CRC failure")
        actual = {member.filename: member for member in archive.infolist() if not member.is_dir()}
        require(len(actual) == sum(not member.is_dir() for member in archive.infolist()),
                "Duplicate filenames in original ZIP")
        expected_names = {row["path"] for row in expected[1:]}
        for extra in sorted(actual.keys() - expected_names):
            changes.append(dict(path=extra, kind="dataset" if extra.lower().endswith(".csv") else "extra",
                                status="unexpected", actual_sha256=digest(archive.read(extra))))
        for row in expected[1:]:
            path = row["path"]
            if path not in actual:
                changes.append(dict(path=path, kind=row["kind"], status="missing", expected_sha256=row["sha256"]))
                continue
            actual_sha = digest(archive.read(path))
            if actual_sha != row["sha256"] or actual[path].file_size != int(row["bytes"]):
                changes.append(dict(path=path, kind=row["kind"], status="modified",
                                    expected_sha256=row["sha256"], actual_sha256=actual_sha,
                                    expected_bytes=int(row["bytes"]), actual_bytes=actual[path].file_size))
    document_review = raw_digest != expected[0]["sha256"] and not any(row["kind"] == "dataset" for row in changes)
    return dict(
        snapshot_sha256=archive_digest, snapshot_crc="PASS", snapshot_local_commit=comment,
        snapshot_files=len(members), manifest_verified=len(items), master_sha256=master_digest,
        master_unchanged=True if master else None, original_sha256=raw_digest,
        expected_original_sha256=expected[0]["sha256"], raw_crc="PASS", raw_member_checks=len(expected)-1,
        raw_csv=sum(row["kind"] == "dataset" for row in expected[1:]),
        raw_pdf=sum(row["path"].lower().endswith(".pdf") for row in expected[1:]),
        raw_differences=changes, block_changed_csv=any(row["kind"] == "dataset" for row in changes),
        documentary_review_required=document_review,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--master", type=Path)
    args = parser.parse_args()
    result = verify(args.snapshot, args.raw, args.master)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result["block_changed_csv"] else 3 if result["documentary_review_required"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
