"""Audit a Phase 08 ZIP and test integration in an isolated Git index."""

import argparse
from io import BytesIO
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.phase03.source import SourceError, file_sha
from scripts.phase07.verify_snapshot import inspect_snapshot as inspect_baseline
from scripts.phase07.integrate_snapshot import apply, git, index_hashes, index_inventory, plan, read_delta
from .integrate_snapshot import DELTA, load_delta
from .verify_snapshot import (
    MAX_ENTRIES, MAX_EXPANDED, MAX_MEMBER, PREFIX, inspect_snapshot,
)

BASELINE_SHA = "c2024ff71367535196b7bb6fc23cd0e906844c54278a076921f8fb9c3dfc95fc"


def require(condition, label):
    if not condition:
        raise AssertionError(label)
    print(f"PASS {label}")


def rejects(action, fragment, label):
    try:
        action()
    except SourceError as error:
        require(fragment in str(error), label)
        return
    raise AssertionError(f"Expected rejection: {label}")


def mutate_archive(entries):
    stream = BytesIO()
    with ZipFile(stream, "w", ZIP_DEFLATED) as archive:
        for name, body in entries:
            archive.writestr(name, body)
    stream.seek(0)
    with ZipFile(stream) as archive:
        inspect_snapshot(archive)


def test_guards():
    regular = b"x"
    rejects(lambda: mutate_archive([
        (f"{PREFIX}{i:03}.txt", regular) for i in range(MAX_ENTRIES + 1)
    ]), "Too many archive entries", "entry-count limit")
    rejects(lambda: mutate_archive([(f"{PREFIX}huge.txt", b"\0" * (MAX_MEMBER + 1))]),
            "member size limit", "individual expanded size limit")
    rejects(lambda: mutate_archive([
        (f"{PREFIX}{i}.txt", b"\0" * MAX_MEMBER) for i in range(MAX_EXPANDED // MAX_MEMBER + 1)
    ]), "expanded size limit", "aggregate expanded size limit")
    rejects(lambda: mutate_archive([(f"{PREFIX}../escape.txt", regular)]),
            "Unsafe", "ZIP directory traversal")
    rejects(lambda: mutate_archive([(f"{PREFIX}Folder/a.txt", regular), (f"{PREFIX}folder/B.txt", regular)]),
            "Case-colliding", "ZIP case collision")
    rejects(lambda: mutate_archive([(f"{PREFIX}COM1.txt", regular)]),
            "Unsafe", "ZIP Windows reserved device")
    link = ZipInfo(f"{PREFIX}link")
    link.create_system = 3
    link.external_attr = (stat.S_IFLNK | 0o777) << 16
    rejects(lambda: mutate_archive([(link, b"elsewhere")]), "Special", "ZIP symbolic link")
    rejects(lambda: mutate_archive([(f"{PREFIX}.secrets/token.txt", regular)]),
            "Unexpected snapshot content", "ZIP local secret rules")
    rejects(lambda: mutate_archive([(f"{PREFIX}dataset.csv", regular)]),
            "CSV outside", "ZIP raw dataset rule")


def test_integration(archive, reference, checkout):
    files, manifest = inspect_snapshot(archive)
    prior_files, prior_manifest = inspect_baseline(reference)
    reference.extractall(checkout.parent)
    for name in prior_files:
        extracted = checkout / name
        if not extracted.is_file():
            raise AssertionError(f"Missing baseline file: {name}")
    baseline, candidate, changes = load_delta(archive, files, manifest)
    require(baseline.keys() == prior_files.keys() and all(
        baseline[name] == digest for name, digest in prior_manifest.items()), "baseline inventory and hash identity")
    git(checkout, "init", "--quiet")
    git(checkout, "config", "core.autocrlf", "true")
    git(checkout, "add", "-A")
    initial = index_inventory(checkout)
    require(index_hashes(checkout, initial, baseline) == baseline and initial.keys() == baseline.keys(),
            "official baseline staged with core.autocrlf=true")
    pending = plan(archive, files, checkout, initial, baseline, candidate, changes)
    require(len(pending) == len(changes), f"preflight exact baseline ({len(changes)} changes)")
    credential = checkout / ".env"
    credential.write_bytes(b"TEST_ONLY=preserve\n")
    modified = checkout / "README.md"
    original = modified.read_bytes()
    modified.write_bytes(original + b"\nOwner working change\n")
    rejects(lambda: plan(archive, files, checkout, initial, baseline, candidate, changes),
            "Local change", "preflight detects unstaged conflict")
    git(checkout, "add", "README.md")
    modified.write_bytes(original)
    rejects(lambda: plan(archive, files, checkout, index_inventory(checkout), baseline, candidate, changes),
            "Local change", "preflight detects staged-only conflict")
    git(checkout, "add", "README.md")
    untouched = checkout / "PROJECT_MASTER.md"
    master = untouched.read_bytes()
    untouched.write_bytes(master.replace(b"\n", b"\r\n"))
    rejects(lambda: plan(archive, files, checkout, initial, baseline, candidate, changes),
            "Local change", "preflight detects byte change in preserved file")
    untouched.write_bytes(master)
    apply(checkout, pending)
    require(credential.read_bytes() == b"TEST_ONLY=preserve\n", "ignored local credential preserved")
    require(not plan(archive, files, checkout, initial, baseline, candidate, changes), "apply is idempotent")
    require(all(file_sha(checkout / name) == digest for name, digest in candidate.items()), "applied working tree hashes")
    git(checkout, "add", "-A")
    indexed = index_inventory(checkout)
    require(indexed.keys() == candidate.keys() and index_hashes(checkout, indexed, candidate) == candidate,
            "all Git index blobs match candidate SHA-256")
    tree = git(checkout, "write-tree").decode().strip()
    exported = git(checkout, "archive", "--format=zip", f"--prefix={PREFIX}", tree)
    with ZipFile(BytesIO(exported)) as git_zip:
        exported_files, exported_manifest = inspect_snapshot(git_zip)
        directories = sum(info.is_dir() for info in git_zip.infolist())
        require(exported_files.keys() == files.keys() and exported_manifest == manifest and directories > 0,
                f"Git export with directory entries ({directories} directories, {len(git_zip.infolist())} entries)")
    require(not any(member.is_dir() for member in archive.infolist()), "candidate has no redundant directory entries")
    raw_delta = archive.read(files[DELTA]).decode("utf-8-sig")
    lf = "\n".join(raw_delta.splitlines()) + "\n"
    crlf = lf.replace("\n", "\r\n").encode("utf-8-sig")
    require(read_delta(crlf) == read_delta(lf.encode("utf-8")) and len(read_delta(crlf)) == len(changes),
            "complete delta parses with UTF-8 BOM and CRLF or bare UTF-8 and LF")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    require(file_sha(args.baseline) == BASELINE_SHA, "official baseline external SHA-256")
    with ZipFile(args.baseline) as archive:
        entries = archive.infolist()
        require(archive.comment == b"5b36a42b3974b41b3bb1cb419a00e1406096c76b" and len(entries) == 519
                and sum(info.is_dir() for info in entries) == 47, "official baseline commit and Git archive layout")
    test_guards()
    with TemporaryDirectory() as temp, ZipFile(args.baseline) as reference, ZipFile(args.candidate) as archive:
        test_integration(archive, reference, Path(temp) / PREFIX.rstrip("/"))


if __name__ == "__main__":
    main()
