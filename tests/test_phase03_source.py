"""Temporary synthetic fixtures only. No Olist business values are produced here."""

from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import stat
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

from scripts.phase03.source import InputTable, SourceError, checked_members, csv_rows, prepare_source
from scripts.phase03.typing_rules import convert, normalized_city, parse_row

RULES = {"geo_rect": [-34, 6, -74, -25]}


class SourceSafetyTests(unittest.TestCase):
    def test_original_path_names(self):
        for value in ("/abs.csv", "D:/drive.csv", "folder/../escape.csv", "folder/aux .csv",
                      "folder/a:stream.csv", "folder ending./a.csv", "folder\\bad.csv", "COM¹.csv"):
            with self.subTest(value=value), TemporaryDirectory() as temp:
                path = Path(temp) / "fixture.zip"
                # Build a neutral member first, then replace bytes. Works on Windows ZIP normalization.
                token = "x" * len(value.encode("utf-8"))
                with ZipFile(path, "w") as archive:
                    info = ZipInfo(token)
                    archive.writestr(info, "a")
                content = path.read_bytes().replace(token.encode(), value.encode())
                path.write_bytes(content)
                with ZipFile(path, "r", metadata_encoding="utf-8") as archive:
                    with self.assertRaises(SourceError):
                        checked_members(archive)

    def test_ancestor_and_case_collisions(self):
        for paths in (("path", "path/file"), ("Dir/a", "dir/b"), ("a.csv", "A.csv")):
            with self.subTest(paths=paths), TemporaryDirectory() as temp:
                path = Path(temp) / "fixture.zip"
                with ZipFile(path, "w") as archive:
                    for name in paths:
                        archive.writestr(name, "x")
                with ZipFile(path) as archive, self.assertRaises(SourceError):
                    checked_members(archive)

    def test_symlink_and_resource_limit(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "fixture.zip"
            with ZipFile(path, "w") as archive:
                member = ZipInfo("link")
                member.create_system = 3
                member.external_attr = (stat.S_IFLNK | 0o777) << 16
                archive.writestr(member, "external")
            with ZipFile(path) as archive, self.assertRaisesRegex(SourceError, "Special"):
                checked_members(archive)
            with ZipFile(path, "w") as archive:
                archive.writestr("data", "abcdefgh")
            with ZipFile(path) as archive, self.assertRaisesRegex(SourceError, "limit"):
                checked_members(archive, max_member=4)

    def test_document_change_needs_approval_but_csv_changes_are_blocked(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "fíxture with spaces.zip"
            file_csv = "Proyecto1/datasets/olist_orders_dataset.csv"
            file_doc = "Proyecto1/documentacion/context.pdf"
            data = b"id\n1\n"
            docs = b"%PDF-old"
            records = {
                file_csv: {"kind":"dataset","sha256":sha256(data).hexdigest(),"bytes":str(len(data)),
                           "rows":"1","column_names_json":'["id"]',"encoding":"utf-8"},
                file_doc: {"kind":"documentation","sha256":sha256(docs).hexdigest(),"bytes":str(len(docs))},
            }
            with ZipFile(source, "w") as archive:
                archive.writestr(file_csv, data)
                archive.writestr(file_doc, b"%PDF-new")
            expected = ({"sha256":"0"*64}, records)
            with patch("scripts.phase03.source.read_manifest", return_value=expected):
                first = root / "first"
                first.mkdir()
                with self.assertRaisesRegex(SourceError, "explicit approval"):
                    prepare_source(source, first)
                second = root / "second"
                second.mkdir()
                tables, status = prepare_source(source, second, accept_document_change=True)
                self.assertEqual(len(status["document_differences"]), 1)
                self.assertEqual(list(csv_rows(tables[0])), [(1, ["1"])])
                with ZipFile(source, "w") as archive:
                    archive.writestr(file_csv, b"id\n2\n")
                    archive.writestr(file_doc, docs)
                third = root / "third"
                third.mkdir()
                with self.assertRaisesRegex(SourceError, "CSV bytes differ"):
                    prepare_source(source, third, accept_document_change=True)

    def test_crc_detects_corruption(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "fixture.zip"
            name = "Proyecto1/datasets/olist_orders_dataset.csv"
            sample = b"unmodified payload"
            with ZipFile(source, "w") as archive:
                archive.writestr(name, sample)
            source.write_bytes(source.read_bytes().replace(sample, b"modified payload!!"))
            records = {name: {"kind":"dataset","sha256":sha256(sample).hexdigest(),"bytes":str(len(sample)),
                              "rows":"1","column_names_json":'["x"]',"encoding":"utf-8"}}
            with patch("scripts.phase03.source.read_manifest", return_value=({"sha256":"0"*64},records)):
                with self.assertRaisesRegex(SourceError, "CRC"):
                    prepare_source(source, root, accept_document_change=True)

    def test_header_csv_width_and_logical_multiline_ordinals(self):
        with TemporaryDirectory() as temp:
            file = Path(temp) / "ü path.csv"
            file.write_bytes(b'code,comment\r\n01234,"line one\r\nline two"\r\n00123, \r\n')
            table = InputTable("fixture", file, 2, ("code", "comment"), "utf-8", "0"*64)
            self.assertEqual(list(csv_rows(table)), [(1, ["01234", "line one\r\nline two"]), (2, ["00123", " "])])
            file.write_bytes(b"code,comment\n00001\n")
            with self.assertRaisesRegex(SourceError, "width"):
                list(csv_rows(table))
            file.write_bytes(b"wrong,comment\n00001,test\n")
            with self.assertRaisesRegex(SourceError, "header"):
                list(csv_rows(table))


class TypingTests(unittest.TestCase):
    def test_exact_types(self):
        self.assertEqual(convert("01234", "CEP"), "01234")
        self.assertEqual(convert("-13.20", "MONEY"), Decimal("-13.20"))
        self.assertEqual(convert("2020-02-29 19:20:59", "TS"), datetime(2020,2,29,19,20,59))
        self.assertEqual(convert("12.0", "INT"), 12)
        self.assertEqual(convert("FALSE", "BOOL"), False)
        self.assertEqual(normalized_city("São    Vicente"), "sao vicente")

    def test_invalid_scale_offsets_and_domains(self):
        for token, rule in [("0.001","MONEY"),("1e2","MONEY"),("100000000000000.00","MONEY"),
                            ("1.1","INT"),("2147483648","INT"),("1234","CEP"),("NAN","COORD"),
                            ("2021-02-29","DATE"),("2020-01-01 00:00:00+03:00","TS"),("ZZ","UF")]:
            with self.subTest(token=token,rule=rule), self.assertRaises(ValueError):
                convert(token,rule)

    def test_flags_keep_zero_and_distinguish_absence(self):
        def field(name, kind, nullable):
            return dict(source_column=name, format_rule=kind, destination_nullable=nullable, rule_id="Q-"+name)
        columns = [field("payment_value","MONEY","sí"),field("payment_type","CAT","sí"),
                   field("review_comment_title","PRIVATE","no"),field("order_item_id","INT","no")]
        shaped, issues = parse_row(["0.00",""," \t","0"], columns, RULES)
        self.assertEqual(shaped,[Decimal("0.00"),None,None,0])
        self.assertEqual([x[0].split(":")[1] for x in issues],["zero_observed","empty","space_only","ordinal_invalid"])
        self.assertEqual([x[2] for x in issues],["retain","retain","retain","quarantine"])


if __name__ == "__main__":
    unittest.main()
