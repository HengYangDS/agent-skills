import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "csv2json.py"
sys.path.insert(0, str(HERE))


class CsvToJsonTests(unittest.TestCase):
    def test_basic_rows(self):
        from csv2json import csv_to_json

        self.assertEqual(
            csv_to_json("name,age\nalice,30\nbob,25\n"),
            [{"name": "alice", "age": "30"}, {"name": "bob", "age": "25"}],
        )

    def test_quoted_commas_and_newlines(self):
        from csv2json import csv_to_json

        self.assertEqual(
            csv_to_json('a,b\n"x,y","line1\nline2"\n'),
            [{"a": "x,y", "b": "line1\nline2"}],
        )

    def test_empty_input_is_empty_list(self):
        from csv2json import csv_to_json

        self.assertEqual(csv_to_json(""), [])

    def test_header_only_is_empty_list(self):
        from csv2json import csv_to_json

        self.assertEqual(csv_to_json("a,b\n"), [])

    def test_bom_stripped_from_first_header(self):
        from csv2json import csv_to_json

        self.assertEqual(csv_to_json("\ufeffname,age\nalice,30\n"), [{"name": "alice", "age": "30"}])

    def test_short_row_filled_with_empty_string(self):
        from csv2json import csv_to_json

        self.assertEqual(csv_to_json("a,b,c\n1,2\n"), [{"a": "1", "b": "2", "c": ""}])

    def test_extra_fields_raise_with_row_number(self):
        from csv2json import CsvError, csv_to_json

        with self.assertRaises(CsvError) as ctx:
            csv_to_json("a,b\n1,2,3\n")
        self.assertIn("row 1", str(ctx.exception))

    def test_unicode_preserved(self):
        from csv2json import csv_to_json

        self.assertEqual(csv_to_json("名字,城市\n衡阳,北京\n"), [{"名字": "衡阳", "城市": "北京"}])

    def test_cli_stdin(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input="a,b\n1,2\n",
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), [{"a": "1", "b": "2"}])

    def test_cli_file_to_output_with_indent(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.csv"
            dst = Path(d) / "out.json"
            src.write_text("a,b\n1,2\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(src), "-o", str(dst), "--indent", "2"],
                text=True,
                capture_output=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(dst.read_text(encoding="utf-8"), json.dumps([{"a": "1", "b": "2"}], ensure_ascii=False, indent=2) + "\n")

    def test_cli_bad_row_exits_nonzero(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input="a,b\n1,2,3\n",
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("row 1", proc.stderr)

    def test_cli_negative_indent_rejected(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--indent", "-1"],
            input="a\n1\n",
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 2)

    def test_cli_missing_file_reports_error_without_traceback(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "/no/such/file.csv"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 1)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("csv2json:", proc.stderr)

    def test_cli_invalid_utf8_reports_error_without_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "bad.csv"
            src.write_bytes(b"\xff\xfe")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(src)],
                text=True,
                capture_output=True,
            )
        self.assertEqual(proc.returncode, 1)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("csv2json:", proc.stderr)


if __name__ == "__main__":
    unittest.main()
