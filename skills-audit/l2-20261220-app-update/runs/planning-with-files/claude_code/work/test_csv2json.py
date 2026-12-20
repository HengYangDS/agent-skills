import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from csv2json import convert

HERE = Path(__file__).parent
SCRIPT = HERE / "csv2json.py"


class ConvertTests(unittest.TestCase):
    def test_basic_rows_as_objects_of_strings(self):
        rows = convert("name,age\nAlice,30\nBob,25\n")
        self.assertEqual(rows, [{"name": "Alice", "age": "30"}, {"name": "Bob", "age": "25"}])

    def test_quoting_comma_newline_quote(self):
        text = 'id,note\n1,"a, b"\n2,"line1\nline2"\n3,"say ""hi"""\n'
        rows = convert(text)
        self.assertEqual([r["note"] for r in rows], ["a, b", "line1\nline2", 'say "hi"'])

    def test_missing_trailing_field_becomes_empty_string(self):
        self.assertEqual(convert("a,b,c\n1,2\n"), [{"a": "1", "b": "2", "c": ""}])

    def test_extra_field_collected_under_null_key(self):
        self.assertEqual(convert("a,b\n1,2,3\n"), [{"a": "1", "b": "2", "null": ["3"]}])

    def test_empty_input_is_empty_list(self):
        self.assertEqual(convert(""), [])

    def test_header_only_is_empty_list(self):
        self.assertEqual(convert("a,b\n"), [])

    def test_leading_zeros_preserved(self):
        self.assertEqual(convert("zip\n01234\n"), [{"zip": "01234"}])


class CliTests(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            input=stdin, capture_output=True, text=True, encoding="utf-8",
        )

    def test_file_to_stdout(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.csv"
            src.write_text("name,city\n小明,北京\n", encoding="utf-8")
            r = self.run_cli(str(src))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [{"name": "小明", "city": "北京"}])
        self.assertIn("小明", r.stdout)  # unicode not escaped

    def test_stdin_to_output_file(self):
        with tempfile.TemporaryDirectory() as d:
            dst = Path(d) / "out.json"
            r = self.run_cli("-o", str(dst), "--indent", "0", stdin="a\n1\n")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout, "")
            self.assertEqual(json.loads(dst.read_text(encoding="utf-8")), [{"a": "1"}])
            self.assertNotIn("\n  ", dst.read_text(encoding="utf-8"))

    def test_missing_file_exits_nonzero_with_message(self):
        r = self.run_cli("/nonexistent/nope.csv")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("error", r.stderr.lower())
        self.assertEqual(r.stdout, "")


if __name__ == "__main__":
    unittest.main()
