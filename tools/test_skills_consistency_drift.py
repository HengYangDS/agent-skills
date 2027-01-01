"""Tests for the drift checks of skills-consistency.py:
  python3 -I -m unittest discover -s <this folder> -p 'test_skills_consistency_drift.py'
(-I keeps the user site out; the test loads the script by path itself.)
"""

import importlib.util
import sqlite3
import tempfile
import unittest
import unittest.mock
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "skills_consistency", Path(__file__).resolve().with_name("skills-consistency.py")
)
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)


class Drift(unittest.TestCase):
    """Content, pin, evidence and candidate checks."""

    LIB = {
        "gh": {
            "name": "gh",
            "central_path": "/x/gh",
            "content_hash": "a" * 64,
            "source_branch": "v1.0.0",
            "source_revision": "1" * 40,
            "remote_revision": "1" * 40,
            "update_status": "up_to_date",
        },
        "pdf": {
            "name": "pdf",
            "central_path": "/x/pdf",
            "content_hash": "b" * 64,
            "source_branch": None,
            "source_revision": "2" * 40,
            "remote_revision": "2" * 40,
            "update_status": "up_to_date",
        },
    }
    CONFIG = {"agents": [], "plugins": []}

    def state(self, **over):
        base = {
            "errors": [],
            "skills": [
                {"name": "gh", "dir": "gh", "deployed_to": ["claude_code"]},
                {"name": "pdf", "dir": "pdf-2", "deployed_to": []},
            ],
            "roots": {},
            "library": self.LIB,
            "live_hashes": {"gh": "a" * 64, "pdf": "b" * 64},
            "pins": [{"package": "gh", "branch": "v1.0.0", "revision": "1" * 40}],
            "evidence": (
                [
                    {
                        "package": "gh",
                        "harness": "claude_code",
                        "revision": "a" * 64,
                        "state": "pending",
                    }
                ],
                [],
            ),
        }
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
        self.assertIn(
            ("pin_drift", "gh"),
            self.kinds(self.state(library={"gh": moved, "pdf": self.LIB["pdf"]})),
        )
        branch = dict(self.LIB["gh"], source_branch="main")
        self.assertIn(
            ("pin_drift", "gh"),
            self.kinds(self.state(library={"gh": branch, "pdf": self.LIB["pdf"]})),
        )
        remote = dict(self.LIB["gh"], remote_revision="8" * 40)
        self.assertIn(
            ("pin_drift", "gh"),
            self.kinds(self.state(library={"gh": remote, "pdf": self.LIB["pdf"]})),
        )
        gone = self.kinds(self.state(library={"pdf": self.LIB["pdf"]}))
        self.assertIn(("pin_drift", "gh"), gone)

    def test_evidence_missing_and_expired(self):
        got = self.kinds(self.state(evidence=([], [])))
        self.assertEqual(got, {("evidence_missing", "gh:claude_code")})
        got = self.kinds(
            self.state(
                evidence=(
                    [
                        {
                            "package": "gh",
                            "harness": "claude_code",
                            "revision": "0" * 40,
                            "state": "pending",
                        }
                    ],
                    [],
                )
            )
        )
        self.assertIn(("evidence_expired", "gh:claude_code"), got)
        got = self.kinds(
            self.state(
                evidence=(
                    [
                        {
                            "package": "old",
                            "harness": "claude_code",
                            "revision": "0" * 64,
                            "state": "pending",
                        }
                    ],
                    [],
                )
            )
        )
        self.assertIn(("evidence_expired", "old:claude_code"), got)

    def test_evidence_follows_content_hash_not_source_revision(self):
        moved = dict(self.LIB["gh"], source_revision="9" * 40, remote_revision="9" * 40)
        state = self.state(
            library={"gh": moved, "pdf": self.LIB["pdf"]},
            pins=[{"package": "gh", "branch": "v1.0.0", "revision": "9" * 40}],
        )
        self.assertEqual(self.kinds(state), set())
        content = dict(moved, content_hash="c" * 64)
        got = self.kinds(
            self.state(
                library={"gh": content, "pdf": self.LIB["pdf"]},
                pins=[{"package": "gh", "branch": "v1.0.0", "revision": "9" * 40}],
            )
        )
        self.assertIn(("evidence_expired", "gh:claude_code"), got)

    def test_candidate_is_overdue_only_without_conclusion_past_its_date(self):
        cand = [
            {"package": "idea-refine", "conclusion": None, "by": "2026-12-20"},
            {"package": "baoyu-infographic", "conclusion": "kept", "by": "2026-12-20"},
        ]
        self.assertEqual(
            self.kinds(
                self.state(
                    evidence=(
                        [
                            {
                                "package": "gh",
                                "harness": "claude_code",
                                "revision": "a" * 64,
                                "state": "pending",
                            }
                        ],
                        cand,
                    )
                ),
                today="2026-12-18",
            ),
            set(),
        )
        got = self.kinds(
            self.state(
                evidence=(
                    [
                        {
                            "package": "gh",
                            "harness": "claude_code",
                            "revision": "a" * 64,
                            "state": "pending",
                        }
                    ],
                    cand,
                )
            ),
            today="2026-12-21",
        )
        self.assertEqual(got, {("candidate_overdue", "idea-refine")})


class UnreachableGithub(unittest.TestCase):
    def test_unreachable_github_skips_the_manager_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "skills-manager.db"
            conn = sqlite3.connect(db)
            conn.execute(
                "create table skills(name, central_path, content_hash, source_branch,"
                " source_revision, remote_revision, update_status)"
            )
            conn.commit()
            conn.close()
            calls = []

            def run(cmd, timeout=None, env=None):
                calls.append(cmd)
                return "[]"

            with unittest.mock.patch.object(
                check.urllib.request, "urlopen", side_effect=OSError("unreachable")
            ):
                with self.assertRaises(RuntimeError) as caught:
                    check.read_updates(run, str(db))
            self.assertEqual(calls, [])
            self.assertIn("github.com HTTPS unreachable", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
