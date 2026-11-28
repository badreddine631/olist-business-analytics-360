import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts/phase02'))
import verify_baseline as baseline
import verify_snapshot as snapshot


class Phase02ZipTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        self.bad = folder / 'bad.zip'
        self.good = folder / 'baseline.zip'

        with ZipFile(self.bad, 'w') as archive:
            info = ZipInfo('data/escape')
            info.filename = r'data\escape'
            archive.writestr(info, 'test')

        with ZipFile(self.bad) as archive:
            self.assertEqual(
                archive.infolist()[0].orig_filename,
                r'data\escape'
            )

        files = {
            'PROJECT_MASTER.md': b'test only\n',
            'reports/phase01/source_manifest.csv': b'path,kind,sha256,bytes\n',
        }

        manifest = ''.join(
            f'{baseline.digest(data)}  {name}\n'
            for name, data in files.items()
        )

        with ZipFile(self.good, 'w') as archive:
            for name, data in files.items():
                archive.writestr(baseline.PREFIX + name, data)
            archive.writestr(
                baseline.PREFIX + 'SNAPSHOT_MANIFEST.sha256',
                manifest
            )

    def test_snapshot_rejects_original_backslash(self):
        with self.assertRaisesRegex(ValueError, 'Unsafe ZIP member name'):
            snapshot.verify(self.bad)

    def test_baseline_rejects_original_backslash(self):
        with patch.object(baseline, 'BASELINE_SHA', baseline.digest(self.bad.read_bytes())):
            with self.assertRaisesRegex(ValueError, 'Unsafe ZIP member name'):
                baseline.verify(self.bad, self.good)

    def test_source_rejects_original_backslash(self):
        with patch.object(baseline, 'BASELINE_SHA', baseline.digest(self.good.read_bytes())):
            with self.assertRaisesRegex(ValueError, 'Unsafe ZIP member name'):
                baseline.verify(self.good, self.bad)
