import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CsvToJsonTests(unittest.TestCase):
    def run_cli(self, contents):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text(contents, encoding="utf-8")
            return subprocess.run(
                [sys.executable, Path(__file__).with_name("csv_to_json.py"), source],
                capture_output=True,
                text=True,
                timeout=5,
            )

    def test_preserves_fields_and_row_order(self):
        result = self.run_cli('id,name\n007,"Lee, Sam"\n008,\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            json.loads(result.stdout),
            [{"id": "007", "name": "Lee, Sam"}, {"id": "008", "name": ""}],
        )

    def test_short_row_rejects_the_whole_file(self):
        result = self.run_cli("id,name\n007,Sam\n008\n")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("line 3: expected 2 fields, got 1", result.stderr)
