"""Tests for derive-opencode-allowlist.py and its shared expected-set helper.
Run with any Python 3.11 or later:
  python3 -I -B -m unittest discover -s tools -p 'test_*.py'
"""

import contextlib
import importlib.util
import io
import json
import tempfile
import types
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


def expected_loader(expected):
    """A stand-in for load_check whose expected opencode skill set is fixed."""
    return types.SimpleNamespace(read_state=lambda config, updates=True: {"errors": []},
                                 expected_opencode_skills=lambda state, config: set(expected))


class Rules(unittest.TestCase):
    def test_deny_all_first_then_sorted_allows(self):
        rules = derive.allowlist({"zeta", "alpha"})
        self.assertEqual(list(rules.items()), [("*", "deny"), ("alpha", "allow"), ("zeta", "allow")])

    def test_changes_names_added_removed_and_changed(self):
        current = {"*": "deny", "keep": "allow", "stale": "allow", "flip": "deny"}
        wanted = {"*": "deny", "keep": "allow", "fresh": "allow", "flip": "allow"}
        self.assertEqual(derive.changes(current, wanted), (["fresh"], ["stale"], ["flip"], False))

    def test_same_rules_in_another_order_are_reported(self):
        current = {"a": "allow", "*": "deny"}
        wanted = {"*": "deny", "a": "allow"}
        self.assertEqual(derive.changes(current, wanted), ([], [], [], True))

    def test_render_touches_only_permission_skill(self):
        text = json.dumps({"model": "x", "permission": {"skill": {"*": "deny", "old": "allow"}},
                           "plugins": ["a"]}, indent=2) + "\n"
        out = derive.render(text, {"*": "deny", "new": "allow"})
        before, after = json.loads(text), json.loads(out)
        self.assertEqual(after["permission"]["skill"], {"*": "deny", "new": "allow"})
        before["permission"]["skill"] = after["permission"]["skill"]
        self.assertEqual(before, after)
        self.assertEqual(out, json.dumps(after, indent=2) + "\n")

    def test_missing_permission_object_is_rejected(self):
        with self.assertRaises(ValueError):
            derive.current_rules('{"model": "x"}')

    def test_string_skill_shorthand_is_replaced_as_empty(self):
        self.assertEqual(derive.current_rules('{"permission": {"skill": "deny"}}'), {})

    def test_object_skill_rules_are_returned(self):
        rules = {"*": "deny", "a": "allow"}
        self.assertEqual(derive.current_rules(json.dumps({"permission": {"skill": rules}})), rules)


class Apply(unittest.TestCase):
    def use_loader(self, expected):
        original = derive.load_check
        derive.load_check = lambda: expected_loader(expected)
        self.addCleanup(setattr, derive, "load_check", original)

    def run_main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = derive.main(list(argv))
        return code, out.getvalue()

    def test_apply_writes_canonical_order_and_keeps_other_keys(self):
        self.use_loader({"b", "a"})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "opencode.json"
            path.write_text(json.dumps({"model": "x", "permission": {"skill": "deny"}}, indent=4), encoding="utf-8")
            self.assertEqual(self.run_main("--file", str(path), "--apply")[0], 0)
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(list(data["permission"]["skill"].items()),
                             [("*", "deny"), ("a", "allow"), ("b", "allow")])
            self.assertEqual(data["model"], "x")
            self.assertFalse(Path(str(path) + ".tmp").exists())
            code, out = self.run_main("--file", str(path))
            self.assertEqual(code, 0)
            self.assertIn("already matches", out)

    def test_reordered_rules_are_not_report_as_matching(self):
        self.use_loader({"a"})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "opencode.json"
            path.write_text(json.dumps({"permission": {"skill": {"a": "allow", "*": "deny"}}}), encoding="utf-8")
            code, out = self.run_main("--file", str(path))
            self.assertEqual(code, 0)
            self.assertIn("reorder", out)
            self.assertEqual(self.run_main("--file", str(path), "--apply")[0], 0)
            rules = json.loads(path.read_text(encoding="utf-8"))["permission"]["skill"]
            self.assertEqual(list(rules.items()), [("*", "deny"), ("a", "allow")])

    def test_missing_permission_fails_both_modes(self):
        self.use_loader({"a"})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "opencode.json"
            path.write_text('{"model": "x"}', encoding="utf-8")
            for extra in ((), ("--apply",)):
                self.assertEqual(self.run_main("--file", str(path), *extra)[0], 1)


class Derived(unittest.TestCase):
    def test_expected_is_deployed_enabled_plugin_and_declared_extra(self):
        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp)
            for name in ("p1", "p2"):
                (plugin / "skills" / name).mkdir(parents=True)
                (plugin / "skills" / name / "SKILL.md").write_text("x")
            state = {"skills": [{"name": "a", "dir": "a-dir", "deployed_to": ["opencode"]},
                                {"name": "b", "dir": "b-dir", "deployed_to": ["claude_code"]}],
                     "opencode": {"enabled": {"superpowers"},
                                  "packages": {"superpowers": ("7.1.0", plugin), "other": ("1", plugin)}}}
            config = {"plugins": ["superpowers"], "opencode_allow_extra": {"extra": "r"}}
            self.assertEqual(check.expected_opencode_skills(state, config), {"a-dir", "p1", "p2", "extra"})

    def test_disabled_plugin_skills_are_not_expected(self):
        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp)
            (plugin / "skills" / "p1").mkdir(parents=True)
            (plugin / "skills" / "p1" / "SKILL.md").write_text("x")
            state = {"skills": [{"name": "a", "dir": "a-dir", "deployed_to": ["opencode"]}],
                     "opencode": {"enabled": set(), "packages": {"superpowers": ("7.1.0", plugin)}}}
            self.assertEqual(check.expected_opencode_skills(state, {"plugins": ["superpowers"]}), {"a-dir"})

    def test_missing_opencode_state_has_no_expected_skills(self):
        self.assertEqual(check.expected_opencode_skills({"skills": [], "errors": []}, {"plugins": []}), set())


if __name__ == "__main__":
    unittest.main()
