"""Intent tests for skills-consistency.py: pins, exceptions and the intent evaluation.
python3 -I -m unittest discover -s <this folder> -p 'test_skills_consistency_intent.py'
"""

import importlib.util
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "skills_consistency", Path(__file__).resolve().with_name("skills-consistency.py")
)
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)


class IntentPins(unittest.TestCase):
    def test_reads_pin_blocks(self):
        with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as handle:
            handle.write(
                'schema_version = 1\n\n[managed]\nharnesses = ["a"]\n\n'
                '[[pin]]\npackage = "gh"\nbranch = "v1.0.0"\nrevision = "'
                + "1" * 40
                + '"\nsince = "2026-12-17"\n'
            )
        self.addCleanup(os.unlink, handle.name)
        self.assertEqual(
            check.read_pins(handle.name),
            [{"package": "gh", "branch": "v1.0.0", "revision": "1" * 40, "since": "2026-12-17"}],
        )
        self.assertEqual(check.read_pins(), check.read_pins())

    def test_incomplete_pin_block_is_an_error(self):
        with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as handle:
            handle.write('[[pin]]\npackage = "gh"\n')
        self.addCleanup(os.unlink, handle.name)
        with self.assertRaises(RuntimeError):
            check.read_pins(handle.name)

    def test_exception_blocks_match_the_toml_parser(self):
        import tomllib

        parsed = tomllib.loads(check.INTENT.read_text())
        read = check.read_blocks("exception", ("package", "harness", "kind"))
        self.assertEqual(
            [(e["package"], e["harness"], e["kind"]) for e in read],
            [(e["package"], e["harness"], e["kind"]) for e in parsed.get("exception", [])],
        )
        self.assertEqual(check.managed_harnesses(), parsed["managed"]["harnesses"])


class IntentEvaluation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.intent = base / "intent.toml"
        self.intent.write_text(
            'schema_version = 1\n\n[managed]\nharnesses = ["claude_code", "codex"]\n'
            'default = "symmetric"\n\n[[exception]]\npackage = "p"\nharness = "codex"\n'
            'kind = "elsewhere"\nreason = "r"\nsince = "2026-12-19"\n\n'
            '[[exception]]\npackage = "gone"\nharness = "codex"\nkind = "withdrawn"\n'
            'reason = "r"\nsince = "2026-12-19"\n'
        )
        self.provenance = base / "provenance"
        for name, scope in (("p", "portable"), ("q", "portable"), ("cand", "portable")):
            (self.provenance / name).mkdir(parents=True)
            (self.provenance / name / "lineage.json").write_text(
                json.dumps({"package": name, "state": "Owned", "scope": scope})
            )

    def test_missing_provenance_is_an_error(self):
        with self.assertRaises(RuntimeError):
            check.read_intent([], [], self.intent, Path(self.tmp.name) / "absent")

    def test_read_state_wires_the_intent_evaluation(self):
        library = Path(self.tmp.name) / "lib"
        library.mkdir()
        db = Path(self.tmp.name) / "skills-manager.db"
        conn = sqlite3.connect(db)
        conn.execute(
            "create table skills(name, central_path, content_hash, source_branch,"
            " source_revision, remote_revision, update_status)"
        )
        conn.commit()
        conn.close()
        canned = {
            "repo": {"skills_dir": str(library), "db_path": str(db)},
            "skills": [{"name": "q", "path": str(library / "q"), "deployed_to": ["claude_code"]}],
            "agents": [],
        }
        fake = lambda cmd, timeout=None, env=None: (
            json.dumps(canned[cmd[2]]) if cmd[0] == check.SM else "[]"
        )
        original = check.INTENT
        check.read_intent.__defaults__ = (self.intent, None)
        self.addCleanup(setattr, check.read_intent, "__defaults__", (original, None))
        state = check.read_state(
            {"agents": [], "plugins": []}, run=fake, updates=False, provenance=self.provenance
        )
        self.assertEqual(
            [(m["package"], m["harness"]) for m in state["intent"]["missing"]], [("q", "codex")]
        )
        keys = {
            key
            for kind, key, _ in check.findings(state, {"agents": [], "plugins": []})
            if kind == "intent"
        }
        self.assertIn("missing:q:codex", keys)

    def test_header_with_spacing_or_comment_is_read(self):
        text = self.intent.read_text().replace(
            '[[exception]]\npackage = "p"', '[[ exception ]]  # spaced\npackage = "p"  # note'
        )
        self.intent.write_text(text)
        read = check.read_blocks("exception", ("package", "harness", "kind"), self.intent)
        self.assertEqual([e["package"] for e in read], ["p", "gone"])

    def test_intent_imports_on_a_python_without_tomllib(self):
        import builtins

        real = builtins.__import__

        def no_tomllib(name, *args, **kwargs):
            if name == "tomllib":
                raise ModuleNotFoundError(name)
            return real(name, *args, **kwargs)

        builtins.__import__ = no_tomllib
        try:
            module = check.load_tool("intent")
        finally:
            builtins.__import__ = real
        self.assertIsNone(module.tomllib)
        self.assertTrue(callable(module.evaluate))

    def test_reuses_intent_evaluate_on_this_checks_inputs(self):
        skills = [
            {"name": "p", "deployed_to": ["claude_code", "codex"]},
            {"name": "q", "deployed_to": ["claude_code"]},
            {"name": "cand", "deployed_to": []},
        ]
        result = check.read_intent(
            skills, [{"package": "cand", "conclusion": None}], self.intent, self.provenance
        )
        state = {"errors": [], "skills": [], "roots": {}, "intent": result}
        got = sorted(
            key
            for kind, key, _ in check.findings(state, {"agents": [], "plugins": []})
            if kind == "intent"
        )
        self.assertEqual(got, ["missing:q:codex", "unexpected:p:codex", "unused:gone:codex"])


class DoubledPrefixTest(unittest.TestCase):
    def test_prefix_applied_twice_is_a_finding(self):
        state = {
            "errors": [],
            "skills": [],
            "roots": {},
            "library": {
                "hengyangds--x": {"content_hash": "h"},
                "hengyangds--hengyangds--x": {"content_hash": "h"},
                "duckdb--duckdb-docs": {"content_hash": "h"},
                "duckdb-docs": {"content_hash": "h"},
                "a--b--c": {"content_hash": "h"},
            },
        }
        self.assertEqual(
            check.findings(state, {"agents": [], "plugins": []}),
            [
                ("doubled_prefix", "a--b--c", "publisher prefix applied more than once"),
                (
                    "doubled_prefix",
                    "duckdb--duckdb-docs",
                    "publisher prefix applied more than once",
                ),
                (
                    "doubled_prefix",
                    "hengyangds--hengyangds--x",
                    "publisher prefix applied more than once",
                ),
            ],
        )
