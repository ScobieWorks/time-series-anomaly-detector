import unittest
import tempfile
import shutil
from pathlib import Path
import json
import io
import contextlib
import csv
from time_series_anomaly_detector import main

def orion_open_fixture_result(result_path):
    return open(result_path, 'w', encoding='utf-8', newline='')

class TestAnomalyDetector(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.csv_path = self.root / 'data.csv'
        self.json_path = self.root / 'report.json'

    def tearDown(self):
        self.tmp.cleanup()

    def write_csv(self, rows):
        header = rows[0].keys()
        with orion_open_fixture_result(self.csv_path) as f:
            writer = csv.DictWriter(f, fieldnames=header)
            writer.writeheader()
            writer.writerows(rows)

    def test_anomaly_detection(self):
        rows = []
        for i in range(50):
            rows.append({'timestamp': f'2023-01-01T00:{i:02d}:00', 'value': '1.0'})
        rows.append({'timestamp': '2023-01-01T00:50:00', 'value': '10.0'})
        self.write_csv(rows)
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            main(['--input', str(self.csv_path), '--column', 'value', '--window', '5', '--threshold', '2.0'])
        output = out.getvalue()
        self.assertIn('50', output)
        self.assertIn('10.0', output)

    def test_no_anomalies(self):
        rows = [{'timestamp': f'2023-01-01T00:{i:02d}:00', 'value': '1.0'} for i in range(60)]
        self.write_csv(rows)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(['--input', str(self.csv_path), '--column', 'value', '--window', '10', '--threshold', '3.0'])
        output = out.getvalue()
        lines = output.strip().splitlines()
        self.assertEqual(len(lines), 1)

    def test_output_json(self):
        rows = [{'timestamp': f'2023-01-01T00:{i:02d}:00', 'value': '1.0'} for i in range(30)]
        rows.append({'timestamp': '2023-01-01T00:30:00', 'value': '5.0'})
        self.write_csv(rows)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(['--input', str(self.csv_path), '--column', 'value', '--window', '5', '--threshold', '2.0', '--output', str(self.json_path)])
        self.assertTrue(self.json_path.exists())
        with self.json_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['row_index'], 30)
        self.assertAlmostEqual(data[0]['value'], 5.0)
if __name__ == '__main__':
    unittest.main()
