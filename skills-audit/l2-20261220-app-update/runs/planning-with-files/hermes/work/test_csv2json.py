import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import csv2json

CLI = os.path.join(os.path.dirname(__file__), "csv2json.py")


def run(*args, stdin=None):
    return subprocess.run(
        [sys.executable, CLI, *args],
        input=stdin, capture_output=True, text=True,
    )


class TestConvert(unittest.TestCase):
    def test_basic(self):
        rows = csv2json.convert(io.StringIO("name,age\nAlice,30\nBob,25\n"))
        self.assertEqual(rows, [{"name": "Alice", "age": "30"}, {"name": "Bob", "age": "25"}])

    def test_quoted_comma_and_newline(self):
        rows = csv2json.convert(io.StringIO('a,b\n"x,y","line1\nline2"\n'))
        self.assertEqual(rows, [{"a": "x,y", "b": "line1\nline2"}])

    def test_short_row_filled_empty(self):
        rows = csv2json.convert(io.StringIO("a,b\n1\n"))
        self.assertEqual(rows, [{"a": "1", "b": ""}])

    def test_extra_field_raises(self):
        with self.assertRaises(ValueError):
            csv2json.convert(io.StringIO("a,b\n1,2,3\n"))

    def test_empty_input(self):
        self.assertEqual(csv2json.convert(io.StringIO("")), [])

    def test_header_only(self):
        self.assertEqual(csv2json.convert(io.StringIO("a,b\n")), [])


class TestCLI(unittest.TestCase):
    def test_stdout(self):
        r = run("-", stdin="a,b\n1,2\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [{"a": "1", "b": "2"}])

    def test_output_file(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "in.csv")
            dst = os.path.join(d, "out.json")
            with open(src, "w", encoding="utf-8") as f:
                f.write("k\nv\n")
            r = run(src, dst)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(dst, encoding="utf-8") as f:
                self.assertEqual(json.load(f), [{"k": "v"}])

    def test_extra_field_exits_nonzero(self):
        r = run("-", stdin="a,b\n1,2,3\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("more fields than header", r.stderr)


if __name__ == "__main__":
    unittest.main()
