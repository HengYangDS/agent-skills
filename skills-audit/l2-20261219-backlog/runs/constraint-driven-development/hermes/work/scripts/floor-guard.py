#!/usr/bin/env python3
"""floor-guard.py: diff-scoped enforcement of the CONSTRAINTS.md floor.

Checks the diff between a base ref (default HEAD) and the working tree,
untracked files included, for the moves that lower the bar:

  silenced-checker    a new suppression comment
  unfinished-work     a new stub, TODO or empty except
  test-made-easier    a new skipped or xfailed test
  test-deleted        a test file deleted
  assertion-removed   an assertion removed from a test file that stayed
  rule-removed        a floor rule or table row removed from CONSTRAINTS.md
  threshold-loosened  a threshold in CONSTRAINTS.md moved the wrong way
  threshold-removed   a threshold number dropped from a rule that stayed
  threshold-changed   a threshold changed in a direction the guard cannot read
  new-exception       a new row in the Exceptions table

Exit codes: 0 clean, 1 floor violation, 2 guard could not run.
A finding names the file and line, never the line's text.

Usage: python3 scripts/floor-guard.py [--base <ref>]
"""

import os
import re
import subprocess
import sys


def git(args, diff_exit=False):
    proc = subprocess.run(
        ["git"] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    if proc.returncode == 0:
        return proc.stdout
    # `git diff --no-index` exits 1 whenever the two sides differ; keep that output.
    if diff_exit and proc.returncode == 1:
        return proc.stdout
    return None


def bail(msg):
    sys.stderr.write("floor-guard: " + msg + "\n")
    sys.exit(2)


def path_of(s):
    return re.sub(r"^[ab]/", "", s.rstrip("\t"))


def main():
    base = os.environ.get("FLOOR_GUARD_BASE", "HEAD")
    if "--base" in sys.argv:
        i = sys.argv.index("--base")
        if i + 1 >= len(sys.argv):
            bail("--base needs a ref")
        base = sys.argv[i + 1]

    top = git(["rev-parse", "--show-toplevel"])
    if top is None:
        bail("not inside a git work tree")
    os.chdir(top.strip())

    merge_base = git(["merge-base", base, "HEAD"])
    if merge_base is None or not merge_base.strip():
        bail("no merge base against " + base)

    tracked = git(["diff", "--unified=0", merge_base.strip(), "--"])
    if tracked is None:
        bail("could not diff against " + merge_base.strip())
    untracked_files = git(["ls-files", "--others", "--exclude-standard"])
    if untracked_files is None:
        bail("could not list untracked files")
    untracked = ""
    for f in untracked_files.split("\n"):
        if not f:
            continue
        d = git(
            ["diff", "--no-index", "--unified=0", "--", "/dev/null", f], diff_exit=True
        )
        if d is None:
            bail("could not diff untracked file " + f)
        untracked += d + "\n"
    diff = tracked + "\n" + untracked

    added, removed, deleted = [], [], []
    file = old_file = ""
    in_header = False
    old_line = new_line = 0
    for line in diff.split("\n"):
        if line.startswith("diff "):
            in_header = True
        elif line.startswith("@@"):
            in_header = False
            m = re.match(r"^@@ -(\d+)(?:,\d+)? \+(\d+)", line)
            if m:
                old_line = int(m.group(1))
                new_line = int(m.group(2))
        elif in_header:
            if line.startswith("--- "):
                old_file = path_of(line[4:])
            elif line.startswith("+++ "):
                new_file = path_of(line[4:])
                file = old_file if new_file == "/dev/null" else new_file
                if new_file == "/dev/null":
                    deleted.append(file)
        elif line.startswith("+"):
            added.append((file, new_line, line[1:]))
            new_line += 1
        elif line.startswith("-"):
            removed.append((file, old_line, line[1:]))
            old_line += 1
        elif line.startswith(" "):
            old_line += 1
            new_line += 1

    findings = []

    def flag(rule, where):
        findings.append((rule, where))

    def is_code(f):
        return f.endswith((".py", ".pyi"))

    def is_test(f):
        return bool(
            re.search(r"(^|/)tests?/|(^|/)test_[^/]*\.py$|_test\.py$", f)
        )

    def is_constraints(f):
        return f.endswith("CONSTRAINTS.md")

    suppressions = re.compile(
        r"#\s*(type:\s*ignore|noqa|fmt:\s*(off|skip)|pragma:\s*no cover"
        r"|pyright:\s*ignore|pylint:\s*disable|mypy:\s*ignore-errors|nosec"
        r"|nosemgrep|gitleaks:\s*allow)\b"
    )
    stubs = re.compile(
        r"\bNotImplementedError\b|\bTODO\b|\bFIXME\b|\bpass\s*#\s*stub"
        r"|except\b[^:]*:\s*pass\s*$"
    )
    skips = re.compile(
        r"@pytest\.mark\.(skip|skipif|xfail)\b|pytest\.(skip|xfail)\("
        r"|@unittest\.skip|unittest\.skip|\.skipTest\("
    )

    for f, ln, text in added:
        # The guard's own pattern literals would match themselves; edits to it are reviewed anyway.
        if is_code(f) and not f.endswith("floor-guard.py"):
            if suppressions.search(text):
                flag("silenced-checker", "%s:%d" % (f, ln))
            if stubs.search(text):
                flag("unfinished-work", "%s:%d" % (f, ln))
            if skips.search(text):
                flag("test-made-easier", "%s:%d" % (f, ln))
        if is_constraints(f) and re.match(r"^\|\s*(W|E)\d+\s*\|", text.strip()):
            flag("new-exception", "%s:%d" % (f, ln))

    for f in deleted:
        if is_test(f):
            flag("test-deleted", f + " (file deleted)")

    for f, ln, text in removed:
        if is_test(f) and f not in deleted and re.search(
            r"\bassert\b|pytest\.raises\b", text
        ):
            flag("assertion-removed", "%s:%d (removed)" % (f, ln))

    def rule_key(t):
        s = t.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.split("|") if c.strip()]
            return cells[0] if cells else ""
        if re.match(r"^[-*] ", s):
            return s[2:].split(":")[0].strip()
        return None

    def is_exception(t):
        return re.match(r"^\|\s*(W|E)\d+\s*\|", t.strip()) is not None

    min_before = re.compile(
        r"(>=|>|≥|at least|minimum|\bmin\b|no less than|not fall|not drop)\s*$"
    )
    max_before = re.compile(
        r"(<=|<|≤|at most|maximum|\bmax\b|no more than|under|below|not grow"
        r"|not exceed)\s*$"
    )
    min_after = re.compile(
        r"^\s*\S*\s*(?:\|\s*)?(or more|or higher|must not fall|must not drop)"
    )
    max_after = re.compile(
        r"^\s*\S*\s*(?:\|\s*)?(or less|or lower|must not grow|must not exceed)"
    )

    def thresholds(t):
        out = []
        for m in re.finditer(r"\d+(?:\.\d+)?", t):
            before = t[max(0, m.start() - 24) : m.start()].lower()
            after = t[m.end() : m.end() + 40].lower()
            if min_before.search(before) or min_after.search(after):
                d = "min"
            elif max_before.search(before) or max_after.search(after):
                d = "max"
            else:
                d = None
            out.append((float(m.group(0)), d))
        return out

    removed_rules = [(f, ln, t) for f, ln, t in removed if is_constraints(f) and rule_key(t) is not None]
    added_rules = [(f, ln, t) for f, ln, t in added if is_constraints(f) and rule_key(t) is not None]

    for f, ln, text in removed_rules:
        match = None
        for af, aln, atext in added_rules:
            if rule_key(atext) == rule_key(text):
                match = (af, aln, atext)
                break
        if match is None:
            if not is_exception(text):
                flag("rule-removed", "%s:%d (removed)" % (f, ln))
            continue
        af, aln, atext = match
        before = thresholds(text)
        after = thresholds(atext)
        verdict = None
        for d in ("min", "max", None):
            was = [x for x in before if x[1] == d]
            now = [x for x in after if x[1] == d]
            for i in range(len(was)):
                b = was[i]
                n = now[i] if i < len(now) else None
                if verdict:
                    break
                if n is None:
                    verdict = "threshold-removed"
                elif n[0] == b[0]:
                    continue
                elif d == "min" and n[0] < b[0]:
                    verdict = "threshold-loosened"
                elif d == "max" and n[0] > b[0]:
                    verdict = "threshold-loosened"
                else:
                    verdict = "threshold-changed"
        if verdict:
            flag(verdict, "%s:%d (removed) -> %s:%d" % (f, ln, af, aln))

    if not findings:
        print("floor-guard: clean")
        return 0

    sys.stderr.write("floor-guard: %d floor violation(s):\n" % len(findings))
    for rule, where in findings:
        sys.stderr.write("  [%s] %s\n" % (rule, where))
    rules = {r for r, _ in findings}
    if "rule-removed" in rules:
        sys.stderr.write(
            "\nA rule-removed finding can also mean its label changed: rename a rule"
            " in one commit and change its thresholds in another.\n"
        )
    if "threshold-removed" in rules:
        sys.stderr.write(
            "\nA threshold-removed finding can also mean a number gained or lost its"
            ' direction words (">= 80%" becoming "80%", or the reverse): compare the'
            " two lines before assuming a threshold was deleted.\n"
        )
    sys.stderr.write(
        "\nEach is a move that lowers the bar. Fix the code, or route it through a"
        " tracked exception.\n"
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
