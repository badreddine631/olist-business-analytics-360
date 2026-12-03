"""Verify and apply Phase 07 to an exact or partially applied v0.6_VALIDATED checkout."""

import argparse
import csv
from hashlib import sha256
import io
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

from scripts.phase03.source import SourceError, file_sha
from .verify_snapshot import MANIFEST, inspect_snapshot

DELTA = "docs/phase07/file_changes.csv"
BASELINE = "docs/phase07/PHASE06_VALIDATED_SNAPSHOT_MANIFEST.sha256"
BASELINE_MANIFEST_SHA = "d8de8c05a7a8aa716bdcabf1656b4af09a34aa6f9ffb982c8a05ca2bf7899598"


def git(root, *args, data=None):
    process = subprocess.run(
        ["git", "-C", str(root), *args], input=data, capture_output=True, check=False,
    )
    if process.returncode:
        raise SourceError(f"Git failed ({args[0]}): {process.stderr.decode(errors='replace').strip()}")
    return process.stdout


def checkout_file(root, relative):
    path = root.joinpath(*relative.split("/"))
    for entry in (path, *path.parents):
        if entry == root:
            break
        if entry.is_symlink() or entry.is_junction():
            raise SourceError(f"Symbolic link or junction at integration path: {relative}")
        if entry != path and entry.exists() and not entry.is_dir():
            raise SourceError(f"Integration ancestor is not a directory: {relative}")
    if not path.resolve().is_relative_to(root):
        raise SourceError("Integration would escape the checkout")
    return path


def index_inventory(root):
    inventory = {}
    for record in git(root, "ls-files", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        attributes, path = record.split(b"\t", 1)
        mode, oid, stage = attributes.split()
        name = path.decode("utf-8")
        if stage != b"0":
            raise SourceError(f"Unmerged Git index path: {name}")
        inventory[name] = (mode, oid)
    return inventory


def index_hashes(root, inventory, paths):
    entries = {name: inventory[name] for name in paths if name in inventory}
    if any(mode not in {b"100644", b"100755"} for mode, _ in entries.values()):
        raise SourceError("Non-regular Git index member")
    oids = list(dict.fromkeys(oid for _, oid in entries.values()))
    if not oids:
        return {}
    raw = io.BytesIO(git(root, "cat-file", "--batch", data=b"\n".join(oids) + b"\n"))
    hashes = {}
    for expected in oids:
        oid, kind, size = raw.readline().split()
        if oid != expected or kind != b"blob":
            raise SourceError("Unexpected Git index blob")
        contents = raw.read(int(size))
        if raw.read(1) != b"\n":
            raise SourceError("Malformed Git blob stream")
        hashes[oid] = sha256(contents).hexdigest()
    return {name: hashes[oid] for name, (_, oid) in entries.items()}


def read_delta(contents):
    return list(csv.DictReader(io.StringIO(contents.decode("utf-8-sig"), newline="")))


def load_delta(archive, files, manifest):
    baseline_bytes = archive.read(files[BASELINE])
    if sha256(baseline_bytes).hexdigest() != BASELINE_MANIFEST_SHA:
        raise SourceError("Invalid v0.6_VALIDATED manifest")
    baseline = {name: digest for digest, name in (
        line.split("  ", 1) for line in baseline_bytes.decode("utf-8-sig").splitlines()
    )}
    baseline[MANIFEST] = BASELINE_MANIFEST_SHA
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


def plan(archive, files, checkout, inventory, baseline, candidate, changes):
    actions = []
    indexed = index_hashes(checkout, inventory, candidate)
    for path in sorted(candidate):
        prior, new = baseline.get(path), candidate[path]
        destination = checkout_file(checkout, path)
        if destination.exists() and not destination.is_file():
            raise SourceError(f"Destination is not a normal file: {path}")
        existing = file_sha(destination) if destination.is_file() else None
        if indexed.get(path) not in {prior, new} or existing not in {prior, new}:
            raise SourceError(f"Local change or divergent baseline: {path}")
        if path in changes and existing != new:
            if indexed.get(path) == new and indexed.get(path) != prior:
                raise SourceError(f"Unstaged local change against staged candidate: {path}")
            actions.append((path, existing, archive.read(files[path])))
    aliases = {path.casefold(): path for path in candidate}
    for path in inventory.keys() - candidate.keys():
        if path.casefold() in aliases:
            raise SourceError(f"Case-colliding tracked path: {path}")
    return actions


def apply(root, actions):
    for relative, prior, data in actions:
        destination = checkout_file(root, relative)
        actual = file_sha(destination) if destination.is_file() else None
        if actual != prior:
            raise SourceError(f"File changed since preflight: {relative}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(data)
            os.replace(temporary, destination)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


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
