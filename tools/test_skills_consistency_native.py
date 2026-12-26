"""Tests for the native skill-list readers of skills-consistency.py:
  python3 -I -m unittest discover -s <this folder> -p 'test_skills_consistency_native.py'
(-I keeps the user site out; the test loads the script by path itself.)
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


EMPTY_PROVENANCE = tempfile.mkdtemp(
    prefix="provenance-"
)  # read_state never reads the real home's lineage


def write_skill(folder, name):
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f"---\nname: {name}\n---\nbody\n")


class NativeCatalog(unittest.TestCase):
    """Each harness's own skill list, from canned output of its command."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(os.path.realpath(self.tmp.name)) / "skills"
        for folder, name in (("gh", "gh"), ("hidden", "hidden"), ("renamed", "other")):
            write_skill(self.root / folder, name)
        (self.root / "hidden" / "agents").mkdir()
        (self.root / "hidden" / "agents" / "openai.yaml").write_text(
            "policy:\n  allow_implicit_invocation: false\n"
        )
        self.entries = [
            ("gh", "library", "gh"),
            ("hidden", "library", "hidden"),
            ("renamed", "library", "renamed"),
            ("cats/seeded", "folder", None),
        ]

    def test_codex_lists_by_path_and_excuses_manual_only_packages(self):
        block = (
            "<skills_instructions>\n### Skill roots\n- `r0` = `{root}`\n- `r1` = `/elsewhere`\n"
            "### Available skills\n- gh: (file: r0/gh/SKILL.md)\n"
            "- other: (file: r0/renamed/SKILL.md)\n"
            "- bird: (file: r0/bird/nested/SKILL.md)\n- far: (file: r1/far/SKILL.md)\n"
            "</skills_instructions>"
        )
        items = [
            {
                "role": "developer",
                "content": [{"type": "input_text", "text": block.format(root=self.root)}],
            }
        ]

        def run(cmd, timeout=None, env=None):
            return json.dumps(items)

        self.assertEqual(
            check.codex_catalog(run, self.root, self.entries), ({"gh", "renamed"}, {"hidden"})
        )
        with self.assertRaises(RuntimeError):
            check.codex_catalog(lambda cmd, timeout=None, env=None: "[]", self.root, self.entries)

    def test_codex_maps_renamed_links_and_allows_zero_skills(self):
        block = (
            "<skills_instructions>\n- `r0` = `{root}`\n"
            "- other: (file: r0/renamed/SKILL.md)\n</skills_instructions>"
        )
        items = [
            {
                "role": "developer",
                "content": [{"type": "input_text", "text": block.format(root=self.root)}],
            }
        ]

        def run(cmd, timeout=None, env=None):
            return json.dumps(items)

        entries = [("renamed", "library", "pdf-2")]
        self.assertEqual(check.codex_catalog(run, self.root, entries), ({"pdf-2"}, set()))
        empty = f"<skills_instructions>\n- `r0` = `{self.root}`\n</skills_instructions>"

        def run(cmd, timeout=None, env=None):
            return json.dumps([{"content": [{"text": empty}]}])

        self.assertEqual(check.codex_catalog(run, self.root, entries), (set(), set()))
        odd = "<skills_instructions>\n- `r0` = `/x`\n- gh (file: r0/gh.md)\n</skills_instructions>"

        def run(cmd, timeout=None, env=None):
            return json.dumps([{"content": [{"text": odd}]}])

        with self.assertRaises(RuntimeError):
            check.codex_catalog(run, self.root, entries)

    def test_hermes_lists_by_front_matter_name_and_checks_its_own_count(self):
        table = (
            "┃ Name ┃ Category ┃ Source ┃ Trust ┃ Status ┃\n"
            "│ gh │ │ local │ local │ enabled │\n"
            "│ other │ │ local │ local │ enabled │\n"
            "│ seeded │ │ builtin │ local │ enabled │\n"
            "│ far │ │ external │ local │ enabled │\n"
            "1 hub-installed, 1 builtin, 2 local — 4 enabled shown\n"
        )

        def run(cmd, timeout=None, env=None):
            return table

        self.assertEqual(
            check.hermes_catalog(run, self.root, self.entries), ({"gh", "renamed"}, set())
        )
        by_dir = table.replace("│ other │", "│ renamed │")

        def run(cmd, timeout=None, env=None):
            return by_dir

        self.assertEqual(
            check.hermes_catalog(run, self.root, self.entries), ({"gh", "renamed"}, set())
        )
        for broken in (
            table.replace("4 enabled shown", "7 enabled shown"),
            table.replace("other", "oth…"),
        ):
            with self.assertRaises(RuntimeError):
                check.hermes_catalog(
                    lambda cmd, timeout=None, env=None, value=broken: value,
                    self.root,
                    self.entries,
                )

    def test_deployed_but_not_listed_is_a_finding(self):
        state = {
            "errors": [],
            "roots": {},
            "native": {"codex": ({"gh"}, {"hidden"})},
            "skills": [
                {"name": "gh", "dir": "gh", "deployed_to": ["codex"]},
                {"name": "hidden", "dir": "hidden", "deployed_to": ["codex"]},
                {"name": "gone", "dir": "gone", "deployed_to": ["codex"]},
                {"name": "pdf", "dir": "pdf-2", "deployed_to": ["hermes"]},
            ],
        }
        self.assertEqual(
            check.findings(state, {"agents": ["codex"], "plugins": []}),
            [("native_missing", "codex:gone", "deployed, not in the harness's own skill list")],
        )


class NativeWiring(unittest.TestCase):
    """read_state asks a harness for its skill list only when intent declares it."""

    def test_undeclared_harness_is_not_queried(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(os.path.realpath(tmp))
            library = base / "lib"
            library.mkdir()
            roots = {key: base / key for key in ("claude_code", "codex", "hermes")}
            for path in roots.values():
                path.mkdir()
            db = base / "skills-manager.db"
            conn = sqlite3.connect(db)
            conn.execute(
                "create table skills(name, central_path, content_hash, source_branch,"
                " source_revision, remote_revision, update_status)"
            )
            conn.commit()
            conn.close()
            canned = {
                ("repo",): {"skills_dir": str(library), "db_path": str(db)},
                ("skills",): [],
                ("agents",): [{"key": key, "skills_dir": str(path)} for key, path in roots.items()],
                ("claude",): [],
            }
            called = []

            def fake(cmd, timeout=None, env=None):
                called.append(cmd)
                if cmd[0] == check.SM:
                    return json.dumps(canned[(cmd[2],)])
                if cmd[:2] == ["claude", "plugin"]:
                    return "[]"
                raise RuntimeError("undeclared harness was queried: " + " ".join(cmd))

            state = check.read_state(
                {"agents": ["claude_code"], "plugins": []},
                run=fake,
                updates=False,
                provenance=EMPTY_PROVENANCE,
            )
            self.assertEqual(state["native"], {})
            self.assertEqual(state["errors"], [])
            self.assertFalse([cmd for cmd in called if cmd[0] in ("codex", "hermes")])

    def test_findings_skip_native_lists_of_undeclared_harnesses(self):
        state = {
            "errors": [],
            "roots": {},
            "native": {"codex": (set(), set())},
            "skills": [{"name": "gh", "dir": "gh", "deployed_to": ["codex"]}],
        }
        self.assertEqual(check.findings(state, {"agents": ["claude_code"], "plugins": []}), [])


if __name__ == "__main__":
    unittest.main()
