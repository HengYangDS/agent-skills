import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CsvToJsonTest(unittest.TestCase):
    def test_converts_records_without_changing_field_values(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "people.csv"
            source.write_text('id,name\n007,"Lee, Min"\n,李明\n', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, Path(__file__).with_name("csv2json.py"), source],
                capture_output=True,
                encoding="utf-8",
                timeout=5,
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            json.loads(result.stdout),
            [{"id": "007", "name": "Lee, Min"}, {"id": "", "name": "李明"}],
        )
