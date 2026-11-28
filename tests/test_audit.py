"""Unit tests using synthetic fixtures only, separate from Olist evidence."""

import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "phase01"))
from audit import extract_zip, key_counts, parse_values, read_csv
from business import exact_cents, monetary_rollup, normalized_city


class AuditTests(unittest.TestCase):
    def test_extraction_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            original = b'code,comment\r\n01234,"line one\r\nline two"\r\n'
            with ZipFile(path / "safe.zip", "w") as archive:
                archive.writestr("dataset/source.csv", original)
            extract_zip(path / "safe.zip", path / "unpacked")
            self.assertEqual((path / "unpacked/dataset/source.csv").read_bytes(), original)

    def test_unsafe_paths_are_rejected(self):
        for member in ("../unsafe.csv", "data/../escape", "/absolute", "C:/absolute",
                       "data\\escape", "aux.txt", "left:stream", "data/dir. /file"):
            with self.subTest(member=member), tempfile.TemporaryDirectory() as folder:
                path = Path(folder)
                with ZipFile(path / "unsafe.zip", "w") as archive:
                    info = ZipInfo("fixture")
                    info.filename = member
                    archive.writestr(info, "unsafe")
                with ZipFile(path / "unsafe.zip", "r") as archive:
                    self.assertEqual(archive.infolist()[0].orig_filename, member)
                with self.assertRaisesRegex(ValueError, "Unsafe ZIP member"):
                    extract_zip(path / "unsafe.zip", path / "unpacked")
                self.assertFalse((path / "unpacked").exists())

    def test_case_collision_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            with ZipFile(path / "collision.zip", "w") as archive:
                archive.writestr("data/name.csv", "first")
                archive.writestr("data/NAME.csv", "second")
            with self.assertRaisesRegex(ValueError, "Duplicate ZIP path"):
                extract_zip(path / "collision.zip", path / "unpacked")

    def test_csv_retains_empty_spaces_leading_zeros_and_multiline(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.csv"
            path.write_bytes(b'\xef\xbb\xbfcode,comment\r\n01234,"one\r\ntwo"\r\nNA, \r\n,\r\n')
            frame, encoding, delimiter = read_csv(path)
            self.assertEqual((encoding, delimiter), ("utf-8-sig", ","))
            self.assertEqual(frame.code.tolist(), ["01234", "NA", ""])
            self.assertEqual(frame.comment.tolist(), ["one\r\ntwo", " ", ""])

    def test_width_errors_report_physical_line(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.csv"
            path.write_bytes(b"a,b\nvalue\n")
            with self.assertRaisesRegex(ValueError, "physical lines ending records: \\[2\\]"):
                read_csv(path)

    def test_money_conversion_uses_exact_cents_and_keeps_invalids_missing(self):
        tokens = pd.Series(["0.10", "-0.02", "12.3", "1.010", "2e3", pd.NA], dtype="string")
        parsed, valid = parse_values(tokens, "money")
        self.assertEqual(valid.tolist(), [True, True, True, False, False, False])
        cents = exact_cents(tokens, parsed)
        self.assertEqual(cents.dropna().tolist(), [10, -2, 1230])
        self.assertEqual(cents.isna().sum(), 3)

    def test_key_counts_exclude_incomplete_keys(self):
        frame = pd.DataFrame({"a": ["x", "x", "x", "y"], "b": ["1", "1", None, "1"]})
        self.assertEqual(key_counts(frame, "a+b").to_dict(), {("x", "1"): 2, ("y", "1"): 1})

    def test_money_rollup_preserves_observed_population_and_missing_values(self):
        frame = pd.DataFrame({"order_id": ["a", "a", "b", None],
                              "cents": pd.array([11, 29, None, 50], dtype="Int64")})
        result = monetary_rollup(frame, "payments").set_index("order_id")
        self.assertEqual(result.loc["a", "payments_cents"], 40)
        self.assertEqual(result.loc["a", "payments_rows"], 2)
        self.assertTrue(pd.isna(result.loc["b", "payments_cents"]))
        self.assertEqual(result.loc["b", "payments_valid"], 0)

    def test_city_normalization_is_for_diagnostics_and_preserves_source(self):
        raw = pd.Series(["São  Paulo", "SAO-PAULO", pd.NA], dtype="string")
        result = normalized_city(raw)
        self.assertEqual(result.dropna().tolist(), ["sao paulo", "sao paulo"])
        self.assertEqual(raw.iloc[0], "São  Paulo")


if __name__ == "__main__":
    unittest.main()
