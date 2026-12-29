import importlib.util
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parent.parent / "skills-audit" / "l2_runner.py"
RULE_SINCE = "20261229"
LIBRARY = os.path.expanduser("~/Library/Application Support/skills-manager/library/skills")


def rule_violations(cases):
    """Cases from RULE_SINCE on must not judge completeness by min_bytes alone."""
    out = []
    for c in cases:
        a = c.get("accept", {})
        runs = a.get("runs", [])
        for key in ("files", "also"):
            for fs in a.get(key, []):
                if fs.get("min_bytes", 0) and not (fs.get("contains") or fs.get("magic") or runs):
                    out.append(f"{c['package']}: {key} {fs['file']} has min_bytes without content")
        if a.get("min_bytes", 0):
            if "glob" in a and not (a.get("contains") or runs):
                out.append(f"{c['package']}: glob {a['glob']} has min_bytes without content")
            if "zip" in a and not (a.get("entries") or a.get("xml_contains") or runs):
                out.append(f"{c['package']}: zip {a['zip']} has min_bytes without content")
    return out


def template_violations(cases, library_root):
    """min_bytes must not exceed the smallest template the skill ships for a glob deliverable."""
    out = []
    root = Path(library_root)
    if not root.is_dir():
        return out
    for c in cases:
        a = c.get("accept", {})
        g, floor = a.get("glob"), a.get("min_bytes", 0)
        if not g or not floor:
            continue
        pkg = c["package"]
        dirs = [
            d
            for d in root.iterdir()
            if d.is_dir() and (d.name == pkg or d.name.endswith("--" + pkg))
        ]
        sizes = [
            p.stat().st_size
            for d in dirs
            for p in (d / "assets").glob("template*" + Path(g).suffix)
            if p.is_file()
        ]
        if sizes and floor > min(sizes):
            out.append(
                f"{pkg}: min_bytes {floor} exceeds the smallest shipped template {min(sizes)} bytes"
            )
    return out


def load(cases=()):
    tmp = tempfile.TemporaryDirectory()
    (Path(tmp.name) / "cases.json").write_text(json.dumps(list(cases)))
    os.environ["L2_BASE"] = tmp.name
    spec = importlib.util.spec_from_file_location("l2_runner", RUNNER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, tmp


class RateLimitedTest(unittest.TestCase):
    def setUp(self):
        self.mod, self.tmp = load()
        self.events = Path(self.tmp.name) / "events.jsonl"

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("L2_BASE", None)

    def write(self, *lines):
        self.events.write_text("".join(json.dumps(x) + "\n" for x in lines))

    def test_stderr_429(self):
        self.assertTrue(self.mod.rate_limited("HTTP 429 Too Many Requests", self.events))

    def test_error_event_with_rate_limit(self):
        self.write(
            {"type": "item.completed", "item": {"text": "no error"}},
            {"type": "turn.failed", "error": {"message": "rate limit reached"}},
        )
        self.assertTrue(self.mod.rate_limited("", self.events))

    def test_top_level_error_field(self):
        self.write({"type": "thread.started", "error": {"code": 429}})
        self.assertTrue(self.mod.rate_limited("", self.events))

    def test_ordinary_content_with_429_is_not_retried(self):
        self.write(
            {"type": "item.completed", "item": {"text": "port 429 was busy"}},
            {"type": "item.completed", "item": {"text": "rate limiter module"}},
        )
        self.assertFalse(self.mod.rate_limited("", self.events))

    def test_no_files(self):
        self.assertFalse(self.mod.rate_limited("", self.events))


class CaseKeyTest(unittest.TestCase):
    def setUp(self):
        self.mod, self.tmp = load([{"package": "answer-me-with-html", "prompt": "x"}])

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("L2_BASE", None)

    def test_prefixed_ledger_name_maps_to_case(self):
        self.assertEqual(self.mod.case_key("qingyuna--answer-me-with-html"), "answer-me-with-html")

    def test_case_name_maps_to_itself(self):
        self.assertEqual(self.mod.case_key("answer-me-with-html"), "answer-me-with-html")

    def test_unknown_name_is_none(self):
        self.assertIsNone(self.mod.case_key("nobody--missing-case"))


class PrefixAwareSkillTest(unittest.TestCase):
    def setUp(self):
        self.mod, self.tmp = load([{"package": "evaluation-methodology", "prompt": "x"}])

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("L2_BASE", None)

    def test_pattern_matches_prefixed_deployed_link(self):
        pats = self.mod.skill_patterns("evaluation-methodology")
        blob = "cat /Users/yheng/.codex/skills/wshobson--evaluation-methodology/SKILL.md"
        self.assertTrue(any(p.search(blob) for p in pats))

    def test_pattern_does_not_match_longer_name(self):
        pats = self.mod.skill_patterns("evaluation-methodology")
        blob = "skills/wshobson--evaluation-methodology-extra/SKILL.md"
        self.assertFalse(any(p.search(blob) for p in pats))

    def test_claude_skill_call_with_prefixed_name(self):
        t = Path(self.tmp.name) / "transcript.jsonl"
        t.write_text(
            json.dumps(
                {
                    "message": {
                        "content": [
                            {
                                "type": "tool_use",
                                "name": "Skill",
                                "input": {"skill": "wshobson--evaluation-methodology"},
                            }
                        ]
                    }
                }
            )
            + "\n"
        )
        loaded, hits = self.mod.claude_skill(str(t), "evaluation-methodology")
        self.assertTrue(loaded)
        self.assertEqual(hits, ["Skill(wshobson--evaluation-methodology)"])


class FailureDetailTest(unittest.TestCase):
    def setUp(self):
        self.mod, self.tmp = load([{"package": "demo", "prompt": "x"}])
        self.w = Path(self.mod.workdir("demo", "codex"))
        self.w.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("L2_BASE", None)

    def test_file_reports_bytes_and_every_missing_pattern(self):
        (self.w / "a.html").write_text("hello gateway")
        ok, msg = self.mod.check_file(
            str(self.w), {"file": "a.html", "contains": ["(?i)<svg", "gateway", "orders"]}
        )
        self.assertFalse(ok)
        self.assertIn("13 bytes", msg)
        self.assertIn("/(?i)<svg/", msg)
        self.assertIn("/orders/", msg)
        self.assertNotIn("/gateway/", msg)

    def test_glob_reports_each_file_reason(self):
        (self.w / "request-flow.html").write_text("gateway")
        self.mod.CASES["demo"]["accept"] = {
            "glob": "**/*.html",
            "min_bytes": 5000,
            "contains": ["(?i)<svg", "(?i)gateway|orders|search"],
        }
        ok, details = self.mod.check_accept("demo", "codex")
        self.assertFalse(ok)
        line = " ".join(details)
        self.assertIn("request-flow.html: 7 bytes < 5000", line)
        self.assertIn("missing /(?i)<svg/", line)
        self.assertNotIn("missing /(?i)gateway|orders|search/", line)


class RunsTest(unittest.TestCase):
    def setUp(self):
        self.mod, self.tmp = load([{"package": "demo", "prompt": "x"}])
        self.w = Path(self.mod.workdir("demo", "codex"))
        self.w.mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("L2_BASE", None)

    def accept(self, run):
        self.mod.CASES["demo"]["accept"] = {"runs": [run]}

    def test_exit_zero_passes(self):
        self.accept({"argv": [sys.executable, "-c", "import sys; sys.exit(0)"]})
        ok, details = self.mod.check_accept("demo", "codex")
        self.assertTrue(ok, details)

    def test_nonzero_fails_with_last_output_line(self):
        self.accept({"argv": [sys.executable, "-c", "import sys; print('bad thing'); sys.exit(3)"]})
        ok, details = self.mod.check_accept("demo", "codex")
        self.assertFalse(ok)
        self.assertIn("exit 3", " ".join(details))
        self.assertIn("bad thing", " ".join(details))

    def test_work_placeholder_is_the_work_directory(self):
        (self.w / "index.html").write_text("x")
        self.accept(
            {
                "argv": [
                    sys.executable,
                    "-c",
                    "import os, sys; sys.exit(0 if os.path.isfile(sys.argv[1]) else 1)",
                    "{work}/index.html",
                ]
            }
        )
        ok, details = self.mod.check_accept("demo", "codex")
        self.assertTrue(ok, details)

    def test_skill_cwd_resolves_library_package(self):
        lib = Path(self.tmp.name) / "lib"
        (lib / "pub--demo" / "scripts").mkdir(parents=True)
        self.mod.LIBRARY_ROOT = str(lib)
        self.accept(
            {
                "argv": [
                    sys.executable,
                    "-c",
                    "import os, sys; sys.exit(0 if os.path.isdir('scripts') else 1)",
                ],
                "cwd": "skill",
            }
        )
        ok, details = self.mod.check_accept("demo", "codex")
        self.assertTrue(ok, details)

    def test_missing_skill_directory_fails(self):
        self.mod.LIBRARY_ROOT = str(Path(self.tmp.name) / "absent")
        self.accept({"argv": [sys.executable, "-c", "pass"], "cwd": "skill"})
        ok, details = self.mod.check_accept("demo", "codex")
        self.assertFalse(ok)
        self.assertIn("skill directory not found", " ".join(details))


class CommittedCasesRuleTest(unittest.TestCase):
    def test_fixture_rule(self):
        bad = {"package": "x", "accept": {"glob": "**/*.html", "min_bytes": 5000}}
        good = {
            "package": "y",
            "accept": {"glob": "**/*.html", "min_bytes": 500, "contains": ["(?i)<svg"]},
        }
        self.assertEqual(len(rule_violations([bad])), 1)
        self.assertEqual(rule_violations([good]), [])

    def test_fixture_template_bound(self):
        with tempfile.TemporaryDirectory() as d:
            assets = Path(d) / "pub--demo" / "assets"
            assets.mkdir(parents=True)
            (assets / "template.html").write_bytes(b"x" * 100)
            cases = [
                {
                    "package": "demo",
                    "accept": {"glob": "**/*.html", "min_bytes": 500, "contains": ["x"]},
                }
            ]
            self.assertEqual(len(template_violations(cases, d)), 1)
            cases[0]["accept"]["min_bytes"] = 100
            self.assertEqual(template_violations(cases, d), [])

    def test_committed_batches_since_rule(self):
        for path in sorted(RUNNER.parent.glob("l2-*/cases.json")):
            m = re.match(r"l2-(\d{8})", path.parent.name)
            if not m or m.group(1) < RULE_SINCE:
                continue
            cases = json.loads(path.read_text())
            self.assertEqual(rule_violations(cases), [], path.parent.name)
            self.assertEqual(template_violations(cases, LIBRARY), [], path.parent.name)


if __name__ == "__main__":
    unittest.main()
