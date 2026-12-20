"""Compare the working tree with a trusted Git ref or exported project."""

import argparse
import ast
import io
import os
import re
import subprocess
import sys
import tokenize
from collections import Counter
from pathlib import Path

POLICY = Path("CONSTRAINTS.md")
SUPPRESSION = re.compile(
    r"#\s*(?:(?:type|ty|pyright)\s*:\s*ignore|(?:ruff:\s*)?noqa|nosec|"
    r"nosemgrep|gitleaks:allow|pragma:\s*no\s*(?:cover|branch)|"
    r"pylint:\s*disable|mypy:\s*ignore-errors)\b",
    re.I,
)
SKIPS = {
    "skip",
    "skipif",
    "skipIf",
    "skipUnless",
    "skipTest",
    "SkipTest",
    "importorskip",
    "xfail",
    "expectedFailure",
}
FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)


def hazards(tree, source):
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            if SUPPRESSION.search(token.string):
                yield "new-suppression", token.line.strip(), token.start[0]
            if re.search(r"\bTODO\b", token.string):
                yield "unfinished-work", token.line.strip(), token.start[0]

    lines = source.split("\n")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Attribute, ast.Name)):
            name = node.attr if isinstance(node, ast.Attribute) else node.id
            if name in SKIPS and isinstance(node.ctx, ast.Load):
                yield "test-skip", lines[node.lineno - 1].strip(), node.lineno
        if isinstance(node, ast.Raise) and node.exc:
            error = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
            if ast.unparse(error).split(".")[-1] == "NotImplementedError":
                yield "unfinished-work", lines[node.lineno - 1].strip(), node.lineno
        if isinstance(node, (*FUNCTION, ast.ExceptHandler)):
            if all(
                isinstance(stmt, ast.Pass)
                or (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant))
                for stmt in node.body
            ):
                yield "unfinished-work", lines[node.lineno - 1].strip(), node.lineno


def evidence(tree, prefix=""):
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            yield from evidence(node, prefix + node.name + ".")
        elif isinstance(node, FUNCTION) and node.name.startswith("test_"):
            name = prefix + node.name
            yield "test-removed", name, node.lineno
            for stmt in ast.walk(node):
                if isinstance(stmt, ast.Assert):
                    yield "assertion-removed", (name, ast.dump(stmt.test)), stmt.lineno


def additions(before, after):
    remaining = Counter((rule, key) for rule, key, line in before)
    for rule, key, line in after:
        if remaining[rule, key]:
            remaining[rule, key] -= 1
        else:
            yield rule, line


def python_changes(path, before, after):
    is_test = path.match("test_*.py") or path.match("*_test.py")
    if after is None:
        if is_test:
            yield "test-file-deleted", 1
        return
    old, new = ast.parse(before or ""), ast.parse(after)
    yield from additions(hazards(old, before or ""), hazards(new, after))
    if is_test:
        yield from additions(evidence(new), evidence(old))


def policy_rows(text):
    rules, exceptions = {}, {}
    in_exceptions = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            in_exceptions = line.strip() == "## Exceptions"
        if not line.strip().startswith("|"):
            continue
        cells = tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
        name = cells[0]
        if name in {"Dimension", "ID"} or re.fullmatch(r":?-+:?", name):
            continue
        if in_exceptions:
            exceptions[cells] = number
            continue
        limit = re.fullmatch(r"(>=|<=)\s*(\d+)", cells[1]) if len(cells) == 4 else None
        if not limit or not name or name in rules:
            raise ValueError(number)
        rules[name] = limit[1], int(limit[2]), cells[2], number
    if not rules:
        raise ValueError(1)
    return rules, exceptions


def policy_changes(before, after):
    if after is None:
        yield "policy-deleted", 1
        return
    old, approved = policy_rows(before) if before is not None else ({}, {})
    try:
        new, exceptions = policy_rows(after)
    except ValueError as error:
        yield "invalid-policy", error.args[0]
        return
    for name, (direction, limit, check, line) in old.items():
        if name not in new:
            yield "rule-removed", line
            continue
        operator, value, command, number = new[name]
        if operator != direction or (
            value < limit if direction == ">=" else value > limit
        ):
            yield "threshold-loosened", number
        if command != check:
            yield "check-changed", number
    for row in exceptions.keys() - approved.keys():
        yield "new-exception", exceptions[row]


def pytest_sessionfinish(session, exitstatus):
    if exitstatus:
        return
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    rules, _ = policy_rows(POLICY.read_text(encoding="utf-8"))
    minimum = rules["Passing tests"][1]
    stats = reporter.stats if reporter else {}
    passed = len(stats.get("passed", []))
    if (
        passed < minimum
        or passed != session.testscollected
        or stats.get("skipped")
        or stats.get("deselected")
    ):
        print(
            f"Quality bar: need at least {minimum} passes with no skips or deselections.",
            file=sys.stderr,
        )
        session.exitstatus = 1


def git(*args):
    return subprocess.run(
        ["git", *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    ).stdout.decode("utf-8")


def snapshot(root):
    return {
        path.relative_to(root)
        for path in root.rglob("*.py")
        if not {".git", ".venv", "__pycache__"}.intersection(
            path.relative_to(root).parts
        )
    }


def read(path):
    if path.is_symlink():
        raise OSError("symlink")
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def sources(base, directory):
    if directory is not None:
        directory = directory.resolve()
        root = Path.cwd()
        if directory.is_relative_to(root) or root.is_relative_to(directory):
            raise ValueError("overlapping snapshots")
        if not (directory / "app.py").is_file():
            raise ValueError("missing baseline app.py")
        for path in sorted(snapshot(directory) | snapshot(root) | {POLICY}):
            yield path, read(directory / path)
        return

    os.chdir(git("rev-parse", "--show-toplevel").rstrip("\n"))
    revision = git("merge-base", "--", base, "HEAD").strip()
    tracked = git("diff", "--name-only", "--no-renames", "-z", revision, "--")
    others = git("ls-files", "--others", "--exclude-standard", "-z")
    paths = {
        Path(name) for name in (tracked + others).split("\0") if name.endswith(".py")
    }
    existing = set(git("ls-tree", "-r", "--name-only", "-z", revision).split("\0"))
    for path in sorted(paths | {POLICY}):
        yield path, git("show", f"{revision}:{path}") if str(path) in existing else None


def compare(base, directory):
    status = 0
    for path, before in sources(base, directory):
        after = read(path)
        if path == POLICY:
            changes = policy_changes(before, after)
        elif before != after:
            changes = python_changes(path, before, after)
        else:
            continue
        for rule, line in changes:
            origin = " (base)" if rule.endswith(("-deleted", "-removed")) else ""
            print(f"{path}:{line}{origin}: {rule}", file=sys.stderr)
            status = 1
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--base", default="origin/main", help="target Git ref (default: origin/main)"
    )
    source.add_argument(
        "--base-dir", type=Path, help="independent accepted project snapshot"
    )
    args = parser.parse_args()
    try:
        result = compare(args.base, args.base_dir)
    except subprocess.CalledProcessError as error:
        print(
            f"Git {error.cmd[1]} failed; check the worktree and base ref.",
            file=sys.stderr,
        )
        return 2
    except (OSError, ValueError, SyntaxError, tokenize.TokenError) as error:
        print(
            f"Cannot compare inputs ({type(error).__name__}); check the baseline and source files.",
            file=sys.stderr,
        )
        return 2
    if result == 0:
        print("Quality bar: diff passed.")
    return result


if __name__ == "__main__":
    sys.exit(main())
