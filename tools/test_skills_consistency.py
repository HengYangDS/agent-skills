"""Tests for skills-consistency.py. Run with any Python 3.11 or later:
  python3 -I -m unittest discover -s <this folder> -p 'test_skills_consistency.py'
(-I keeps the user site out; the test loads the script by path itself.)
"""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import sqlite3
import tempfile
import time
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "skills_consistency", Path(__file__).resolve().with_name("skills-consistency.py"))
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)

CONFIG = {"agents": ["claude_code", "hermes", "opencode"], "plugins": ["superpowers"],
          "opencode_allow_extra": {"customize-opencode": "vendor built-in"}}


def write_skill(folder, name):
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f"---\nname: {name}\n---\nbody\n")


class Journey(unittest.TestCase):
    """One host in a temporary folder, read through scan() and judged by findings()."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(os.path.realpath(self.tmp.name))
        self.library = base / "library"
        for folder, name in (("gh", "gh"), ("ideation", "creative-ideation"), ("pdf-2", "pdf"),
                             ("notion-meeting-intelligence", "notion-meeting-prep"), ("old", "old")):
            write_skill(self.library / folder, name)
        claude, hermes, other = base / "claude", base / "hermes", base / "grok"
        claude.mkdir(); hermes.mkdir(); other.mkdir()
        os.symlink(self.library / "gh", claude / "gh")
        os.symlink(self.library / "pdf-2", claude / "pdf")  # deployed under another name: still pdf-2
        os.symlink(self.library / "old", claude / "old")
        os.symlink(base / "gone", claude / "dead")
        write_skill(claude / "hand-made", "hand-made")
        (hermes / "creative").mkdir()
        os.symlink(self.library / "ideation", hermes / "creative" / "creative-ideation")
        write_skill(hermes / "devops" / "seeded", "seeded")
        write_skill(hermes / "research" / "from-hub", "from-hub")
        write_skill(hermes / "research" / "stray", "stray")
        os.symlink(base / "elsewhere", hermes / "seeded")  # a bundled name excuses folders, not links
        (base / "elsewhere").mkdir()
        os.symlink(self.library / "gh", other / "gh")
        plugin = base / "superpowers"
        write_skill(plugin / "skills" / "brainstorming", "brainstorming")
        self.state = {
            "errors": [],
            "skills": [{"name": "gh", "dir": "gh", "deployed_to": ["claude_code", "opencode"]},
                       {"name": "creative-ideation", "dir": "ideation", "deployed_to": ["hermes", "claude_code"]},
                       {"name": "pdf", "dir": "pdf-2", "deployed_to": ["claude_code"]},
                       {"name": "notion-meeting-prep", "dir": "notion-meeting-intelligence", "deployed_to": ["opencode"]}],
            "roots": {"claude_code": check.scan(claude, self.library), "hermes": check.scan(hermes, self.library),
                      "grok": check.scan(other, self.library)},
            "hermes_native": ({"seeded"}, {"research/from-hub"}),
            "opencode": {"rules": [("*", "deny"), ("gh", "allow"), ("notion-meeting-prep", "allow"), ("old", "allow"),
                                   ("customize-opencode", "allow")],
                         "enabled": {"superpowers"}, "packages": {"superpowers": ("7.1.0", plugin)}},
            "plugins": {"claude_code": {"superpowers": ("7.1.0", True)}, "hermes": {"superpowers": ("7.0.0", True)},
                        "opencode": {"superpowers": ("7.1.0", True)}},
            "hub": [("from-hub", "up_to_date"), ("creative-ideation", "invalid_install")],
            "updates": [("gh", "update_available", "2f28d66fec4786d7", None), ("pdf", "up_to_date", "x", None),
                        ("box", "error", None, "clone failed")],
        }

    def tearDown(self):
        self.tmp.cleanup()

    def test_every_kind_once(self):
        self.state["errors"] = [("codex root", "not found")]
        got = {(kind, key) for kind, key, _ in check.findings(self.state, CONFIG)}
        self.assertEqual(got, {
            ("read_error", "codex root"),
            ("missing_link", "claude_code:ideation"),
            ("extra_link", "claude_code:old"),
            ("broken_link", "claude_code:dead"),
            ("unmanaged", "claude_code:hand-made"),
            ("unmanaged", "hermes:research/stray"),
            ("unmanaged", "hermes:seeded"),
            ("other_agent", "grok:gh"),
            ("allow_missing", "brainstorming"),
            ("allow_missing", "notion-meeting-intelligence"),  # opencode names a skill by its folder
            ("allow_stale", "notion-meeting-prep"),
            ("allow_stale", "old"),
            ("plugin", "superpowers"),
            ("hermes_hub", "creative-ideation"),
            ("update", "gh@2f28d66fec47"),
            ("check_error", "box"),
        })

    def test_clean_host_has_no_finding(self):
        gh = [entry for entry in self.state["roots"]["claude_code"] if entry[0] == "gh"]
        state = {"errors": [], "skills": [{"name": "gh", "dir": "gh", "deployed_to": ["claude_code"]}],
                 "roots": {"claude_code": gh}}
        self.assertEqual(check.findings(state, CONFIG), [])

    def test_last_matching_rule_and_wildcards(self):
        rules = [("*", "deny"), ("notion-*", "allow"), ("notion-old", "deny")]
        self.assertEqual(check.effect(rules, "notion-meeting-intelligence"), "allow")
        self.assertEqual(check.effect(rules, "notion-old"), "deny")
        self.assertEqual(check.effect(rules, "gh"), "deny")
        self.state["opencode"]["rules"] = [("*", "deny"), ("notion-*", "allow"), ("*", "allow")]
        kinds = {kind for kind, _, _ in check.findings(self.state, CONFIG)}
        self.assertIn("allow_open", kinds)
        self.assertNotIn("allow_stale", kinds)

    def test_plugin_spec_names_are_exact(self):
        self.assertEqual(check.package_name("superpowers@git+https://github.com/obra/superpowers.git#v7.1.0"), "superpowers")
        self.assertEqual(check.package_name("@dietrichgebert/ponytail"), "ponytail")
        self.assertEqual(check.package_name("superpowers-chrome@1.0.0"), "superpowers-chrome")
        self.assertEqual(check.package_name({"package": "@scope/x@2"}), "x")

    def test_baseline_silences_and_reports_unseen(self):
        found = check.findings(self.state, CONFIG)
        accepted = [{"finding": "update:gh@*", "reason": "r"}, {"finding": "extra_link:codex:x", "reason": "r"}]
        new, old, unseen = check.judge(found, accepted)
        self.assertEqual([k for _, k, _ in old], ["gh@2f28d66fec47"])
        self.assertNotIn("gh@2f28d66fec47", [k for _, k, _ in new])
        self.assertEqual(unseen, ["extra_link:codex:x"])


class Reading(unittest.TestCase):
    """The readers, fed canned command output."""

    def test_missing_root_is_a_read_error(self):
        tmp = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(lambda: [p.rmdir() for p in (tmp / "lib", tmp)])
        (tmp / "lib").mkdir()
        canned = {"repo": {"skills_dir": str(tmp / "lib"), "db_path": "-"},
                  "skills": [{"name": "gh", "path": str(tmp / "lib" / "gh"), "deployed_to": ["claude_code"]}],
                  "agents": [{"key": "claude_code", "skills_dir": str(tmp / "absent")}]}
        fake = lambda cmd, timeout=None, env=None: (json.dumps(canned[cmd[2]]) if cmd[0] == check.SM else "[]")
        state = check.read_state({"agents": ["claude_code"], "plugins": []}, run=fake, updates=False)
        self.assertIn(("claude_code root", "not found"), state["errors"])

    def test_hub_table_with_colour_and_wrong_count(self):
        table = ("│ Name │ Source │ Status │\n│ \x1b[1;36mexcalidraw\x1b[0m │ official │ up_to_date │\n"
                 "│ creative-ideation │ official │ invalid_install │\n0 update(s) available across {} checked skill(s)\n")
        self.assertEqual(check.read_hub(lambda cmd, timeout=None, env=None: table.format(2)),
                         [("excalidraw", "up_to_date"), ("creative-ideation", "invalid_install")])
        with self.assertRaises(RuntimeError):
            check.read_hub(lambda cmd, timeout=None, env=None: table.format(7))

    def test_timeout_kills_the_whole_group(self):
        marker = Path(tempfile.mkdtemp()) / "late"
        self.addCleanup(lambda: (marker.unlink(missing_ok=True), marker.parent.rmdir()))
        with self.assertRaises(RuntimeError):
            check.run(["sh", "-c", f"(sleep 2; touch {marker}) & sleep 2"], timeout=1)
        time.sleep(2.5)
        self.assertFalse(marker.exists())

    def test_unreadable_manager_exits_one(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump(CONFIG, handle)
        self.addCleanup(os.unlink, handle.name)
        original = check.read_state
        check.read_state = lambda config, updates=True: (_ for _ in ()).throw(RuntimeError("no manager"))
        self.addCleanup(setattr, check, "read_state", original)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check.main(["--config", handle.name, "--no-updates"]), 1)


class Revisions(unittest.TestCase):
    def setUp(self):
        self.folder = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.folder)
        self.db_path = self.folder / "skills-manager.db"
        db = sqlite3.connect(self.db_path)
        db.execute("create table skills(name, remote_revision)")
        db.execute("insert into skills values ('gh', 'r1')")
        db.commit(); db.close()

    def test_reads_revisions(self):
        self.assertEqual(check.read_revisions(str(self.db_path)), {"gh": "r1"})
        with self.assertRaises(sqlite3.OperationalError):
            check.read_revisions(str(self.folder / "absent.db"))

    def test_falls_back_to_immutable_when_read_only_open_fails(self):
        real = sqlite3.connect
        opened = []

        class FailingExecute:
            def __init__(self, conn):
                self.conn = conn
            def execute(self, *args):
                raise sqlite3.OperationalError("unable to open database file")
            def close(self):
                self.conn.close()

        def connect(path, uri=False):
            opened.append(path)
            conn = real(path, uri=uri)
            return conn if "immutable=1" in path else FailingExecute(conn)

        original = check.sqlite3.connect
        check.sqlite3.connect = connect
        self.addCleanup(setattr, check.sqlite3, "connect", original)
        self.assertEqual(check.read_revisions(str(self.db_path)), {"gh": "r1"})
        self.assertEqual([p.rsplit("?", 1)[1] for p in opened], ["mode=ro", "mode=ro&immutable=1"])

if __name__ == "__main__":
    unittest.main()
