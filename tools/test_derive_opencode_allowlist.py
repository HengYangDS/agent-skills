"""Tests for derive-opencode-allowlist.py and its shared expected-set helper.
Run with any Python 3.11 or later:
  python3 -I -B -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


derive = load("derive_opencode_allowlist", "derive-opencode-allowlist.py")
check = load("skills_consistency", "skills-consistency.py")


class Rules(unittest.TestCase):
    def test_deny_all_first_then_sorted_allows(self):
        rules = derive.allowlist({"zeta", "alpha"})
        self.assertEqual(list(rules.items()), [("*", "deny"), ("alpha", "allow"), ("zeta", "allow")])

    def test_changes_names_added_removed_and_changed(self):
        current = {"*": "deny", "keep": "allow", "stale": "allow", "flip": "deny"}
        wanted = {"*": "deny", "keep": "allow", "fresh": "allow", "flip": "allow"}
        self.assertEqual(derive.changes(current, wanted), (["fresh"], ["stale"], ["flip"]))

    def test_render_touches_only_permission_skill(self):
        text = json.dumps({"model": "x", "permission": {"skill": {"*": "deny", "old": "allow"}},
                           "plugins": ["a"]}, indent=2) + "\n"
        out = derive.render(text, {"*": "deny", "new": "allow"})
        before, after = json.loads(text), json.loads(out)
        self.assertEqual(after["permission"]["skill"], {"*": "deny", "new": "allow"})
        before["permission"]["skill"] = after["permission"]["skill"]
        self.assertEqual(before, after)
        self.assertEqual(out, json.dumps(after, indent=2) + "\n")


class Derived(unittest.TestCase):
    def test_expected_is_deployed_plugin_and_declared_extra(self):
        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp)
            for name in ("p1", "p2"):
                (plugin / "skills" / name).mkdir(parents=True)
                (plugin / "skills" / name / "SKILL.md").write_text("x")
            state = {"skills": [{"name": "a", "dir": "a-dir", "deployed_to": ["opencode"]},
                                {"name": "b", "dir": "b-dir", "deployed_to": ["claude_code"]}],
                     "opencode": {"packages": {"superpowers": ("7.1.0", plugin), "other": ("1", plugin)}}}
            config = {"plugins": ["superpowers"], "opencode_allow_extra": {"extra": "r"}}
            self.assertEqual(check.expected_opencode_skills(state, config), {"a-dir", "p1", "p2", "extra"})

    def test_missing_opencode_state_has_no_expected_skills(self):
        self.assertEqual(check.expected_opencode_skills({"skills": [], "errors": []}, {"plugins": []}), set())


if __name__ == "__main__":
    unittest.main()
