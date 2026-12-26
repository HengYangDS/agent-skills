"""Tests for roster.py's lineage reader:
  python3 -I -m unittest discover -s <this folder> -p 'test_roster_sources.py'
(-I keeps the user site out; the test loads the script by path itself.)
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "roster", Path(__file__).resolve().with_name("roster.py")
)
roster = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(roster)


class Sources(unittest.TestCase):
    def test_bad_lineage_json_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "broken"
            folder.mkdir()
            (folder / "lineage.json").write_text("{not json")
            with self.assertRaises(RuntimeError):
                roster.read_lineage(tmp)

    def test_missing_provenance_folder_means_no_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(roster.read_lineage(Path(tmp) / "absent"), {})

    def test_non_object_lineage_record_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "bad"
            folder.mkdir()
            (folder / "lineage.json").write_text('["x"]')
            with self.assertRaises(RuntimeError):
                roster.read_lineage(tmp)


if __name__ == "__main__":
    unittest.main()
