from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from mix import load

HEADER = 'interval_start_utc,wind_mwh,solar_mwh,other_mwh\n'
RECORD = '2026-04-06T00:00:00+00:00,1,2,3\n'


class CsvInputTest(unittest.TestCase):
    def load_text(self, text):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'source.csv'
            path.write_text(text, encoding='utf-8')
            return load(path)

    def test_supports_utf8_bom_and_reordered_header(self):
        data = '\ufeffother_mwh,wind_mwh,interval_start_utc,solar_mwh\n3,1,2026-04-06T00:00:00+00:00,2\n'
        self.assertEqual(self.load_text(data), self.load_text(HEADER + RECORD))

    def test_rejects_missing_duplicate_or_unknown_header(self):
        for header in ('', HEADER.replace(',other_mwh', ''),
                       HEADER.replace('other_mwh', 'wind_mwh'),
                       HEADER.replace('other_mwh', 'other_mw')):
            with self.subTest(header=header), self.assertRaisesRegex(ValueError, 'CSV header'):
                self.load_text(header + RECORD)

    def test_rejects_empty_and_malformed_rows(self):
        for text, match in ((HEADER, 'no data rows'),
                            (HEADER + RECORD.rstrip() + ',4\n', 'line 2'),
                            (HEADER + RECORD.replace(',3', ''), 'line 2'),
                            (HEADER + RECORD + RECORD, 'record 3: Duplicate')):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, match):
                self.load_text(text)

    def test_cli_rejects_bad_csv_without_replacing_report(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / 'input.csv'
            target = Path(directory) / 'dashboard.html'
            source.write_text(HEADER, encoding='utf-8')
            target.write_text('previous report', encoding='utf-8')
            script = Path(__file__).with_name('report.py')
            result = subprocess.run([sys.executable, str(script), str(source), str(target)],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertIn('CSV contains no data rows', result.stderr)
            self.assertNotIn('Traceback', result.stderr)
            self.assertEqual(target.read_text(encoding='utf-8'), 'previous report')
