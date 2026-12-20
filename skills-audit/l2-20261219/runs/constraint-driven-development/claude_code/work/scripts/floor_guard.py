#!/usr/bin/env python3
"""Diff-scoped guard for the floor in CONSTRAINTS.md.

A Python port of the reference floor guard that ships with the
constraint-driven-development skill (references/floor-guard.md). It keeps that
contract: the input is the diff from the merge base to the working tree, untracked
files included; exit 0 is clean, 1 means the change lowers the bar, 2 means the
guard could not run and is never read as clean; a finding names a rule and a
location, never the line's text, so a secret on a flagged line stays out of logs.

Two things differ from the reference. The patterns are Python's and apply to
Python files only. And any changed line in the gate settings of pyproject.toml,
in the Makefile or in this script is reported, because a loosened setting there
lowers the bar as surely as a loosened number in CONSTRAINTS.md; the guard cannot
tell a tightened setting from a loosened one, so it reports both.

Usage: python3 scripts/floor_guard.py [--base REF]    (default REF: origin/main)
"""

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

CONSTRAINTS = "CONSTRAINTS.md"
PYPROJECT = "pyproject.toml"
# Every changed line in these files changes the bar. This script names the patterns
# below on purpose, so it is exempt from the pattern checks.
BAR_FILES = frozenset(
    {"Makefile", "scripts/floor_guard.py", "scripts/quality-gate.mjs"}
)
GATE_SECTION = re.compile(r"^\[\[?\s*tool\.(pyright|ruff|coverage|pytest)\b")
ANY_SECTION = re.compile(r"^\[\[?\s*[A-Za-z_]")

PYTHON_FILE = re.compile(r"\.pyi?$")
TEST_FILE = re.compile(
    r"(^|/)tests?/|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$"
)
# 1. A silenced checker.
SUPPRESSION = re.compile(
    r"#\s*type:\s*ignore|#\s*pyright:\s*(?!strict\b)|#\s*(ruff:\s*)?noqa"
    r"|#\s*pragma:\s*no\s*(cover|branch)|#\s*nosec|nosemgrep|gitleaks:allow|\bno_type_check\b"
)
# 2. A test made easier.
SKIP = re.compile(
    r"pytest\.mark\.(skip|skipif|xfail)\b|pytest\.(skip|xfail|importorskip)\("
    r"|\bunittest\.(skip|skipIf|skipUnless|expectedFailure)\b"
    r"|@(skip|skipIf|skipUnless|expectedFailure)\b|\bcollect_ignore(_glob)?\b"
)
ASSERTION = re.compile(r"\bassert\b|pytest\.(raises|warns)\(|self\.assert\w+\(")
# 4. Unfinished work: a stub, a marker, or an except whose body only swallows.
UNFINISHED = re.compile(r"raise\s+NotImplementedError|\b(TODO|FIXME|XXX)\b")
EXCEPT_SWALLOWS = re.compile(r"^\s*except\b[^:]*:\s*(pass|\.\.\.)\s*(#.*)?$")
EXCEPT_HEAD = re.compile(r"^\s*except\b[^:]*:\s*(#.*)?$")
EMPTY_BODY = re.compile(r"^\s*(pass|\.\.\.)\s*(#.*)?$")
# 5. A new exception.
EXCEPTION_ROW = re.compile(r"^\| *[WE]\d+ *\|")

HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
TABLE_RULE = re.compile(r"^:?-+:?$")
MIN_BEFORE = re.compile(
    r"(>=|>|≥|at least|minimum|\bmin\b|no less than|not fall|not drop)\s*$"
)
MAX_BEFORE = re.compile(
    r"(<=|<|≤|at most|maximum|\bmax\b|no more than|under|below|not grow|not exceed)\s*$"
)
MIN_AFTER = re.compile(
    r"^\s*\S*\s*(?:\|\s*)?(or more|or higher|must not fall|must not drop)"
)
MAX_AFTER = re.compile(
    r"^\s*\S*\s*(?:\|\s*)?(or less|or lower|must not grow|must not exceed)"
)


class GuardError(Exception):
    """The guard could not run."""


@dataclass(frozen=True)
class Line:
    path: str  # the new path for an added line, the base path for a removed one
    number: int
    text: str
    removed: bool = False

    def where(self) -> str:
        return f"{self.path}:{self.number}" + (" (removed)" if self.removed else "")


@dataclass(frozen=True)
class Finding:
    rule: str
    where: str


@dataclass
class Diff:
    added: list[Line]
    removed: list[Line]
    created: set[str]  # paths absent at the merge base
    deleted: set[str]  # paths absent from the working tree


def git(*args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "core.quotePath=false", *args],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise GuardError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout


def read_diff(merge_base: str) -> Diff:
    diff = Diff([], [], set(), set())
    text = git(
        "diff",
        "--unified=0",
        "--no-color",
        "--no-ext-diff",
        "--find-renames",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        merge_base,
        "--",
    )
    # File headers come only between a "diff" line and the first hunk; inside a hunk
    # a line starting "+++" or "---" is content.
    old_path = new_path = ""
    in_header = False
    old_no = new_no = 0
    for raw in text.split("\n"):
        if raw.startswith("diff "):
            in_header = True
        elif raw.startswith("@@"):
            in_header = False
            if m := HUNK.match(raw):
                old_no, new_no = int(m[1]), int(m[2])
        elif in_header:
            if raw.startswith("--- "):
                old_path = strip_prefix(raw[4:])
            elif raw.startswith("+++ "):
                new_path = strip_prefix(raw[4:])
                if new_path == "/dev/null":
                    diff.deleted.add(old_path)
                if old_path == "/dev/null":
                    diff.created.add(new_path)
        elif raw.startswith("+"):
            diff.added.append(Line(new_path, new_no, raw[1:]))
            new_no += 1
        elif raw.startswith("-"):
            diff.removed.append(Line(old_path, old_no, raw[1:], removed=True))
            old_no += 1
        elif raw.startswith(" "):
            old_no += 1
            new_no += 1
    # git diff cannot see untracked files: every line of one is an added line.
    for name in git("ls-files", "--others", "--exclude-standard", "-z").split("\0"):
        if not name:
            continue
        try:
            content = Path(name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # binary: no lines to check
        except OSError as error:
            raise GuardError(
                f"could not read untracked file {name}: {error}"
            ) from error
        diff.created.add(name)
        diff.added.extend(
            Line(name, i, t) for i, t in enumerate(content.split("\n"), 1)
        )
    return diff


def strip_prefix(path: str) -> str:
    path = path.removesuffix("\t")  # git ends a path that holds a space with a tab
    return path if path == "/dev/null" else path[2:]


def section_at(lines: list[str], number: int) -> str:
    """The TOML table header that line `number` (1-based) belongs to, or ''."""
    for text in reversed(lines[:number]):
        if ANY_SECTION.match(text):
            return text
    return ""


def code_lines_before(lines: list[str], number: int) -> str:
    """The nearest line above `number` that is neither blank nor only a comment."""
    for text in reversed(lines[: number - 1]):
        if text.strip() and not text.strip().startswith("#"):
            return text
    return ""


def rule_key(text: str) -> str | None:
    """A floor bullet's text before its first colon, or a table row's first cell."""
    s = text.strip()
    if s.startswith("|"):
        cells = [c.strip() for c in s.split("|") if c.strip()]
        if not cells or TABLE_RULE.match(cells[0]):
            return None  # a table's separator row: a formatter may redraw it
        return cells[0]
    if s.startswith(("- ", "* ")):
        return s[2:].split(":")[0].strip()
    return None  # prose, headings, dates: not a rule


def wording(text: str) -> str:
    """A rule's text without its numbers or whitespace, so realigning a table is no change."""
    return re.sub(r"\s+", "", NUMBER.sub("#", text))


def thresholds(text: str) -> list[tuple[float, str | None]]:
    """Each number with its direction: 'min' falls to loosen, 'max' rises, None unknown."""
    out: list[tuple[float, str | None]] = []
    for m in NUMBER.finditer(text):
        before = text[max(0, m.start() - 24) : m.start()].lower()
        after = text[m.end() : m.end() + 40].lower()
        if MIN_BEFORE.search(before) or MIN_AFTER.search(after):
            out.append((float(m[0]), "min"))
        elif MAX_BEFORE.search(before) or MAX_AFTER.search(after):
            out.append((float(m[0]), "max"))
        else:
            out.append((float(m[0]), None))
    return out


def weakened(before: str, after: str) -> str | None:
    """Pair numbers within each direction; a missing or loosened one is a verdict."""
    was_all, now_all = thresholds(before), thresholds(after)
    for direction in ("min", "max", None):
        was = [n for n, d in was_all if d == direction]
        now = [n for n, d in now_all if d == direction]
        for i, old in enumerate(was):
            if i >= len(now):
                return "threshold-removed"
            new = now[i]
            if new == old:
                continue
            if direction is None:
                return "threshold-changed"
            if (new < old) if direction == "min" else (new > old):
                return "threshold-loosened"
    return None


def check(diff: Diff, merge_base: str) -> list[Finding]:
    findings: list[Finding] = []
    contents: dict[str, list[str]] = {}

    def lines_of(path: str) -> list[str]:
        if path not in contents:
            contents[path] = (
                Path(path).read_text(encoding="utf-8", errors="replace").split("\n")
            )
        return contents[path]

    # 1, 2, 4: patterns on added Python lines.
    for line in diff.added:
        if not PYTHON_FILE.search(line.path) or line.path in BAR_FILES:
            continue
        if SUPPRESSION.search(line.text):
            findings.append(Finding("silenced-checker", line.where()))
        if SKIP.search(line.text):
            findings.append(Finding("test-made-easier", line.where()))
        if (
            UNFINISHED.search(line.text)
            or EXCEPT_SWALLOWS.match(line.text)
            or (
                EMPTY_BODY.match(line.text)
                and EXCEPT_HEAD.match(
                    code_lines_before(lines_of(line.path), line.number)
                )
            )
        ):
            findings.append(Finding("unfinished-work", line.where()))

    # 2: a test file deleted, or a test file that stays with fewer assertions.
    for path in sorted(diff.deleted):
        if TEST_FILE.search(path):
            findings.append(Finding("test-deleted", f"{path} (file deleted)"))
    lost = [
        line
        for line in diff.removed
        if TEST_FILE.search(line.path)
        and line.path not in diff.deleted
        and ASSERTION.search(line.text)
    ]
    for path in sorted({line.path for line in lost}):
        gained = sum(
            1
            for line in diff.added
            if line.path == path and ASSERTION.search(line.text)
        )
        if sum(1 for line in lost if line.path == path) > gained:
            findings.extend(
                Finding("assertion-removed", line.where())
                for line in lost
                if line.path == path
            )

    # 3, 5: CONSTRAINTS.md. Tightening is silent; loosening, removal and exceptions are loud.
    added_rules = [
        line
        for line in diff.added
        if line.path == CONSTRAINTS and rule_key(line.text) is not None
    ]
    for line in diff.added:
        if line.path == CONSTRAINTS and EXCEPTION_ROW.match(line.text.strip()):
            findings.append(Finding("new-exception", line.where()))
    for old in diff.removed:
        key = rule_key(old.text)
        if old.path != CONSTRAINTS or key is None:
            continue
        new = next((a for a in added_rules if rule_key(a.text) == key), None)
        if new is None:
            # Dropping an exception row tightens the bar, so it stays silent.
            if not EXCEPTION_ROW.match(old.text.strip()):
                findings.append(Finding("rule-removed", old.where()))
        elif verdict := weakened(old.text, new.text):
            findings.append(Finding(verdict, f"{old.where()} -> {new.where()}"))
        elif wording(old.text) != wording(new.text):
            # Changed words ("strict" to "basic") cannot be ranked, so they are reported.
            findings.append(Finding("rule-reworded", f"{old.where()} -> {new.where()}"))

    # 3: gate settings in pyproject.toml, when the file existed at the merge base.
    if PYPROJECT not in diff.created:
        base_lines: list[str] | None = None
        for line in diff.added + diff.removed:
            if line.path != PYPROJECT:
                continue
            if line.removed:
                if base_lines is None:
                    base_lines = git("show", f"{merge_base}:{PYPROJECT}").split("\n")
                lines = base_lines
            else:
                lines = lines_of(PYPROJECT)
            if GATE_SECTION.match(section_at(lines, line.number)):
                findings.append(Finding("gate-setting-changed", line.where()))

    # 3: the Makefile and this script, when they existed at the merge base.
    for path in sorted(BAR_FILES - diff.created):
        changed = [line for line in diff.added + diff.removed if line.path == path]
        if changed:
            findings.append(
                Finding(
                    "bar-file-changed", f"{changed[0].where()} ({len(changed)} lines)"
                )
            )
    return findings


NOTES = {
    "rule-removed": "A rule-removed finding can also mean the rule's label changed: rename a "
    "rule in one change and alter its numbers in another.",
    "threshold-removed": "A threshold-removed finding can also mean a number lost its "
    "direction words ('>= 80%' becoming '80%'): compare the two lines.",
    "gate-setting-changed": "The guard cannot tell a tightened setting from a loosened one; "
    "a deliberate change to the bar goes in its own change, merged by a person.",
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Refuse a diff that lowers the bar.")
    parser.add_argument("--base", default="origin/main", help="ref to diff against")
    base: str = parser.parse_args(argv).base
    try:
        try:
            top = git("rev-parse", "--show-toplevel").strip()
        except GuardError as error:
            raise GuardError("not inside a git work tree") from error
        os.chdir(top)  # ls-files and diff then name paths the same way
        try:
            merge_base = git("merge-base", base, "HEAD").strip()
        except GuardError as error:
            raise GuardError(f"no merge base against {base}") from error
        findings = check(read_diff(merge_base), merge_base)
    except GuardError as error:
        print(f"floor-guard: {error}", file=sys.stderr)
        return 2
    if not findings:
        print("floor-guard: clean")
        return 0
    print(f"floor-guard: {len(findings)} floor violation(s):", file=sys.stderr)
    for finding in findings:
        print(f"  [{finding.rule}] {finding.where}", file=sys.stderr)
    for rule, note in NOTES.items():
        if any(f.rule == rule for f in findings):
            print(f"\n{note}", file=sys.stderr)
    print(
        "\nEach is a move that lowers the bar. Fix the code, or take the change to a person "
        "as its own change (see CONSTRAINTS.md).",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
