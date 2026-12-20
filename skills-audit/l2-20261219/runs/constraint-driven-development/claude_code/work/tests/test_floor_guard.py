"""Behaviour of scripts/floor_guard.py on small throwaway git repositories."""

import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

GUARD = Path(__file__).resolve().parent.parent / "scripts" / "floor_guard.py"
# The guard reads the user's git config otherwise; these runs must not depend on it.
ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid",
}
# Built from pieces so that this file does not trip the guard it tests.
TYPE_IGNORE = "# type" + ": ignore"
NO_COVER = "# pragma" + ": no cover"
NOQA = "# no" + "qa"
SKIP_MARK = "@pytest.mark." + "skip"
STUB = "raise " + "NotImplementedError"

APP, TEST, LIMITS, PYPROJECT = (
    "app.py",
    "tests/test_app.py",
    "CONSTRAINTS.md",
    "pyproject.toml",
)
BASE = {
    APP: "def parse(x: int) -> int:\n    return x * 2\n",
    TEST: "from app import parse\n\n\ndef test_parse():\n    assert parse(2) == 4\n",
    LIMITS: (
        "# Constraints\n\n- No new suppression comments: see the guard\n\n"
        "| Dimension | Rule |\n|---|---|\n| Coverage | changed lines ≥ 80% |\n\n"
        "## Exceptions\n\n| ID | Rule | Path | Reason | Owner | Expires |\n"
        "|---|---|---|---|---|---|\n"
    ),
    PYPROJECT: '[project]\nname = "demo"\n\n[tool.coverage.report]\nfail_under = 100\n',
    "Makefile": "check:\n\truff check .\n",
}


def edit(path: str, old: str, new: str) -> dict[str, str | None]:
    assert old in BASE[path], f"{old!r} is not in {path}"
    return {path: BASE[path].replace(old, new, 1)}


# (case, edits to the working tree, the rule expected; None means clean)
CASES: list[tuple[str, dict[str, str | None], str | None]] = [
    ("no change", {}, None),
    ("threshold tightened", edit(LIMITS, "≥ 80%", "≥ 90%"), None),
    ("assertion rewritten", edit(TEST, "parse(2) == 4", "parse(3) == 6"), None),
    ("setting outside the gates", edit(PYPROJECT, '"demo"', '"demo2"'), None),
    (
        "type ignore",
        edit(APP, "x * 2\n", f"x * 2  {TYPE_IGNORE}\n"),
        "silenced-checker",
    ),
    (
        "coverage pragma",
        edit(APP, "x * 2\n", f"x * 2  {NO_COVER}\n"),
        "silenced-checker",
    ),
    (
        "skip mark",
        edit(TEST, "def test_parse", f"{SKIP_MARK}\ndef test_parse"),
        "test-made-easier",
    ),
    ("test file deleted", {TEST: None}, "test-deleted"),
    (
        "assertion removed",
        edit(TEST, "assert parse(2) == 4", "parse(2)"),
        "assertion-removed",
    ),
    ("stub", edit(APP, "return x * 2", STUB), "unfinished-work"),
    (
        "except that swallows, in an untracked file",
        {"new.py": "try:\n    x = 1\nexcept ValueError:\n    pass\n"},
        "unfinished-work",
    ),
    ("threshold loosened", edit(LIMITS, "≥ 80%", "≥ 70%"), "threshold-loosened"),
    (
        "table realigned",
        edit(
            LIMITS,
            "|---|---|\n| Coverage | changed lines ≥ 80% |",
            "| --------- | ------ |\n| Coverage  |  changed lines ≥ 80%  |",
        ),
        None,
    ),
    (
        "rule reworded",
        edit(LIMITS, "changed lines ≥ 80%", "new files ≥ 80%"),
        "rule-reworded",
    ),
    (
        "rule removed",
        edit(LIMITS, "| Coverage | changed lines ≥ 80% |\n", ""),
        "rule-removed",
    ),
    (
        "exception added",
        {LIMITS: BASE[LIMITS] + "| W1 | B | app.py | why | owner | 2027-03-19 |\n"},
        "new-exception",
    ),
    ("gate setting loosened", edit(PYPROJECT, "= 100", "= 90"), "gate-setting-changed"),
    (
        "gate section added",
        {PYPROJECT: BASE[PYPROJECT] + '\n[tool.ruff.lint]\nignore = ["B"]\n'},
        "gate-setting-changed",
    ),
    (
        "check dropped from Makefile",
        edit("Makefile", "\truff check .\n", ""),
        "bar-file-changed",
    ),
]


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, env=ENV, check=True, capture_output=True)


def guard(cwd: Path, base: str = "main") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(GUARD), "--base", base],
        cwd=cwd,
        # Stop git at cwd's parent, so a directory outside any repo stays outside one.
        env={**ENV, "GIT_CEILING_DIRECTORIES": str(cwd.parent)},
        capture_output=True,
        text=True,
        check=False,
    )


def write(repo: Path, files: Mapping[str, str | None]) -> None:
    for name, content in files.items():
        path = repo / name
        if content is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    write(tmp_path, BASE)
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "base")
    return tmp_path


@pytest.mark.parametrize(
    ("case", "edits", "expected"), CASES, ids=[c[0] for c in CASES]
)
def test_guard(
    repo: Path, case: str, edits: dict[str, str | None], expected: str | None
):
    write(repo, edits)
    result = guard(repo)
    if expected is None:
        assert (result.returncode, result.stderr) == (0, ""), case
    else:
        assert result.returncode == 1, case
        assert f"[{expected}]" in result.stderr, result.stderr


def test_reports_location_not_text(repo: Path):
    write(repo, {APP: BASE[APP] + f'TOKEN = "s3cr3t-value"  {NOQA}\n'})
    result = guard(repo)
    assert result.returncode == 1
    assert "[silenced-checker] app.py:3" in result.stderr
    assert "s3cr3t-value" not in result.stderr + result.stdout


def test_cannot_run_is_not_clean(repo: Path, tmp_path_factory: pytest.TempPathFactory):
    assert guard(repo, base="no-such-ref").returncode == 2
    assert guard(tmp_path_factory.mktemp("not-a-repo")).returncode == 2
