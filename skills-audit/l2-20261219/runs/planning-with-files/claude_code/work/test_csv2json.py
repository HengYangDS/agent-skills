import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import csv2json

HERE = Path(__file__).resolve().parent


class ConvertTests(unittest.TestCase):
    def test_basic_rows(self):
        self.assertEqual(
            csv2json.convert("name,age\nAda,36\nAlan,41\n"),
            [{"name": "Ada", "age": "36"}, {"name": "Alan", "age": "41"}],
        )

    def test_empty_input(self):
        self.assertEqual(csv2json.convert(""), [])

    def test_header_only(self):
        self.assertEqual(csv2json.convert("a,b\n"), [])

    def test_quoted_fields_with_comma_and_newline(self):
        text = 'id,note\n1,"hello, world"\n2,"line1\nline2"\n'
        self.assertEqual(
            csv2json.convert(text),
            [{"id": "1", "note": "hello, world"}, {"id": "2", "note": "line1\nline2"}],
        )

    def test_values_stay_strings(self):
        self.assertEqual(csv2json.convert("id,flag\n007,true\n"), [{"id": "007", "flag": "true"}])

    def test_non_ascii(self):
        self.assertEqual(csv2json.convert("name\n衡阳\n"), [{"name": "衡阳"}])

    def test_short_row_pads_with_empty_string(self):
        self.assertEqual(csv2json.convert("a,b,c\n1,2\n"), [{"a": "1", "b": "2", "c": ""}])

    def test_extra_field_raises(self):
        with self.assertRaises(ValueError):
            csv2json.convert("a,b\n1,2,3\n")


class CliTests(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, str(HERE / "csv2json.py"), *args],
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_stdin_to_stdout(self):
        p = self.run_cli(stdin="a,b\n1,2\n")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), [{"a": "1", "b": "2"}])

    def test_file_to_file_with_indent(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.csv"
            dst = Path(d) / "out.json"
            src.write_text("name\n衡阳\n", encoding="utf-8")
            p = self.run_cli(str(src), "-o", str(dst), "--indent", "0")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(dst.read_text(encoding="utf-8"), '[{"name": "衡阳"}]\n')

    def test_missing_file_fails_cleanly(self):
        p = self.run_cli("/nonexistent/x.csv")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("error", p.stderr.lower())
        self.assertEqual(p.stdout, "")

    def test_extra_field_fails_cleanly(self):
        p = self.run_cli(stdin="a,b\n1,2,3\n")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("error", p.stderr.lower())
        self.assertEqual(p.stdout, "")


if __name__ == "__main__":
    unittest.main()
