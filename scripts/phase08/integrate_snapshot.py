"""Integrate Phase 08 on exact or partly applied v0.7_VALIDATED bytes."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
from zipfile import ZipFile

from scripts.phase03.source import SourceError
from scripts.phase07.integrate_snapshot import apply, git, index_hashes, index_inventory, plan, read_delta
from src.analytics.strategy import BASELINE, BASELINE_SHA
from .verify_snapshot import MANIFEST, inspect_snapshot

DELTA = "docs/phase08/file_changes.csv"


def load_delta(archive, files, manifest):
    baseline_bytes = archive.read(files[BASELINE])
    if sha256(baseline_bytes).hexdigest() != BASELINE_SHA:
        raise SourceError("Invalid v0.7_VALIDATED manifest")
    baseline = {name: digest for digest, name in (
        line.split("  ", 1) for line in baseline_bytes.decode("utf-8-sig").splitlines()
    )}
    baseline[MANIFEST] = BASELINE_SHA
    candidate = dict(manifest, **{MANIFEST: sha256(archive.read(files[MANIFEST])).hexdigest()})
    if not baseline.keys() <= candidate.keys():
        raise SourceError("Deletion requires separate review")
    changes = {path for path, digest in candidate.items() if digest != baseline.get(path)}
    rows = read_delta(archive.read(files[DELTA]))
    documented = set()
    for row in rows:
        path = row["path"]
        if path not in changes or path in documented:
            raise SourceError(f"Unexpected or repeated delta path: {path}")
        documented.add(path)
        status = "MODIFIED" if path in baseline else "NEW"
        new = "see_verified_archive" if path in {MANIFEST, DELTA} else candidate[path]
        if (row["status"], row["baseline_sha256"], row["new_sha256"]) != (status, baseline.get(path, ""), new):
            raise SourceError(f"Delta does not match verified manifests: {path}")
    if documented != changes:
        raise SourceError("Incomplete delta")
    return baseline, candidate, changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("checkout", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight", action="store_true", help="Inspect without writing (default)")
    mode.add_argument("--apply", action="store_true", help="Preflight all paths before writing")
    mode.add_argument("--check-index", action="store_true", help="Compare candidate hashes against staged Git blobs")
    args = parser.parse_args()
    root = args.checkout.resolve()
    try:
        if Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel").rstrip(b"\r\n"))).resolve() != root:
            raise SourceError("Pass the root of the Git checkout")
        inventory = index_inventory(root)
        with ZipFile(args.snapshot) as archive:
            files, manifest = inspect_snapshot(archive)
            baseline, candidate, changes = load_delta(archive, files, manifest)
            if args.check_index:
                if index_hashes(root, inventory, candidate) != candidate or inventory.keys() != candidate.keys():
                    raise SourceError("Git index inventory or SHA-256 differs from candidate")
                print(f"PASS: {len(candidate)} Git index blobs")
                return
            actions = plan(archive, files, root, inventory, baseline, candidate, changes)
        if args.apply:
            apply(root, actions)
        print(f"PASS: {'applied' if args.apply else 'preflight'} {len(actions)} pending file changes")
    except (OSError, SourceError) as error:
        parser.exit(1, f"FAIL: {error}\n")


if __name__ == "__main__":
    main()
