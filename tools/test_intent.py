"""Tests for intent.py. Run with any Python 3.11 or later:
  python3 -I -B -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import tomllib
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


THREE = """schema_version = 1

[managed]
harnesses = ["claude_code", "codex", "hermes"]
default = "symmetric"
"""


def three(blocks=""):
    return tomllib.loads(THREE + blocks)


def exception(package, harness, kind="no_facility"):
    return f"""
[[exception]]
package = "{package}"
harness = "{harness}"
kind = "{kind}"
reason = "evidence"
since = "2026-12-18"
"""


class Evaluation(unittest.TestCase):
    def test_portable_defaults_to_every_managed_harness(self):
        packages = {"p-full": {"scope": "portable"}, "p-part": {"scope": "portable"},
                    "p-none": {"scope": "portable"}}
        deployed = {"p-full": ["claude_code", "codex", "hermes"],
                    "p-part": ["claude_code", "codex"], "p-none": []}
        result = intent.evaluate(three(), packages, deployed, set())
        self.assertEqual(result["evaluated"], 3)
        self.assertEqual(result["by_scope"], {"portable": 3, "bound": 0})
        self.assertEqual(result["conform"], ["p-full"])
        self.assertEqual([(m["package"], m["harness"]) for m in result["missing"]], [
            ("p-none", "claude_code"), ("p-none", "codex"), ("p-none", "hermes"),
            ("p-part", "hermes")])
        self.assertEqual(result["unexpected"], [])
        self.assertEqual(result["unmanaged"], [])

    def test_bound_package_is_expected_only_on_its_harness(self):
        packages = {"b-ok": {"scope": "bound", "scope_harness": "hermes"},
                    "b-over": {"scope": "bound", "scope_harness": "hermes"},
                    "b-gap": {"scope": "bound", "scope_harness": "hermes"}}
        deployed = {"b-ok": ["hermes"], "b-over": ["claude_code", "codex", "hermes"], "b-gap": []}
        result = intent.evaluate(three(), packages, deployed, set())
        self.assertEqual(result["conform"], ["b-ok"])
        self.assertEqual([(m["package"], m["harness"]) for m in result["missing"]],
                         [("b-gap", "hermes")])
        self.assertEqual([(u["package"], u["harness"], u["reason"]) for u in result["unexpected"]],
                         [("b-over", "claude_code", "bound"), ("b-over", "codex", "bound")])

    def test_exception_removes_one_harness_from_expectation(self):
        data = three(exception("p-exc", "hermes", "no_facility"))
        result = intent.evaluate(data, {"p-exc": {"scope": "portable"}},
                                 {"p-exc": ["claude_code", "codex"]}, set())
        self.assertEqual(result["exceptions"], 1)
        self.assertEqual(result["conform"], ["p-exc"])
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["unused_exceptions"], [])

    def test_deployed_against_a_recorded_exception_is_unexpected(self):
        data = three(exception("p-exc", "hermes", "no_facility"))
        result = intent.evaluate(data, {"p-exc": {"scope": "portable"}},
                                 {"p-exc": ["claude_code", "codex", "hermes"]}, set())
        self.assertEqual([(u["package"], u["harness"], u["reason"]) for u in result["unexpected"]],
                         [("p-exc", "hermes", "exception")])

    def test_exception_that_removes_nothing_is_reported(self):
        data = three(exception("absent", "hermes") + exception("b-ok", "claude_code", "bound"))
        result = intent.evaluate(data, {"b-ok": {"scope": "bound", "scope_harness": "hermes"}},
                                 {"b-ok": ["hermes"]}, set())
        self.assertEqual([(u["package"], u["harness"]) for u in result["unused_exceptions"]],
                         [("absent", "hermes"), ("b-ok", "claude_code")])

    def test_candidates_are_not_evaluated(self):
        result = intent.evaluate(three(), {"p-cand": {"scope": "portable"}},
                                 {"p-cand": []}, {"p-cand"})
        self.assertEqual(result["evaluated"], 0)
        self.assertEqual(result["excluded"]["candidate"], 1)
        self.assertEqual(result["missing"], [])

    def test_packages_without_scope_or_library_are_not_evaluated(self):
        packages = {"legacy": {"scope": None}, "outside": {"scope": "portable"},
                    "b-noharness": {"scope": "bound"}}
        deployed = {"legacy": ["claude_code"], "b-noharness": ["hermes"], "library-only": ["codex"]}
        result = intent.evaluate(three(), packages, deployed, set())
        self.assertEqual(result["evaluated"], 0)
        self.assertEqual(result["excluded"], {"candidate": 0, "no_scope": 2, "outside_library": 1,
                                              "bound_without_harness": 1})

    def test_deployment_to_a_harness_outside_managed_is_reported(self):
        result = intent.evaluate(three(), {"p": {"scope": "portable"}},
                                 {"p": ["claude_code", "codex", "hermes", "opencode"]}, set())
        self.assertEqual(result["unmanaged"], [{"package": "p", "harness": "opencode"}])
        self.assertEqual(result["conform"], [])

    def test_report_lists_each_finding_group(self):
        data = three(exception("p-conflict", "hermes"))
        packages = {"p-conflict": {"scope": "portable"}, "p-miss": {"scope": "portable"}}
        deployed = {"p-conflict": ["claude_code", "codex", "hermes"], "p-miss": ["claude_code"]}
        text = intent.report(intent.evaluate(data, packages, deployed, set()))
        self.assertIn("missing (expected, not deployed):\n  p-miss: codex, hermes", text)
        self.assertIn("unexpected (deployed where the intent does not expect it):\n"
                      "  p-conflict: hermes (exception removes it (kind no_facility))", text)


if __name__ == "__main__":
    unittest.main()
