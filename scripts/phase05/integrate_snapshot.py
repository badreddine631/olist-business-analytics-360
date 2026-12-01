"""Preflight a v0.5 snapshot before overlaying an existing validated v0.4 Git checkout."""

import argparse
import csv
from hashlib import sha256
import io
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

from scripts.phase03.source import SourceError, file_sha
from .verify_snapshot import MANIFEST, inspect_snapshot

DELTA = "docs/phase05/file_changes.csv"
BASELINE = "docs/phase05/PHASE04_VALIDATED_SNAPSHOT_MANIFEST.sha256"


def checkout_file(root, relative):
    path = root.joinpath(*relative.split("/"))
    if any(p.is_symlink() for p in (path, *path.parents) if p != root and p.is_relative_to(root)):
        raise SourceError(f"Symbolic link at integration path: {relative}")
    if not path.resolve().is_relative_to(root):
        raise SourceError("Integration would escape the checkout")
    return path


def plan(archive, files, checkout):
    rows = list(csv.DictReader(io.StringIO(archive.read(files[DELTA]).decode("utf-8-sig"))))
    baseline_bytes = archive.read(files[BASELINE])
    if sha256(baseline_bytes).hexdigest()!="036b671b3de0413a3ad398034a9f729530d64b177ef93c70d9dc3e7a262dea3a":
        raise SourceError("Invalid approved Phase 04 manifest")
    baseline = {name: digest for digest, name in
                (line.split("  ", 1) for line in baseline_bytes.decode("utf-8").splitlines())}
    baseline[MANIFEST] = sha256(baseline_bytes).hexdigest()
    new_hashes = {path: sha256(archive.read(info)).hexdigest() for path, info in files.items()}
    if not baseline.keys() <= new_hashes.keys():
        raise SourceError("Deletion requires a separately reviewed integration")
    expected_changes = {path for path in new_hashes if new_hashes[path] != baseline.get(path)}
    distinct_paths = set()
    actions = []
    for row in rows:
        relative, status = row["path"], row["status"]
        if status not in {"NEW","MODIFIED"} or relative not in files or relative in distinct_paths:
            raise SourceError("Invalid or repeated integration delta entry")
        distinct_paths.add(relative)
        if (status == "MODIFIED") != (relative in baseline) or row["baseline_sha256"] != baseline.get(relative,""):
            raise SourceError(f"Delta does not match archived baseline: {relative}")
        destination = checkout_file(checkout,relative)
        contents = archive.read(files[relative])
        new = sha256(contents).hexdigest()
        expected_hash=new if relative not in {MANIFEST,DELTA} else "see_verified_archive"
        if row["new_sha256"] != expected_hash:
            raise SourceError(f"Delta hash differs: {relative}")
        existing = file_sha(destination) if destination.is_file() else None
        if existing == new:
            continue
        if destination.exists() and not destination.is_file():
            raise SourceError(f"Destination is not a normal file: {relative}")
        if status=="MODIFIED" and existing!=row["baseline_sha256"] or status=="NEW" and existing is not None:
            raise SourceError(f"Local change or divergent baseline: {relative}")
        actions.append((destination,existing,contents))
    if distinct_paths != expected_changes:
        raise SourceError("Incomplete or inconsistent file delta")
    for path in baseline.keys() - distinct_paths:
        unchanged = checkout_file(checkout,path)
        if not unchanged.is_file() or file_sha(unchanged) != baseline[path]:
            raise SourceError(f"Baseline file has changed: {path}")
    return actions


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot",type=Path)
    parser.add_argument("checkout",type=Path)
    parser.add_argument("--apply",action="store_true",help="Write only paths that passed byte-for-byte preflight")
    args=parser.parse_args()
    checkout=args.checkout.resolve()
    if not (checkout/".git").exists():
        parser.error("Expected the root of an existing Git checkout")
    with ZipFile(args.snapshot) as archive:
        entries,_=inspect_snapshot(archive)
        actions=plan(archive,entries,checkout)
    if args.apply:
        for destination,prior,data in actions:
            checked=checkout_file(checkout,destination.relative_to(checkout).as_posix())
            actual=file_sha(checked) if checked.is_file() else None
            if actual!=prior:
                raise SourceError(f"File changed since preflight: {destination.relative_to(checkout)}")
            checked.parent.mkdir(parents=True,exist_ok=True)
            with NamedTemporaryFile(dir=checked.parent,delete=False) as stream:
                temporary=Path(stream.name)
                stream.write(data)
            try:
                os.replace(temporary,checked)
            finally:
                temporary.unlink(missing_ok=True)
    print(f"{'Applied' if args.apply else 'Preflight passed for'} {len(actions)} versioned file changes")


if __name__=="__main__":
    main()
