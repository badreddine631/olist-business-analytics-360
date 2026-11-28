"""Verify the checksum manifest and layout of a packaged Phase 02 snapshot."""

import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile

PREFIX = "olist-business-analytics-360/"
MANIFEST = "SNAPSHOT_MANIFEST.sha256"
REQUIRED = {
    ".gitattributes", "PROJECT_MASTER.md", "README.md", "PROJECT_STATUS.md", "HANDOFF.md",
    "reports/phase02/technical_design.md", "reports/phase02/test_report.md", "reports/phase02/learning_guide.md",
    "reports/phase01/source_manifest.csv", "docs/phase02/WORK_EXECUTION_02.md",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def verify(path):
    with ZipFile(path) as archive:
        require(all(m.orig_filename == m.filename and "\\" not in m.orig_filename for m in archive.infolist()), "Unsafe ZIP member name")
        require(archive.testzip() is None, "Archive CRC failed")
        leaves = [file.filename for file in archive.infolist() if not file.is_dir()]
        require(len(leaves) == len({name.casefold() for name in leaves}), "Duplicate archive file paths")
        files = set()
        for name in leaves:
            require(name.startswith(PREFIX) and "\\" not in name, f"Unexpected archive root: {name}")
            relative = name.removeprefix(PREFIX)
            parts = relative.split("/")
            require(all(part not in {"", ".", "..", ".git", ".venv", ".audit", "upload", "data", ".secrets"}
                        and ":" not in part for part in parts), f"Unexpected or unsafe path: {name}")
            require(not name.endswith(".zip") and not PurePosixPath(name).name.startswith(".env"), f"Input or secret: {name}")
            require(not name.endswith(".csv") or relative.startswith(("reports/phase01/", "docs/phase02/contracts/")),
                    f"Unexpected CSV location: {name}")
            files.add(relative)
        require(REQUIRED <= files, f"Missing required artifacts: {sorted(REQUIRED - files)}")
        manifests = archive.read(PREFIX + MANIFEST).decode("utf-8").splitlines()
        expected = {}
        for line in manifests:
            checksum, relative = line.split("  ", 1)
            require(relative not in expected and re.fullmatch(r"[0-9a-f]{64}", checksum), "Invalid manifest entry")
            expected[relative] = checksum
        require(set(expected) == files - {MANIFEST}, "Archive file inventory does not match manifest")
        for relative, digest in expected.items():
            require(sha256(archive.read(PREFIX + relative)) == digest, f"Hash mismatch: {relative}")
        return len(files), sha256(path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    args = parser.parse_args()
    count, sha = verify(args.zip_path)
    print(f"PASS snapshot: CRC, {count} files, manifests and paths")
    print(f"SHA-256 {sha}")


if __name__ == "__main__":
    main()
