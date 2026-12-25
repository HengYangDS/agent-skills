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

CONFIG = {"agents": ["claude_code", "hermes"], "plugins": ["superpowers"]}


EMPTY_PROVENANCE = tempfile.mkdtemp(prefix="provenance-")  # read_state never reads the real home's lineage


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
            "skills": [{"name": "gh", "dir": "gh", "deployed_to": ["claude_code"]},
                       {"name": "creative-ideation", "dir": "ideation", "deployed_to": ["hermes", "claude_code"]},
                       {"name": "pdf", "dir": "pdf-2", "deployed_to": ["claude_code"]}],
            "roots": {"claude_code": check.scan(claude, self.library)[0], "hermes": check.scan(hermes, self.library)[0],
                      "grok": check.scan(other, self.library)[0]},
            "hermes_native": ({"seeded"}, {"research/from-hub"}),
            "plugins": {"claude_code": {"superpowers": ("7.1.0", True)}, "hermes": {"superpowers": ("7.0.0", True)}},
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

    def test_baseline_silences_and_reports_unseen(self):
        found = check.findings(self.state, CONFIG)
        accepted = [{"finding": "update:gh@*", "reason": "r"}, {"finding": "extra_link:codex:x", "reason": "r"}]
        new, old, unseen = check.judge(found, accepted)
        self.assertEqual([k for _, k, _ in old], ["gh@2f28d66fec47"])
        self.assertNotIn("gh@2f28d66fec47", [k for _, k, _ in new])
        self.assertEqual(unseen, ["extra_link:codex:x"])

    def test_standing_update_entry_is_idle_while_its_package_is_in_the_library(self):
        accepted = [{"finding": "update:hindsight-*@*", "reason": "r"}, {"finding": "update:gh@2f28d66fec47", "reason": "r"},
                    {"finding": "extra_link:*@*", "reason": "r"}]
        self.assertEqual(check.judge([], accepted, {"hindsight-setup": {}, "gh": {}})[2],
                         ["update:gh@2f28d66fec47", "extra_link:*@*"])
        self.assertEqual(check.judge([], accepted, {"gh": {}})[2],
                         ["update:hindsight-*@*", "update:gh@2f28d66fec47", "extra_link:*@*"])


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
        state = check.read_state({"agents": ["claude_code"], "plugins": []}, run=fake, updates=False, provenance=EMPTY_PROVENANCE)
        self.assertIn(("claude_code root", "not found"), state["errors"])

    def test_hub_table_with_colour_and_wrong_count(self):
        table = ("│ Name │ Source │ Status │\n│ \x1b[1;36mexcalidraw\x1b[0m │ official │ up_to_date │\n"
                 "│ creative-ideation │ official │ invalid_install │\n0 update(s) available across {} checked skill(s)\n")
        self.assertEqual(check.read_hub(lambda cmd, timeout=None, env=None: table.format(2)),
                         [("excalidraw", "up_to_date"), ("creative-ideation", "invalid_install")])
        with self.assertRaises(RuntimeError):
            check.read_hub(lambda cmd, timeout=None, env=None: table.format(7))

    def test_managed_harnesses_come_from_intent(self):
        self.assertEqual(check.managed_harnesses(), ["claude_code", "codex", "hermes"])

    def test_unreadable_folder_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(os.path.realpath(tmp))
            locked = root / "hermes" / "cats"
            (locked / "x").mkdir(parents=True)
            os.chmod(locked, 0)
            try:
                entries, errors = check.scan(root / "hermes", root / "lib")
            finally:
                os.chmod(locked, 0o755)
            self.assertEqual(entries, [])
            self.assertTrue(any(path.endswith("cats") for path, _ in errors))

    def test_scan_error_becomes_read_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(os.path.realpath(tmp))
            locked = base / "claude" / "locked"
            locked.mkdir(parents=True)
            os.chmod(locked, 0)
            canned = {"repo": {"skills_dir": str(base / "lib"), "db_path": "-"},
                      "skills": [], "agents": [{"key": "claude_code", "skills_dir": str(base / "claude")}]}
            fake = lambda cmd, timeout=None, env=None: (json.dumps(canned[cmd[2]]) if cmd[0] == check.SM else "[]")
            try:
                state = check.read_state({"agents": ["claude_code"], "plugins": []}, run=fake, updates=False, provenance=EMPTY_PROVENANCE)
            finally:
                os.chmod(locked, 0o755)
            self.assertTrue(any(name == "claude_code scan" for name, _ in state["errors"]))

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


class Parsers(unittest.TestCase):
    """Canned output of the native commands the check reads."""

    def test_read_plugins_per_agent(self):
        outputs = {
            "claude": [{"id": "superpowers@market", "version": "7.1.0", "enabled": True},
                       {"id": "ponytail@market", "version": "5.4.0", "enabled": False}],
            "codex": {"installed": [{"name": "superpowers", "version": "7.1.0", "enabled": True}]},
            "hermes": [{"name": "superpowers", "version": "7.1.0", "status": "enabled"}],
        }
        run = lambda cmd, timeout=None, env=None: json.dumps(outputs[cmd[0]])
        self.assertEqual(check.read_plugins("claude_code", run),
                         {"superpowers": ("7.1.0", True), "ponytail": ("5.4.0", False)})
        self.assertEqual(check.read_plugins("codex", run), {"superpowers": ("7.1.0", True)})
        self.assertEqual(check.read_plugins("hermes", run), {"superpowers": ("7.1.0", True)})
        with self.assertRaises(RuntimeError):
            check.read_plugins("opencode", run)

    def test_read_updates_joins_revisions_and_drops_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "skills-manager.db"
            conn = sqlite3.connect(db)
            conn.execute("create table skills(name, central_path, content_hash, source_branch,"
                         " source_revision, remote_revision, update_status)")
            conn.execute("insert into skills values ('gh', '/x/gh', 'h', null, 'r1', 'r1', 'up_to_date')")
            conn.execute("insert into skills values ('rea', '/x/rea', 'h', null, null, null, 'up_to_date')")
            conn.execute("insert into skills values ('new', '/x/new', 'h', null, null, null, 'up_to_date')")
            conn.commit()
            conn.close()
            rows = [{"name": "gh", "update_status": "update_available"},
                    {"name": "rea", "update_status": "update_available", "source_type": "local"},
                    {"name": "new", "update_status": "update_available", "source_type": "git"},
                    {"name": "x", "update_status": "up_to_date", "skipped": True}]
            run = lambda cmd, timeout=None, env=None: json.dumps(rows)
            self.assertEqual(check.read_updates(run, str(db)), [("gh", "update_available", "r1", None),
                                                                ("rea", "update_available", "local", None),
                                                                ("new", "update_available", None, None)])


class NativeCatalog(unittest.TestCase):
    """Each harness's own skill list, from canned output of its command."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(os.path.realpath(self.tmp.name)) / "skills"
        for folder, name in (("gh", "gh"), ("hidden", "hidden"), ("renamed", "other")):
            write_skill(self.root / folder, name)
        (self.root / "hidden" / "agents").mkdir()
        (self.root / "hidden" / "agents" / "openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
        self.entries = [("gh", "library", "gh"), ("hidden", "library", "hidden"), ("renamed", "library", "renamed"),
                        ("cats/seeded", "folder", None)]

    def test_codex_lists_by_path_and_excuses_manual_only_packages(self):
        block = ("<skills_instructions>\n### Skill roots\n- `r0` = `{root}`\n- `r1` = `/elsewhere`\n"
                 "### Available skills\n- gh: (file: r0/gh/SKILL.md)\n- other: (file: r0/renamed/SKILL.md)\n"
                 "- bird: (file: r0/bird/nested/SKILL.md)\n- far: (file: r1/far/SKILL.md)\n</skills_instructions>")
        items = [{"role": "developer", "content": [{"type": "input_text", "text": block.format(root=self.root)}]}]
        run = lambda cmd, timeout=None, env=None: json.dumps(items)
        self.assertEqual(check.codex_catalog(run, self.root, self.entries), ({"gh", "renamed"}, {"hidden"}))
        with self.assertRaises(RuntimeError):
            check.codex_catalog(lambda cmd, timeout=None, env=None: "[]", self.root, self.entries)

    def test_codex_maps_renamed_links_and_allows_zero_skills(self):
        block = ("<skills_instructions>\n- `r0` = `{root}`\n"
                 "- other: (file: r0/renamed/SKILL.md)\n</skills_instructions>")
        items = [{"role": "developer", "content": [{"type": "input_text", "text": block.format(root=self.root)}]}]
        run = lambda cmd, timeout=None, env=None: json.dumps(items)
        entries = [("renamed", "library", "pdf-2")]
        self.assertEqual(check.codex_catalog(run, self.root, entries), ({"pdf-2"}, set()))
        empty = "<skills_instructions>\n- `r0` = `{root}`\n</skills_instructions>".format(root=self.root)
        run = lambda cmd, timeout=None, env=None: json.dumps([{"content": [{"text": empty}]}])
        self.assertEqual(check.codex_catalog(run, self.root, entries), (set(), set()))
        odd = "<skills_instructions>\n- `r0` = `/x`\n- gh (file: r0/gh.md)\n</skills_instructions>"
        run = lambda cmd, timeout=None, env=None: json.dumps([{"content": [{"text": odd}]}])
        with self.assertRaises(RuntimeError):
            check.codex_catalog(run, self.root, entries)

    def test_hermes_lists_by_front_matter_name_and_checks_its_own_count(self):
        table = ("┃ Name ┃ Category ┃ Source ┃ Trust ┃ Status ┃\n"
                 "│ gh │ │ local │ local │ enabled │\n"
                 "│ other │ │ local │ local │ enabled │\n"
                 "│ seeded │ │ builtin │ local │ enabled │\n"
                 "│ far │ │ external │ local │ enabled │\n"
                 "1 hub-installed, 1 builtin, 2 local — 4 enabled shown\n")
        run = lambda cmd, timeout=None, env=None: table
        self.assertEqual(check.hermes_catalog(run, self.root, self.entries), ({"gh", "renamed"}, set()))
        by_dir = table.replace("│ other │", "│ renamed │")
        run = lambda cmd, timeout=None, env=None: by_dir
        self.assertEqual(check.hermes_catalog(run, self.root, self.entries), ({"gh", "renamed"}, set()))
        for broken in (table.replace("4 enabled shown", "7 enabled shown"), table.replace("other", "oth…")):
            with self.assertRaises(RuntimeError):
                check.hermes_catalog(lambda cmd, timeout=None, env=None: broken, self.root, self.entries)

    def test_deployed_but_not_listed_is_a_finding(self):
        state = {"errors": [], "roots": {}, "native": {"codex": ({"gh"}, {"hidden"})},
                 "skills": [{"name": "gh", "dir": "gh", "deployed_to": ["codex"]},
                            {"name": "hidden", "dir": "hidden", "deployed_to": ["codex"]},
                            {"name": "gone", "dir": "gone", "deployed_to": ["codex"]},
                            {"name": "pdf", "dir": "pdf-2", "deployed_to": ["hermes"]}]}
        self.assertEqual(check.findings(state, {"agents": ["codex"], "plugins": []}),
                         [("native_missing", "codex:gone", "deployed, not in the harness's own skill list")])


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
            conn.execute("create table skills(name, central_path, content_hash, source_branch,"
                         " source_revision, remote_revision, update_status)")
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

            state = check.read_state({"agents": ["claude_code"], "plugins": []}, run=fake, updates=False, provenance=EMPTY_PROVENANCE)
            self.assertEqual(state["native"], {})
            self.assertEqual(state["errors"], [])
            self.assertFalse([cmd for cmd in called if cmd[0] in ("codex", "hermes")])

    def test_findings_skip_native_lists_of_undeclared_harnesses(self):
        state = {"errors": [], "roots": {}, "native": {"codex": (set(), set())},
                 "skills": [{"name": "gh", "dir": "gh", "deployed_to": ["codex"]}]}
        self.assertEqual(check.findings(state, {"agents": ["claude_code"], "plugins": []}), [])


class ExitCodes(unittest.TestCase):
    """main's exit codes drive the daily audit's alerting."""

    def run_main(self, state, *extra):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump(CONFIG, handle)
        self.addCleanup(os.unlink, handle.name)
        original = check.read_state
        check.read_state = lambda config, updates=True: state
        self.addCleanup(setattr, check, "read_state", original)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main(["--config", handle.name, "--no-updates", *extra])
        return code, out.getvalue()

    def test_new_finding_exits_two_with_json_shape(self):
        state = {"errors": [], "skills": [], "roots": {"claude_code": [("hand", "folder", None)]}, "plugins": {}}
        code, out = self.run_main(state, "--json")
        self.assertEqual(code, 2)
        data = json.loads(out)
        self.assertEqual(set(data), {"new", "accepted", "unseen"})
        self.assertEqual(data["new"][0]["kind"], "unmanaged")

    def test_clean_state_exits_zero(self):
        state = {"errors": [], "skills": [], "roots": {"claude_code": []}, "plugins": {}}
        self.assertEqual(self.run_main(state)[0], 0)



class FailingExecute:
    """A connection whose execute fails as SQLite 3.54 does on a WAL file with no -shm."""

    def __init__(self, conn):
        self.conn = conn

    def execute(self, *args):
        raise sqlite3.OperationalError("unable to open database file")

    def close(self):
        self.conn.close()


class Revisions(unittest.TestCase):
    def setUp(self):
        self.folder = Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.folder)
        self.db_path = self.folder / "skills-manager.db"
        db = sqlite3.connect(self.db_path)
        db.execute("create table skills(name, central_path, content_hash, source_branch,"
                   " source_revision, remote_revision, update_status)")
        db.execute("insert into skills values ('gh', '/x/gh', 'h1', 'v1.0.0', 'c1', 'c1', 'up_to_date')")
        db.commit(); db.close()

    def test_reads_skill_rows(self):
        self.assertEqual(check.read_db_skills(str(self.db_path)), {"gh": {
            "name": "gh", "central_path": "/x/gh", "content_hash": "h1", "source_branch": "v1.0.0",
            "source_revision": "c1", "remote_revision": "c1", "update_status": "up_to_date"}})
        with self.assertRaises(sqlite3.OperationalError):
            check.read_db_skills(str(self.folder / "absent.db"))

    def fail_read_only(self):
        real = sqlite3.connect
        opened = []

        def connect(path, uri=False):
            opened.append(path)
            conn = real(path, uri=uri)
            return conn if "immutable=1" in path else FailingExecute(conn)

        original = check.sqlite3.connect
        check.sqlite3.connect = connect
        self.addCleanup(setattr, check.sqlite3, "connect", original)
        return opened

    def test_falls_back_to_immutable_when_read_only_open_fails(self):
        opened = self.fail_read_only()
        self.assertEqual(check.read_db_skills(str(self.db_path))["gh"]["remote_revision"], "c1")
        self.assertEqual([p.rsplit("?", 1)[1] for p in opened], ["mode=ro", "mode=ro&immutable=1"])

    def test_pending_wal_blocks_immutable_fallback(self):
        wal = Path(str(self.db_path) + "-wal")
        self.addCleanup(wal.unlink, missing_ok=True)
        wal.write_bytes(b"x")
        opened = self.fail_read_only()
        with self.assertRaises(sqlite3.OperationalError):
            check.read_db_skills(str(self.db_path))
        self.assertEqual(len(opened), 1)


class Hashes(unittest.TestCase):
    """tree_hash must match the Manager's content_hash byte stream."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(os.path.realpath(self.tmp.name))
        (self.root / "references").mkdir()
        (self.root / "SKILL.md").write_text("body\n")
        (self.root / "references" / "a.md").write_text("ref\n")
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "run.sh").write_text("#!/bin/sh\n")
        os.chmod(self.root / "scripts" / "run.sh", 0o755)

    def test_hash_covers_files_modes_and_ignores_caches(self):
        before = check.tree_hash(self.root)
        (self.root / "__pycache__").mkdir()
        (self.root / "__pycache__" / "x.pyc").write_bytes(b"x")
        (self.root / ".DS_Store").write_bytes(b"x")
        self.assertEqual(check.tree_hash(self.root), before)
        os.chmod(self.root / "scripts" / "run.sh", 0o644)
        self.assertNotEqual(check.tree_hash(self.root), before)
        os.chmod(self.root / "scripts" / "run.sh", 0o755)
        (self.root / "references" / "a.md").write_text("ref changed\n")
        self.assertNotEqual(check.tree_hash(self.root), before)

    def test_hash_matches_the_manager_stream(self):
        import struct as pack
        stream = b""
        for rel, data, bits in (("SKILL.md", b"body\n", 0), ("references/a.md", b"ref\n", 0),
                                ("scripts/run.sh", b"#!/bin/sh\n", 0o111)):
            stream += rel.encode() + data + pack.pack("<I", bits)
        self.assertEqual(check.tree_hash(self.root), check.hashlib.sha256(stream).hexdigest())

    def test_hash_orders_paths_by_component_like_rust(self):
        import struct as pack
        # PathBuf order: references/a.md before references.md, and x/y.md before x.md.
        (self.root / "references.md").write_text("sibling\n")
        (self.root / "x").mkdir()
        (self.root / "x.md").write_text("dot\n")
        (self.root / "x" / "y.md").write_text("nested\n")
        order = ("SKILL.md", "references/a.md", "references.md", "scripts/run.sh", "x/y.md", "x.md")
        data = {"SKILL.md": (b"body\n", 0), "references/a.md": (b"ref\n", 0), "references.md": (b"sibling\n", 0),
                "scripts/run.sh": (b"#!/bin/sh\n", 0o111), "x/y.md": (b"nested\n", 0), "x.md": (b"dot\n", 0)}
        stream = b"".join(rel.encode() + data[rel][0] + pack.pack("<I", data[rel][1]) for rel in order)
        self.assertEqual(check.tree_hash(self.root), check.hashlib.sha256(stream).hexdigest())


class Drift(unittest.TestCase):
    """Content, pin, evidence and candidate checks."""

    LIB = {"gh": {"name": "gh", "central_path": "/x/gh", "content_hash": "a" * 64, "source_branch": "v1.0.0",
                  "source_revision": "1" * 40, "remote_revision": "1" * 40, "update_status": "up_to_date"},
           "pdf": {"name": "pdf", "central_path": "/x/pdf", "content_hash": "b" * 64, "source_branch": None,
                   "source_revision": "2" * 40, "remote_revision": "2" * 40, "update_status": "up_to_date"}}
    CONFIG = {"agents": [], "plugins": []}

    def state(self, **over):
        base = {"errors": [], "skills": [{"name": "gh", "dir": "gh", "deployed_to": ["claude_code"]},
                                         {"name": "pdf", "dir": "pdf-2", "deployed_to": []}],
                "roots": {}, "library": self.LIB, "live_hashes": {"gh": "a" * 64, "pdf": "b" * 64},
                "pins": [{"package": "gh", "branch": "v1.0.0", "revision": "1" * 40}],
                "evidence": ([{"package": "gh", "harness": "claude_code", "revision": "a" * 64,
                               "state": "pending"}], [])}
        base.update(over)
        return base

    def kinds(self, state, today="2026-12-18"):
        return {(kind, key) for kind, key, _ in check.findings(state, self.CONFIG, today=today)}

    def test_clean_drift_state_has_no_finding(self):
        self.assertEqual(self.kinds(self.state()), set())

    def test_content_change_keeps_the_recorded_hash_as_baseline(self):
        got = self.kinds(self.state(live_hashes={"gh": "f" * 64, "pdf": "b" * 64}))
        self.assertEqual(got, {("content_changed", "gh")})

    def test_pin_drift_on_revision_branch_or_moved_remote(self):
        moved = dict(self.LIB["gh"], source_revision="9" * 40)
        self.assertIn(("pin_drift", "gh"), self.kinds(self.state(library={"gh": moved, "pdf": self.LIB["pdf"]})))
        branch = dict(self.LIB["gh"], source_branch="main")
        self.assertIn(("pin_drift", "gh"), self.kinds(self.state(library={"gh": branch, "pdf": self.LIB["pdf"]})))
        remote = dict(self.LIB["gh"], remote_revision="8" * 40)
        self.assertIn(("pin_drift", "gh"), self.kinds(self.state(library={"gh": remote, "pdf": self.LIB["pdf"]})))
        gone = self.kinds(self.state(library={"pdf": self.LIB["pdf"]}))
        self.assertIn(("pin_drift", "gh"), gone)

    def test_evidence_missing_and_expired(self):
        got = self.kinds(self.state(evidence=([], [])))
        self.assertEqual(got, {("evidence_missing", "gh:claude_code")})
        got = self.kinds(self.state(evidence=([{"package": "gh", "harness": "claude_code",
                                                "revision": "0" * 40, "state": "pending"}], [])))
        self.assertIn(("evidence_expired", "gh:claude_code"), got)
        got = self.kinds(self.state(evidence=([{"package": "old", "harness": "claude_code",
                                                "revision": "0" * 64, "state": "pending"}], [])))
        self.assertIn(("evidence_expired", "old:claude_code"), got)

    def test_evidence_follows_content_hash_not_source_revision(self):
        moved = dict(self.LIB["gh"], source_revision="9" * 40, remote_revision="9" * 40)
        state = self.state(library={"gh": moved, "pdf": self.LIB["pdf"]},
                           pins=[{"package": "gh", "branch": "v1.0.0", "revision": "9" * 40}])
        self.assertEqual(self.kinds(state), set())
        content = dict(moved, content_hash="c" * 64)
        got = self.kinds(self.state(library={"gh": content, "pdf": self.LIB["pdf"]},
                                    pins=[{"package": "gh", "branch": "v1.0.0", "revision": "9" * 40}]))
        self.assertIn(("evidence_expired", "gh:claude_code"), got)

    def test_candidate_is_overdue_only_without_conclusion_past_its_date(self):
        cand = [{"package": "idea-refine", "conclusion": None, "by": "2026-12-20"},
                {"package": "baoyu-infographic", "conclusion": "kept", "by": "2026-12-20"}]
        self.assertEqual(self.kinds(self.state(evidence=([{"package": "gh", "harness": "claude_code",
                                                           "revision": "a" * 64, "state": "pending"}], cand)),
                                    today="2026-12-18"), set())
        got = self.kinds(self.state(evidence=([{"package": "gh", "harness": "claude_code",
                                                "revision": "a" * 64, "state": "pending"}], cand)),
                         today="2026-12-21")
        self.assertEqual(got, {("candidate_overdue", "idea-refine")})


class IntentPins(unittest.TestCase):
    def test_reads_pin_blocks(self):
        with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as handle:
            handle.write('schema_version = 1\n\n[managed]\nharnesses = ["a"]\n\n'
                         '[[pin]]\npackage = "gh"\nbranch = "v1.0.0"\nrevision = "' + "1" * 40 + '"\nsince = "2026-12-17"\n')
        self.addCleanup(os.unlink, handle.name)
        self.assertEqual(check.read_pins(handle.name),
                         [{"package": "gh", "branch": "v1.0.0", "revision": "1" * 40, "since": "2026-12-17"}])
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
        self.assertEqual([(e["package"], e["harness"], e["kind"]) for e in read],
                         [(e["package"], e["harness"], e["kind"]) for e in parsed.get("exception", [])])
        self.assertEqual(check.managed_harnesses(), parsed["managed"]["harnesses"])


class IntentEvaluation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.intent = base / "intent.toml"
        self.intent.write_text('schema_version = 1\n\n[managed]\nharnesses = ["claude_code", "codex"]\n'
                               'default = "symmetric"\n\n[[exception]]\npackage = "p"\nharness = "codex"\n'
                               'kind = "elsewhere"\nreason = "r"\nsince = "2026-12-19"\n\n'
                               '[[exception]]\npackage = "gone"\nharness = "codex"\nkind = "withdrawn"\n'
                               'reason = "r"\nsince = "2026-12-19"\n')
        self.provenance = base / "provenance"
        for name, scope in (("p", "portable"), ("q", "portable"), ("cand", "portable")):
            (self.provenance / name).mkdir(parents=True)
            (self.provenance / name / "lineage.json").write_text(
                json.dumps({"package": name, "state": "Owned", "scope": scope}))

    def test_missing_provenance_is_an_error(self):
        with self.assertRaises(RuntimeError):
            check.read_intent([], [], self.intent, Path(self.tmp.name) / "absent")

    def test_read_state_wires_the_intent_evaluation(self):
        library = Path(self.tmp.name) / "lib"
        library.mkdir()
        db = Path(self.tmp.name) / "skills-manager.db"
        conn = sqlite3.connect(db)
        conn.execute("create table skills(name, central_path, content_hash, source_branch,"
                     " source_revision, remote_revision, update_status)")
        conn.commit()
        conn.close()
        canned = {"repo": {"skills_dir": str(library), "db_path": str(db)},
                  "skills": [{"name": "q", "path": str(library / "q"), "deployed_to": ["claude_code"]}],
                  "agents": []}
        fake = lambda cmd, timeout=None, env=None: json.dumps(canned[cmd[2]]) if cmd[0] == check.SM else "[]"
        original = check.INTENT
        check.read_intent.__defaults__ = (self.intent, None)
        self.addCleanup(setattr, check.read_intent, "__defaults__", (original, None))
        state = check.read_state({"agents": [], "plugins": []}, run=fake, updates=False, provenance=self.provenance)
        self.assertEqual([(m["package"], m["harness"]) for m in state["intent"]["missing"]], [("q", "codex")])
        keys = {key for kind, key, _ in check.findings(state, {"agents": [], "plugins": []}) if kind == "intent"}
        self.assertIn("missing:q:codex", keys)

    def test_header_with_spacing_or_comment_is_read(self):
        text = self.intent.read_text().replace("[[exception]]\npackage = \"p\"",
                                               "[[ exception ]]  # spaced\npackage = \"p\"  # note")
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
        skills = [{"name": "p", "deployed_to": ["claude_code", "codex"]},
                  {"name": "q", "deployed_to": ["claude_code"]},
                  {"name": "cand", "deployed_to": []}]
        result = check.read_intent(skills, [{"package": "cand", "conclusion": None}],
                                   self.intent, self.provenance)
        state = {"errors": [], "skills": [], "roots": {}, "intent": result}
        got = sorted(key for kind, key, _ in check.findings(state, {"agents": [], "plugins": []}) if kind == "intent")
        self.assertEqual(got, ["missing:q:codex", "unexpected:p:codex", "unused:gone:codex"])


if __name__ == "__main__":
    unittest.main()


class DoubledPrefixTest(unittest.TestCase):
    def test_prefix_applied_twice_is_a_finding(self):
        state = {"errors": [], "skills": [], "roots": {}, "library": {
            "hengyangds--x": {"content_hash": "h"},
            "hengyangds--hengyangds--x": {"content_hash": "h"},
            "duckdb--duckdb-docs": {"content_hash": "h"},
            "duckdb-docs": {"content_hash": "h"},
            "a--b--c": {"content_hash": "h"},
        }}
        self.assertEqual(check.findings(state, {"agents": [], "plugins": []}), [
            ("doubled_prefix", "a--b--c", "publisher prefix applied more than once"),
            ("doubled_prefix", "duckdb--duckdb-docs", "publisher prefix applied more than once"),
            ("doubled_prefix", "hengyangds--hengyangds--x", "publisher prefix applied more than once"),
        ])
