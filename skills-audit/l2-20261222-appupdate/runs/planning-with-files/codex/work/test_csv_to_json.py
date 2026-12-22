import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ConversionTests(unittest.TestCase):
    def convert(self, text):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text(text, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, Path(__file__).with_name("csv_to_json.py"), source],
                capture_output=True,
                check=False,
                text=True,
                timeout=5,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def test_preserves_order_and_text(self):
        self.assertEqual(
            self.convert("id,name\n007,Ada\n008,Zoë\n"),
            [{"id": "007", "name": "Ada"}, {"id": "008", "name": "Zoë"}],
        )

    def test_quoted_comma_and_empty_field(self):
        self.assertEqual(
            self.convert('id,name,note\r\n007,"Doe, Jane",\r\n'),
            [{"id": "007", "name": "Doe, Jane", "note": ""}],
        )
