"""Verify and stage the original archive without trusting ZIP member paths."""

import csv
from dataclasses import dataclass
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import stat
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[2]
MAX_ARCHIVE = 100 * 1024**2
MAX_MEMBER = 128 * 1024**2
MAX_EXPANDED = 192 * 1024**2
WINDOWS_DEVICES = re.compile(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³])(?:\.|$)", re.I)
INVALID_COMPONENT = re.compile(r'[\\:<>|"?*\x00-\x1f]')


class SourceError(ValueError):
    """Source failed integrity, layout or CSV validation."""


@dataclass(frozen=True)
class InputTable:
    name: str
    file: Path
    expected_rows: int
    columns: tuple[str, ...]
    encoding: str
    sha256: str


def file_sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def checked_members(archive, max_member=MAX_MEMBER, max_expanded=MAX_EXPANDED, max_entries=96):
    """Return validated entries, rejecting normalization and namespace collisions up front."""
    infos = archive.infolist()
    if len(infos) > max_entries:
        raise SourceError("Too many archive entries")
    entries = {}
    spellings = {}
    total = 0
    for info in infos:
        original = info.orig_filename
        name = original[:-1] if original.endswith("/") else original
        parts = name.split("/")
        if original != info.filename or any(
            not part or part in {".", ".."} or part.endswith((" ", "."))
            or INVALID_COMPONENT.search(part) or WINDOWS_DEVICES.match(part.split(".")[0].rstrip())
            for part in parts
        ):
            raise SourceError("Unsafe original or normalized ZIP path")
        mode = stat.S_IFMT(info.external_attr >> 16)
        if mode not in {0, stat.S_IFDIR if info.is_dir() else stat.S_IFREG} or info.flag_bits & 1:
            raise SourceError("Special or encrypted ZIP member")
        folded = name.casefold()
        if folded in entries:
            raise SourceError("Duplicate or case-colliding ZIP member")
        for depth in range(1, len(parts) + 1):
            prefix = "/".join(parts[:depth])
            if spellings.setdefault(prefix.casefold(), prefix) != prefix:
                raise SourceError("Case-colliding ZIP directory")
        if info.file_size > max_member:
            raise SourceError("ZIP member size limit")
        total += info.file_size
        if total > max_expanded:
            raise SourceError("ZIP expanded size limit")
        entries[folded] = info
    for folded in entries:
        parts = folded.split("/")
        if any((parent := entries.get("/".join(parts[:n]))) is not None and not parent.is_dir()
               for n in range(1, len(parts))):
            raise SourceError("ZIP file/directory collision")
    return infos


def read_manifest():
    with (ROOT / "reports/phase01/source_manifest.csv").open(encoding="utf-8-sig", newline="") as handle:
        archive_row, *records = csv.DictReader(handle)
    return archive_row, {row["path"]: row for row in records}


def table_alias(member):
    aliases = {
        "olist_order_payments_dataset": "payments", "olist_order_reviews_dataset": "reviews",
        "product_category_name_translation": "category_translation",
        "olist_marketing_qualified_leads_dataset": "leads",
    }
    stem = Path(member).stem
    return aliases.get(stem, stem.removeprefix("olist_").removesuffix("_dataset"))


def prepare_source(source, destination, accept_document_change=False):
    archive_row, expected = read_manifest()
    tables, differences = [], []
    if source.stat().st_size > MAX_ARCHIVE:
        raise SourceError("ZIP container size limit")
    try:
        with source.open("rb") as stream:
            archive_sha = file_digest(stream, "sha256").hexdigest()
            stream.seek(0)
            with ZipFile(stream) as archive:
                infos = checked_members(archive)
                if any(not info.filename.startswith("Proyecto1/") for info in infos):
                    raise SourceError("Unexpected source archive root")
                files = {i.filename: i for i in infos if not i.is_dir()}
                for name in sorted(set(files) | set(expected)):
                    info, row = files.get(name), expected.get(name)
                    if row is None and (not name.startswith("Proyecto1/documentacion/") or not name.lower().endswith(".pdf")):
                        raise SourceError("Unexpected source archive member")
                    if info is None:
                        if row["kind"] == "dataset":
                            raise SourceError("Required CSV is absent")
                        differences.append({"path": name, "status": "missing", "expected": row["sha256"]})
                        continue
                    # Write only approved datasets, to flat names in a private temp directory.
                    target = destination / f"{table_alias(name)}.csv" if row and row["kind"] == "dataset" else None
                    digest, size = hash_member(archive, info, target)
                    if row is None or digest != row["sha256"] or size != int(row["bytes"]):
                        if target is not None:
                            raise SourceError(f"CSV bytes differ: {table_alias(name)}")
                        differences.append({"path": name, "status": "modified" if row else "new",
                                            "actual": digest, "expected": row["sha256"] if row else None})
                    if target is not None:
                        columns = tuple(json.loads(row["column_names_json"]))
                        tables.append(InputTable(table_alias(name), target, int(row["rows"]), columns,
                                                 row["encoding"], digest))
    except (BadZipFile, NotImplementedError, RuntimeError) as error:
        raise SourceError("ZIP read or CRC failure") from error
    if archive_sha != archive_row["sha256"] and not accept_document_change:
        raise SourceError("Source ZIP differs; review documentary differences with explicit approval")
    return tables, {"archive_sha256": archive_sha, "source_members": len(files), "document_differences": differences}


def hash_member(archive, info, destination=None):
    digest = sha256()
    size = 0
    with archive.open(info) as source:
        handle = destination.open("xb") if destination is not None else None
        try:
            while block := source.read(256 * 1024):
                size += len(block)
                if size > info.file_size or size > MAX_MEMBER:
                    raise SourceError("ZIP member exceeds declared size")
                digest.update(block)
                if handle:
                    handle.write(block)
        finally:
            if handle:
                handle.close()
    if size != info.file_size:
        raise SourceError("ZIP member length mismatch")
    return digest.hexdigest(), size


def csv_rows(table):
    """Emit 1-based logical records. Header, width and total are contractual."""
    count = 0
    try:
        with table.file.open(encoding=table.encoding, newline="") as handle:
            reader = csv.reader(handle, delimiter=",", strict=True)
            if tuple(next(reader, ())) != table.columns:
                raise SourceError(f"Unexpected CSV header: {table.name}")
            for count, values in enumerate(reader, 1):
                if len(values) != len(table.columns):
                    raise SourceError(f"CSV width mismatch: {table.name} record {count}")
                yield count, values
    except (UnicodeDecodeError, csv.Error) as error:
        raise SourceError(f"Invalid CSV encoding/syntax: {table.name} near record {count + 1}") from error
    if count != table.expected_rows:
        raise SourceError(f"CSV record count differs: {table.name}")


def source_columns():
    with (ROOT / "docs/phase02/contracts/source_columns.csv").open(encoding="utf-8-sig", newline="") as handle:
        result = {}
        for row in csv.DictReader(handle):
            result.setdefault(row["source_table"], []).append(row)
    return result
