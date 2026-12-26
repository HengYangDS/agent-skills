"""Tests for intent.py. Run with any Python 3.11 or later:
python3 -I -B -m unittest discover -s tools -p 'test_*.py'
"""

import contextlib
import importlib.util
import io
import json
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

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
    values = {
        "package": '"x"',
        "harness": '"opencode"',
        "kind": '"no_facility"',
        "reason": '"evidence"',
        "since": '"2026-12-17"',
    }
    values.update(fields)
    lines = ["", "[[exception]]"] + [
        f"{key} = {value}" for key, value in values.items() if value is not None
    ]
    return BASE + "\n".join(lines) + "\n"


class Contract(unittest.TestCase):
    def test_repository_intent_is_valid(self):
        self.assertEqual(
            intent.problems((HERE.parent / "governance" / "intent.toml").read_text()), []
        )

    def test_valid_exception_passes(self):
        self.assertEqual(intent.problems(BASE + GOOD), [])

    def test_exception_without_reason_is_rejected(self):
        self.assertEqual(
            intent.problems(with_exception(reason=None)), ["exception 1: missing reason"]
        )

    def test_blank_reason_is_rejected(self):
        self.assertTrue(
            any("reason is empty" in p for p in intent.problems(with_exception(reason='"  "')))
        )

    def test_unknown_kind_is_rejected(self):
        self.assertTrue(
            any(
                "kind must be one of" in p
                for p in intent.problems(with_exception(kind='"whatever"'))
            )
        )

    def test_elsewhere_kind_is_accepted(self):
        self.assertEqual(intent.problems(with_exception(kind='"elsewhere"')), [])

    def test_harness_outside_managed_is_rejected(self):
        self.assertTrue(
            any("is not managed" in p for p in intent.problems(with_exception(harness='"grok"')))
        )

    def test_bad_date_is_rejected(self):
        self.assertTrue(
            any("YYYY-MM-DD" in p for p in intent.problems(with_exception(since='"2026-12-17x"')))
        )

    def test_duplicate_package_and_harness_is_rejected(self):
        text = BASE + GOOD + GOOD
        self.assertTrue(any("duplicate exception" in p for p in intent.problems(text)))

    def test_harness_list_is_not_limited_to_a_hard_coded_tuple(self):
        base = BASE.replace('"opencode"', '"grok"')
        self.assertEqual(intent.problems(base), [])
        self.assertEqual(intent.problems(base + GOOD.replace('"opencode"', '"grok"')), [])

    def test_missing_managed_block_is_rejected(self):
        text = "schema_version = 1\n"
        self.assertTrue(any("managed.harnesses" in p for p in intent.problems(text)))


def pin(**fields):
    values = {
        "package": '"gh"',
        "branch": '"v1.0.0"',
        "revision": '"' + "1" * 40 + '"',
        "since": '"2026-12-17"',
    }
    values.update(fields)
    lines = ["", "[[pin]]"] + [
        f"{key} = {value}" for key, value in values.items() if value is not None
    ]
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
        self.assertTrue(
            any("40-character" in p for p in intent.problems(pin(revision='"' + "A" * 40 + '"')))
        )

    def test_duplicate_pin_is_rejected(self):
        text = pin() + pin().split('default = "symmetric"\n', 1)[1]
        self.assertTrue(any("duplicate pin" in p for p in intent.problems(text)))

    def test_repository_pins_are_valid(self):
        self.assertEqual(
            intent.problems((HERE.parent / "governance" / "intent.toml").read_text()), []
        )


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
        packages = {
            "p-full": {"scope": "portable"},
            "p-part": {"scope": "portable"},
            "p-none": {"scope": "portable"},
        }
        deployed = {
            "p-full": ["claude_code", "codex", "hermes"],
            "p-part": ["claude_code", "codex"],
            "p-none": [],
        }
        result = intent.evaluate(three(), packages, deployed, set())
        self.assertEqual(result["evaluated"], 3)
        self.assertEqual(result["by_scope"], {"portable": 3, "bound": 0})
        self.assertEqual(result["conform"], ["p-full"])
        self.assertEqual(
            [(m["package"], m["harness"]) for m in result["missing"]],
            [
                ("p-none", "claude_code"),
                ("p-none", "codex"),
                ("p-none", "hermes"),
                ("p-part", "hermes"),
            ],
        )
        self.assertEqual(result["unexpected"], [])
        self.assertEqual(result["unmanaged"], [])

    def test_bound_package_is_expected_only_on_its_harness(self):
        packages = {
            "b-ok": {"scope": "bound", "scope_harness": "hermes"},
            "b-over": {"scope": "bound", "scope_harness": "hermes"},
            "b-gap": {"scope": "bound", "scope_harness": "hermes"},
        }
        deployed = {"b-ok": ["hermes"], "b-over": ["claude_code", "codex", "hermes"], "b-gap": []}
        result = intent.evaluate(three(), packages, deployed, set())
        self.assertEqual(result["conform"], ["b-ok"])
        self.assertEqual(
            [(m["package"], m["harness"]) for m in result["missing"]], [("b-gap", "hermes")]
        )
        self.assertEqual(
            [(u["package"], u["harness"], u["reason"]) for u in result["unexpected"]],
            [("b-over", "claude_code", "bound"), ("b-over", "codex", "bound")],
        )

    def test_exception_removes_one_harness_from_expectation(self):
        data = three(exception("p-exc", "hermes", "no_facility"))
        result = intent.evaluate(
            data, {"p-exc": {"scope": "portable"}}, {"p-exc": ["claude_code", "codex"]}, set()
        )
        self.assertEqual(result["exceptions"], 1)
        self.assertEqual(result["conform"], ["p-exc"])
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["unused_exceptions"], [])

    def test_deployed_against_a_recorded_exception_is_unexpected(self):
        data = three(exception("p-exc", "hermes", "no_facility"))
        result = intent.evaluate(
            data,
            {"p-exc": {"scope": "portable"}},
            {"p-exc": ["claude_code", "codex", "hermes"]},
            set(),
        )
        self.assertEqual(
            [(u["package"], u["harness"], u["reason"]) for u in result["unexpected"]],
            [("p-exc", "hermes", "exception")],
        )

    def test_exception_that_removes_nothing_is_reported(self):
        data = three(exception("absent", "hermes") + exception("b-ok", "claude_code", "bound"))
        result = intent.evaluate(
            data,
            {"b-ok": {"scope": "bound", "scope_harness": "hermes"}},
            {"b-ok": ["hermes"]},
            set(),
        )
        self.assertEqual(
            [(u["package"], u["harness"]) for u in result["unused_exceptions"]],
            [("absent", "hermes"), ("b-ok", "claude_code")],
        )

    def test_candidates_are_not_evaluated(self):
        result = intent.evaluate(
            three(), {"p-cand": {"scope": "portable"}}, {"p-cand": []}, {"p-cand"}
        )
        self.assertEqual(result["evaluated"], 0)
        self.assertEqual(result["excluded"]["candidate"], 1)
        self.assertEqual(result["missing"], [])

    def test_packages_without_scope_or_library_are_not_evaluated(self):
        packages = {
            "legacy": {"scope": None},
            "outside": {"scope": "portable"},
            "b-noharness": {"scope": "bound"},
        }
        deployed = {"legacy": ["claude_code"], "b-noharness": ["hermes"], "library-only": ["codex"]}
        result = intent.evaluate(three(), packages, deployed, set())
        self.assertEqual(result["evaluated"], 0)
        self.assertEqual(
            result["excluded"],
            {
                "candidate": 0,
                "no_scope": 2,
                "outside_library": 1,
                "bound_without_harness": 1,
                "bound_harness_unmanaged": 0,
            },
        )

    def test_bound_to_an_unmanaged_harness_is_not_evaluated(self):
        result = intent.evaluate(
            three(),
            {"b-out": {"scope": "bound", "scope_harness": "opencode"}},
            {"b-out": []},
            set(),
        )
        self.assertEqual(result["evaluated"], 0)
        self.assertEqual(result["conform"], [])
        self.assertEqual(result["excluded"]["bound_harness_unmanaged"], 1)

    def test_deployment_to_a_harness_outside_managed_is_reported(self):
        result = intent.evaluate(
            three(),
            {"p": {"scope": "portable"}},
            {"p": ["claude_code", "codex", "hermes", "opencode"]},
            set(),
        )
        self.assertEqual(result["unmanaged"], [{"package": "p", "harness": "opencode"}])
        self.assertEqual(result["conform"], [])

    def test_report_lists_each_finding_group(self):
        data = three(exception("p-conflict", "hermes"))
        packages = {"p-conflict": {"scope": "portable"}, "p-miss": {"scope": "portable"}}
        deployed = {"p-conflict": ["claude_code", "codex", "hermes"], "p-miss": ["claude_code"]}
        text = intent.report(intent.evaluate(data, packages, deployed, set()))
        self.assertIn("missing (expected, not deployed):\n  p-miss: codex, hermes", text)
        self.assertIn(
            "unexpected (deployed where the intent does not expect it):\n"
            "  p-conflict: hermes (exception removes it (kind no_facility))",
            text,
        )

    def test_report_lists_unmanaged_unused_and_clean(self):
        data = three(exception("p-unused", "hermes"))
        result = intent.evaluate(
            data,
            {"p": {"scope": "portable"}},
            {"p": ["claude_code", "codex", "hermes", "opencode"]},
            set(),
        )
        text = intent.report(result)
        self.assertIn(
            "unmanaged (deployed to a harness outside managed.harnesses):\n  p: opencode", text
        )
        self.assertIn(
            "exceptions that remove nothing:\n  p-unused: hermes (kind no_facility)", text
        )
        clean = intent.report(
            intent.evaluate(
                three(),
                {"p": {"scope": "portable"}},
                {"p": ["claude_code", "codex", "hermes"]},
                set(),
            )
        )
        self.assertEqual(len(clean.splitlines()), 3)
        self.assertIn(
            "not evaluated: candidate 0, no scope 0, bound without scope_harness 0, "
            "bound to an unmanaged harness 0, outside library 0",
            clean,
        )


class Live(unittest.TestCase):
    def setUp(self):
        self.roster = mock.Mock()
        consistency = mock.Mock(run=object())
        consistency.read_evidence.return_value = (
            [],
            [
                {"package": "p-open", "conclusion": None},
                {"package": "p-empty", "conclusion": ""},
                {"package": "p-closed", "conclusion": "keep"},
            ],
        )
        self.roster.load.return_value = consistency
        self.roster.read_library.return_value = {
            "p-full": {"deployed_to": ["claude_code", "codex", "hermes"]},
            "p-bound": {"deployed_to": ["hermes"]},
            "p-open": {"deployed_to": ["claude_code"]},
            "p-empty": {"deployed_to": ["claude_code"]},
            "p-closed": {"deployed_to": ["claude_code", "hermes"]},
            "p-legacy": {"deployed_to": ["claude_code"]},
        }
        self.roster.read_lineage.return_value = {
            "p-full": {"state": "Owned", "scope": "portable"},
            "p-bound": {"state": "Owned", "scope": "bound", "scope_harness": "hermes"},
            "p-open": {"state": "Upstream", "scope": "portable"},
            "p-empty": {"state": "Upstream", "scope": "portable"},
            "p-closed": {"state": "Owned", "scope": "portable"},
            "p-legacy": {"scope": "portable"},
            "p-outside": {"state": "Owned", "scope": "portable"},
        }

    def test_live_joins_library_candidates_and_lineage(self):
        with mock.patch.object(intent, "load_roster", lambda: self.roster):
            result = intent.live(three(), Path("/tmp/provenance"))
        self.roster.read_lineage.assert_called_once_with(Path("/tmp/provenance"))
        self.assertEqual(result["conform"], ["p-bound", "p-full"])
        self.assertEqual(result["excluded"]["candidate"], 2)
        self.assertEqual(result["excluded"]["no_scope"], 1)
        self.assertEqual(result["excluded"]["outside_library"], 1)
        self.assertEqual(
            [(m["package"], m["harness"]) for m in result["missing"]], [("p-closed", "codex")]
        )

    def test_live_falls_back_to_roster_provenance(self):
        self.roster.PROVENANCE = Path("/tmp/default-provenance")
        with mock.patch.object(intent, "load_roster", lambda: self.roster):
            intent.live(three())
        self.roster.read_lineage.assert_called_once_with(Path("/tmp/default-provenance"))


class Command(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.intent_file = Path(self.tmp.name) / "intent.toml"
        self.intent_file.write_text(THREE)
        self.result = intent.evaluate(
            three(), {"p": {"scope": "portable"}}, {"p": ["claude_code", "codex", "hermes"]}, set()
        )

    def run_main(self, argv, live=None):
        fake_live = live or mock.Mock(return_value=self.result)
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(intent, "live", fake_live),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = intent.main(argv)
        return code, out.getvalue(), err.getvalue(), fake_live

    def test_validate_only_prints_nothing(self):
        code, out, err, fake_live = self.run_main([str(self.intent_file)])
        self.assertEqual((code, out, err), (0, "", ""))
        fake_live.assert_not_called()

    def test_invalid_file_exits_one(self):
        bad = Path(self.tmp.name) / "bad.toml"
        bad.write_text("schema_version = 2\n")
        code, _, err, _ = self.run_main([str(bad)])
        self.assertEqual(code, 1)
        self.assertIn(f"{bad}: schema_version must be 1", err)

    def test_evaluate_prints_the_report_or_json(self):
        code, out, _, fake_live = self.run_main([str(self.intent_file), "--evaluate"])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("managed: claude_code, codex, hermes (default symmetric)"))
        fake_live.assert_called_once()
        code, out, _, _ = self.run_main([str(self.intent_file), "--evaluate", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["conform"], ["p"])

    def test_provenance_is_passed_to_live(self):
        provenance = Path(self.tmp.name) / "provenance"
        _, _, _, fake_live = self.run_main(
            [str(self.intent_file), "--evaluate", "--provenance", str(provenance)]
        )
        self.assertEqual(fake_live.call_args.args[1], provenance)

    def test_failed_evaluation_exits_one(self):
        code, _, err, _ = self.run_main(
            [str(self.intent_file), "--evaluate"],
            live=mock.Mock(side_effect=RuntimeError("no library")),
        )
        self.assertEqual(code, 1)
        self.assertIn("intent: no library", err)

    def test_json_without_evaluate_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as raised:
                intent.main([str(self.intent_file), "--json"])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("--json requires --evaluate", err.getvalue())

    def test_check_exits_one_when_findings_remain(self):
        finding = intent.evaluate(
            three(), {"p": {"scope": "portable"}}, {"p": ["claude_code"]}, set()
        )
        code, _, _, _ = self.run_main(
            [str(self.intent_file), "--evaluate", "--check"], live=mock.Mock(return_value=finding)
        )
        self.assertEqual(code, 1)

    def test_check_exits_one_for_each_finding_kind(self):
        clean = dict(self.result)
        cases = {
            "unexpected": dict(
                clean,
                unexpected=[
                    {"package": "p", "harness": "hermes", "reason": "bound", "detail": "x"}
                ],
            ),
            "unmanaged": dict(clean, unmanaged=[{"package": "p", "harness": "opencode"}]),
            "unused_exceptions": dict(
                clean,
                unused_exceptions=[{"package": "q", "harness": "hermes", "kind": "no_facility"}],
            ),
        }
        for key, result in cases.items():
            with self.subTest(key):
                code, _, _, _ = self.run_main(
                    [str(self.intent_file), "--evaluate", "--check"],
                    live=mock.Mock(return_value=result),
                )
                self.assertEqual(code, 1)

    def test_check_with_json_still_prints_and_exits_one(self):
        finding = intent.evaluate(
            three(), {"p": {"scope": "portable"}}, {"p": ["claude_code"]}, set()
        )
        code, out, _, _ = self.run_main(
            [str(self.intent_file), "--evaluate", "--check", "--json"],
            live=mock.Mock(return_value=finding),
        )
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["missing"][0]["harness"], "codex")

    def test_check_exits_zero_when_clean(self):
        code, _, _, _ = self.run_main([str(self.intent_file), "--evaluate", "--check"])
        self.assertEqual(code, 0)

    def test_check_without_evaluate_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            with self.assertRaises(SystemExit) as raised:
                intent.main([str(self.intent_file), "--check"])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("--check requires --evaluate", err.getvalue())


if __name__ == "__main__":
    unittest.main()
