"""Tests for intent.py. Run with any Python 3.11 or later:
  python3 -I -B -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("intent_contract", HERE / "intent.py")
intent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(intent)

BASE = """schema_version = 1

[managed]
harnesses = ["claude_code", "codex", "hermes", "opencode"]
default = "symmetric"
"""

GOOD = """
[[exception]]
package = "x"
harness = "opencode"
kind = "no_facility"
reason = "body needs a facility opencode lacks; records/example.md"
since = "2026-12-17"
"""


def with_exception(**fields):
    values = {"package": '"x"', "harness": '"opencode"', "kind": '"no_facility"',
              "reason": '"evidence"', "since": '"2026-12-17"'}
    values.update(fields)
    lines = ["", "[[exception]]"] + [f"{key} = {value}" for key, value in values.items() if value is not None]
    return BASE + "\n".join(lines) + "\n"


class Contract(unittest.TestCase):
    def test_repository_intent_is_valid(self):
        self.assertEqual(intent.problems((HERE.parent / "intent.toml").read_text()), [])

    def test_valid_exception_passes(self):
        self.assertEqual(intent.problems(BASE + GOOD), [])

    def test_exception_without_reason_is_rejected(self):
        self.assertEqual(intent.problems(with_exception(reason=None)),
                         ["exception 1: missing reason"])

    def test_blank_reason_is_rejected(self):
        self.assertTrue(any("reason is empty" in p for p in intent.problems(with_exception(reason='"  "'))))

    def test_unknown_kind_is_rejected(self):
        self.assertTrue(any("kind must be one of" in p for p in intent.problems(with_exception(kind='"whatever"'))))

    def test_harness_outside_managed_is_rejected(self):
        self.assertTrue(any("is not managed" in p for p in intent.problems(with_exception(harness='"grok"'))))

    def test_bad_date_is_rejected(self):
        self.assertTrue(any("YYYY-MM-DD" in p for p in intent.problems(with_exception(since='"2026-12-17x"'))))

    def test_duplicate_package_and_harness_is_rejected(self):
        text = BASE + GOOD + GOOD
        self.assertTrue(any("duplicate exception" in p for p in intent.problems(text)))

    def test_harness_list_is_not_limited_to_a_hard_coded_tuple(self):
        base = BASE.replace('"opencode"', '"grok"')
        self.assertEqual(intent.problems(base), [])
        self.assertEqual(intent.problems(base + GOOD.replace('"opencode"', '"grok"')), [])

    def test_missing_managed_block_is_rejected(self):
        text = 'schema_version = 1\n'
        self.assertTrue(any("managed.harnesses" in p for p in intent.problems(text)))


def pin(**fields):
    values = {"package": '"gh"', "branch": '"v1.0.0"', "revision": '"' + "1" * 40 + '"', "since": '"2026-12-17"'}
    values.update(fields)
    lines = ["", "[[pin]]"] + [f"{key} = {value}" for key, value in values.items() if value is not None]
    return BASE + "\n".join(lines) + "\n"


class Pins(unittest.TestCase):
    def test_valid_pin_passes(self):
        self.assertEqual(intent.problems(pin()), [])

    def test_missing_field_is_rejected(self):
        self.assertEqual(intent.problems(pin(revision=None)), ["pin 1: missing revision"])

    def test_moving_branch_is_not_a_pin(self):
        self.assertTrue(any("moving branch" in p for p in intent.problems(pin(branch='"main"'))))

    def test_short_or_uppercase_revision_is_rejected(self):
        self.assertTrue(any("40-character" in p for p in intent.problems(pin(revision='"abc"'))))
        self.assertTrue(any("40-character" in p for p in intent.problems(pin(revision='"' + "A" * 40 + '"'))))

    def test_duplicate_pin_is_rejected(self):
        text = pin() + pin().split("default = \"symmetric\"\n", 1)[1]
        self.assertTrue(any("duplicate pin" in p for p in intent.problems(text)))

    def test_repository_pins_are_valid(self):
        self.assertEqual(intent.problems((HERE.parent / "intent.toml").read_text()), [])


if __name__ == "__main__":
    unittest.main()
