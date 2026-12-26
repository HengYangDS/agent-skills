"""Tests for roster.py:
  python3 -I -m unittest discover -s <this folder> -p 'test_roster.py'
(-I keeps the user site out; the test loads the script by path itself.)
"""

import contextlib
import importlib.util
import io
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SPEC = importlib.util.spec_from_file_location(
    "roster", Path(__file__).resolve().with_name("roster.py")
)
roster = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(roster)


def write_skill(folder, name):
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f"---\nname: {name}\n---\nbody\n")


class Fixture(unittest.TestCase):
    """A temporary host: four library packages, four lineage records, pins and evidence."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(os.path.realpath(self.tmp.name))
        self.library = base / "skills"
        for name in ("a-upstream", "b-owned", "c-legacy", "e-none"):
            write_skill(self.library / name, name)
        self.consistency = roster.load()
        hashes = {
            n: self.consistency.tree_hash(self.library / n)
            for n in ("a-upstream", "b-owned", "e-none")
        }
        self.hashes = hashes
        self.rev1, self.rev2, self.rev3 = "1" * 40, "2" * 40, "3" * 40
        db_path = base / "skills-manager.db"
        db = sqlite3.connect(db_path)
        db.execute(
            "create table skills(name, central_path, content_hash, source_branch,"
            " source_revision, remote_revision, update_status)"
        )
        db.executemany(
            "insert into skills values (?,?,?,?,?,?,?)",
            [
                (
                    "a-upstream",
                    str(self.library / "a-upstream"),
                    hashes["a-upstream"],
                    "v1.0.0",
                    self.rev1,
                    self.rev1,
                    "up_to_date",
                ),
                (
                    "b-owned",
                    str(self.library / "b-owned"),
                    hashes["b-owned"],
                    None,
                    self.rev2,
                    self.rev3,
                    "update_available",
                ),
                (
                    "c-legacy",
                    str(self.library / "c-legacy"),
                    "0" * 64,
                    None,
                    None,
                    None,
                    "up_to_date",
                ),
                (
                    "e-none",
                    str(self.library / "e-none"),
                    hashes["e-none"],
                    None,
                    None,
                    None,
                    "up_to_date",
                ),
            ],
        )
        db.commit()
        db.close()
        repo_status = {"skills_dir": str(self.library), "db_path": str(db_path)}
        listed = [
            {
                "name": "a-upstream",
                "path": str(self.library / "a-upstream"),
                "enabled": True,
                "source_type": "git",
                "source_ref": "https://example.test/up",
                "description": "Audit user interfaces for accessibility",
                "tags": ["testing-review"],
                "deployed_to": ["claude_code", "codex", "hermes"],
            },
            {
                "name": "b-owned",
                "path": str(self.library / "b-owned"),
                "enabled": True,
                "source_type": "git",
                "source_ref": "https://example.test/personal",
                "description": "Maintain a project",
                "tags": [],
                "deployed_to": ["claude_code", "codex"],
            },
            {
                "name": "c-legacy",
                "path": str(self.library / "c-legacy"),
                "enabled": True,
                "source_type": "local",
                "source_ref": "/src/c",
                "description": "Legacy helper",
                "tags": ["legacy"],
                "deployed_to": [],
            },
            {
                "name": "e-none",
                "path": str(self.library / "e-none"),
                "enabled": True,
                "source_type": "local",
                "source_ref": "/src/e",
                "description": "Email triage for the inbox",
                "tags": [],
                "deployed_to": [],
            },
        ]

        def fake(cmd, timeout=None, env=None):
            return json.dumps(repo_status if cmd[2] == "repo" else listed)

        self.library_rows = roster.read_library(self.consistency, fake)
        self.provenance = base / "provenance"
        self.write_lineage(
            "a-upstream",
            {
                "package": "a-upstream",
                "state": "Upstream",
                "scope": "portable",
                "license_spdx": "MIT",
                "observed_at_utc": "2026-12-17T00:00:00Z",
                "publisher_url": "https://example.test/up",
                "publisher_subpath": "skills/a-upstream",
                "publisher_pin": "v1.0.0",
            },
        )
        self.write_lineage(
            "b-owned",
            {
                "package": "b-owned",
                "state": "Owned",
                "scope": "bound",
                "license_spdx": "unknown",
                "observed_at_utc": "2026-12-17T00:00:00Z",
                "owned_reason": "Upstream unusable here",
                "no_upstream_evidence": "Requires a CLI absent on this host",
            },
        )
        self.write_lineage(
            "c-legacy", {"package_name": "c-legacy", "publisher": {"repository": "x/y"}}
        )
        self.write_lineage(
            "d-outside",
            {
                "package": "d-outside",
                "state": "Upstream",
                "scope": "portable",
                "license_spdx": "Apache-2.0",
                "publisher_url": "https://example.test/d",
                "publisher_subpath": "",
                "publisher_pin": "v2",
            },
        )
        self.lineage = roster.read_lineage(self.provenance)
        self.pins = [
            {
                "package": "a-upstream",
                "branch": "v1.0.0",
                "revision": self.rev1,
                "since": "2026-12-17",
            },
            {"package": "b-owned", "branch": "v0", "revision": "9" * 40, "since": "2026-12-17"},
        ]
        self.evidence = [
            {
                "package": "a-upstream",
                "harness": "claude_code",
                "revision": hashes["a-upstream"],
                "state": "pending",
                "since": "2026-12-18",
                "layer": "L2",
                "due": "2026-12-24",
            },
            {
                "package": "a-upstream",
                "harness": "codex",
                "revision": hashes["a-upstream"],
                "state": "passed",
                "since": "2026-12-10",
            },
            {
                "package": "a-upstream",
                "harness": "hermes",
                "revision": hashes["a-upstream"],
                "state": "failed",
                "since": "2026-12-12",
                "reason": "trigger misses",
            },
            {
                "package": "b-owned",
                "harness": "claude_code",
                "revision": "0" * 64,
                "state": "pending",
                "since": "2026-12-01",
            },
            {
                "package": "b-owned",
                "harness": "claude_code",
                "revision": hashes["b-owned"],
                "state": "pending",
                "since": "2026-12-15",
            },
            {
                "package": "b-owned",
                "harness": "codex",
                "revision": hashes["b-owned"],
                "state": "failed",
                "since": "2026-12-16",
                "reason": "requires plugin-eval",
            },
        ]
        self.candidates = [
            {
                "package": "d-outside",
                "by": "2027-01-17",
                "conclusion": None,
                "note": "kept for later",
            }
        ]
        self.items = roster.rows(
            self.library_rows, self.lineage, self.pins, self.evidence, self.candidates
        )
        self.by_name = {item["package"]: item for item in self.items}

    def write_lineage(self, name, record):
        folder = self.provenance / name
        folder.mkdir(parents=True)
        (folder / "lineage.json").write_text(json.dumps(record))


class Rows(Fixture):
    def test_union_of_library_and_lineage(self):
        self.assertEqual(
            [i["package"] for i in self.items],
            ["a-upstream", "b-owned", "c-legacy", "d-outside", "e-none"],
        )
        self.assertTrue(self.by_name["a-upstream"]["in_library"])
        self.assertTrue(self.by_name["d-outside"]["lineage"])
        self.assertFalse(self.by_name["d-outside"]["in_library"])
        self.assertFalse(self.by_name["c-legacy"]["lineage"])
        self.assertTrue(self.by_name["c-legacy"]["legacy_record"])
        self.assertFalse(self.by_name["e-none"]["lineage_record"])

    def test_content_and_upstream_flags(self):
        self.assertIs(self.by_name["a-upstream"]["content_ok"], True)
        self.assertEqual(self.by_name["a-upstream"]["upstream_state"], "current")
        self.assertIs(self.by_name["b-owned"]["content_ok"], True)
        self.assertEqual(self.by_name["b-owned"]["upstream_state"], "moved")
        self.assertIs(self.by_name["c-legacy"]["content_ok"], False)
        self.assertIsNone(self.by_name["c-legacy"]["upstream_state"])
        self.assertIs(self.by_name["e-none"]["content_ok"], True)
        self.assertIsNone(self.by_name["d-outside"]["content_ok"])

    def test_pin_matches_installed_commit(self):
        self.assertIs(self.by_name["a-upstream"]["pin_matches"], True)
        self.assertIs(self.by_name["b-owned"]["pin_matches"], False)
        self.assertIsNone(self.by_name["e-none"]["pin_matches"])
        same_commit_other_branch = dict(self.library_rows)
        same_commit_other_branch["a-upstream"] = dict(
            self.library_rows["a-upstream"], source_branch="main"
        )
        moved = roster.rows(
            same_commit_other_branch, self.lineage, self.pins, self.evidence, self.candidates
        )
        self.assertIs({i["package"]: i for i in moved}["a-upstream"]["pin_matches"], False)

    def test_evidence_row_for_missing_package_stays_visible(self):
        gone = {
            "package": "z-gone",
            "harness": "codex",
            "revision": "f" * 64,
            "state": "pending",
            "since": "2026-12-01",
        }
        items = roster.rows(
            self.library_rows, self.lineage, self.pins, self.evidence + [gone], self.candidates
        )
        item = {i["package"]: i for i in items}["z-gone"]
        self.assertFalse(item["in_library"])
        self.assertTrue(item["evidence"][0]["stale"])
        text = roster.detail(item)
        self.assertIn("STALE: recorded at " + "f" * 12 + ", package not in the library", text)
        self.assertEqual(roster.summary(items)["evidence"]["pending"], 4)

    def test_stale_evidence_follows_content_hash(self):
        rows = self.by_name["b-owned"]["evidence"]
        self.assertEqual(
            [(r["harness"], r["stale"], r["since"]) for r in rows],
            [
                ("claude_code", True, "2026-12-01"),
                ("claude_code", False, "2026-12-15"),
                ("codex", False, "2026-12-16"),
            ],
        )
        self.assertEqual(
            [r["stale"] for r in self.by_name["a-upstream"]["evidence"]], [False, False, False]
        )

    def test_summary_counts(self):
        summary = roster.summary(self.items)
        self.assertEqual(summary["packages"], 5)
        self.assertEqual(summary["library"], 4)
        self.assertEqual(summary["lineage"], 3)
        self.assertEqual(summary["legacy_records"], 1)
        self.assertEqual(summary["library_without_lineage"], 2)
        self.assertEqual(summary["lineage_outside_library"], 1)
        self.assertEqual(summary["states"], {"Upstream": 2, "Owned": 1, "none": 2})
        self.assertEqual(summary["scopes"], {"bound": 1, "none": 2, "portable": 2})
        self.assertEqual(summary["licenses"], {"Apache-2.0": 1, "MIT": 1, "none": 2, "unknown": 1})
        self.assertEqual(
            summary["deployed_by_harness"], {"claude_code": 2, "codex": 2, "hermes": 1}
        )
        self.assertEqual(summary["pairs"], 5)
        self.assertEqual(summary["evidence"], {"pending": 3, "passed": 1, "failed": 2})
        self.assertEqual(summary["content_changed"], 1)
        self.assertEqual(summary["upstream_moved"], 1)


class Rendering(Fixture):
    def test_detail_answers_the_six_questions(self):
        text = roster.detail(self.by_name["a-upstream"])
        for expected in (
            "https://example.test/up (subpath skills/a-upstream)",
            "Upstream",
            "unchanged (live tree hash equals the recorded content_hash)",
            "installed " + self.rev1,
            "v1.0.0 at " + self.rev1 + " since 2026-12-17 (matches installed)",
            "codex: passed since 2026-12-10",
            "claude_code: pending since 2026-12-18 [L2 due 2026-12-24]",
            "hermes (2026-12-12): trigger misses",
            "unchanged: remote_revision equals source_revision",
        ):
            self.assertIn(expected, text)
        self.assertNotIn("STALE", text)

    def test_detail_shows_owned_moved_stale_and_failure(self):
        text = roster.detail(self.by_name["b-owned"])
        for expected in (
            "Owned: Upstream unusable here",
            "no upstream: Requires a CLI absent on this host",
            "no (Owned",
            "DIFFERS from installed " + self.rev2,
            "STALE: recorded at " + "0" * 12 + ", content hash now " + self.hashes["b-owned"][:12],
            "codex (2026-12-16): requires plugin-eval",
            "MOVED since install: source_revision "
            + self.rev2
            + " -> remote_revision "
            + self.rev3,
        ):
            self.assertIn(expected, text)

    def test_detail_unknown_lineage_state(self):
        record = {"package": "x", "state": "Pending", "scope": "portable", "license_spdx": "MIT"}
        items = roster.rows({}, {"x": record}, [], [], [])
        text = roster.detail(items[0])
        self.assertIn("unknown (lineage state 'Pending')", text)
        self.assertNotIn("Owned:", text)

    def test_detail_legacy_record_and_missing_record(self):
        text = roster.detail(self.by_name["c-legacy"])
        self.assertIn("lineage record is legacy (no state or scope)", text)
        self.assertIn("unknown (legacy lineage record has no state)", text)
        self.assertIn("CHANGED (live tree hash differs", text)
        self.assertIn("none (no evidence row)", text)
        missing = roster.detail(self.by_name["e-none"])
        self.assertIn("no lineage record", missing)
        self.assertIn("unknown (no lineage record)", missing)
        outside = roster.detail(self.by_name["d-outside"])
        self.assertIn("not in the Skills Manager library", outside)
        self.assertIn("not in the library", outside)
        self.assertIn("by 2027-01-17, conclusion open: kept for later", outside)

    def test_table_and_harness_filter(self):
        text = roster.table(self.items)
        header = text.splitlines()[0]
        for column in (
            "PACKAGE",
            "STATE",
            "SCOPE",
            "LICENCE",
            "PIN",
            "DEPLOYED",
            "EVIDENCE",
            "CONTENT",
            "UPSTREAM",
        ):
            self.assertIn(column, header)
        self.assertIn("CHANGED", text)
        self.assertIn("MOVED", text)
        self.assertIn("1 stale", text)
        self.assertEqual(
            [i["package"] for i in roster.select(self.items, "hermes")], ["a-upstream"]
        )
        self.assertEqual(
            [i["package"] for i in roster.select(self.items, "codex")], ["a-upstream", "b-owned"]
        )
        counts = roster.counts_text(roster.summary(self.items))
        self.assertIn("legacy records without state 1", counts)
        self.assertIn("library without lineage 2", counts)
        self.assertIn("evidence rows: pending 3, passed 1, failed 2", counts)


class Search(Fixture):
    def test_search_matches_name_description_and_tags_ignoring_case(self):
        def names(terms):
            return [i["package"] for i in roster.search(self.items, terms)]

        self.assertEqual(names(["accessib"]), ["a-upstream"])
        self.assertEqual(names(["EMAIL"]), ["e-none"])
        self.assertEqual(names(["testing-review"]), ["a-upstream"])
        self.assertEqual(names(["c-legacy"]), ["c-legacy"])
        self.assertEqual(names(["maintain", "audit"]), [])
        self.assertEqual(names(["maintain", "project"]), ["b-owned"])
        self.assertEqual(names(["nothing-here"]), [])

    def test_search_table_shows_columns_and_truncates_description(self):
        long_item = dict(self.by_name["e-none"], description="word " * 40)
        text = roster.search_table([self.by_name["a-upstream"], long_item])
        header = text.splitlines()[0]
        for column in (
            "PACKAGE",
            "STATE",
            "SCOPE",
            "LICENCE",
            "DEPLOYED",
            "EVIDENCE",
            "DESCRIPTION",
        ):
            self.assertIn(column, header)
        self.assertIn("Audit user interfaces for accessibility", text)
        self.assertIn("...", text)
        self.assertIn("pending 1 passed 1 failed 1", text)


class Sources(unittest.TestCase):
    def test_bad_lineage_json_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "broken"
            folder.mkdir()
            (folder / "lineage.json").write_text("{not json")
            with self.assertRaises(RuntimeError):
                roster.read_lineage(tmp)

    def test_missing_provenance_folder_means_no_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(roster.read_lineage(Path(tmp) / "absent"), {})

    def test_non_object_lineage_record_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "bad"
            folder.mkdir()
            (folder / "lineage.json").write_text('["x"]')
            with self.assertRaises(RuntimeError):
                roster.read_lineage(tmp)


class Command(Fixture):
    def run_main(self, argv):
        fake = mock.Mock()
        fake.read_pins.return_value = self.pins
        fake.read_evidence.return_value = (self.evidence, self.candidates)
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(roster, "load", lambda: fake),
            mock.patch.object(roster, "read_library", lambda c, run: self.library_rows),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = roster.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_detail_and_json(self):
        code, out, _ = self.run_main(["a-upstream", "--provenance", str(self.provenance)])
        self.assertEqual(code, 0)
        self.assertIn("https://example.test/up", out)
        code, out, _ = self.run_main(["a-upstream", "--json", "--provenance", str(self.provenance)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["package"], "a-upstream")

    def test_roster_json_and_harness_filter(self):
        code, out, _ = self.run_main(["--json", "--provenance", str(self.provenance)])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(len(data["rows"]), 5)
        self.assertEqual(data["summary"]["packages"], 5)
        code, out, _ = self.run_main(
            ["--json", "--harness", "hermes", "--provenance", str(self.provenance)]
        )
        self.assertEqual([r["package"] for r in json.loads(out)["rows"]], ["a-upstream"])

    def test_search_option(self):
        code, out, _ = self.run_main(["--search", "EMAIL", "--provenance", str(self.provenance)])
        self.assertEqual(code, 0)
        self.assertIn("e-none", out)
        self.assertIn("Email triage for the inbox", out)
        self.assertIn("1 of 5 packages match: EMAIL", out)
        code, out, _ = self.run_main(
            ["--search", "nothing-here", "--provenance", str(self.provenance)]
        )
        self.assertEqual(code, 0)
        self.assertIn("no package matches: nothing-here", out)
        code, out, _ = self.run_main(
            ["--search", "audit", "--json", "--provenance", str(self.provenance)]
        )
        self.assertEqual(code, 0)
        self.assertEqual([r["package"] for r in json.loads(out)["rows"]], ["a-upstream"])

    def test_non_object_lineage_fails_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "bad"
            folder.mkdir()
            (folder / "lineage.json").write_text('"text"')
            code, _, err = self.run_main(["--provenance", tmp])
            self.assertEqual(code, 1)
            self.assertIn("lineage record is not a JSON object", err)

    def test_unknown_package_fails(self):
        code, _, err = self.run_main(["nope", "--provenance", str(self.provenance)])
        self.assertEqual(code, 1)
        self.assertIn("no package named nope", err)


if __name__ == "__main__":
    unittest.main()
