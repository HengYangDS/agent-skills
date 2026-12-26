import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parent.parent / "skills-audit" / "l2_runner.py"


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


if __name__ == "__main__":
    unittest.main()
