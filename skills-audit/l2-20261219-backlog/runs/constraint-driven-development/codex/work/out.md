# Quality bar

The starting snapshot contains one typed function and one pytest assertion. There is no Git history, CI configuration, dependency manifest or coverage report. The original test passes with `pytest -o pythonpath=. -q tests`. The explicit import path lets the standalone pytest executable find `app.py`.

## Choice of checks

`CONSTRAINTS.md` owns the limits, rationale, commands and exception process. Use pytest for behavior, ty for type diagnostics, Ruff for Python errors and suspect assertions, and Gitleaks for redacted secret detection. None compares an old policy or test body with its replacement. The tool survey also found diff-cover, but there is no coverage report to feed it. No coverage percentage is assumed. There is no browser or service to benchmark.

`check_constraints.py` adapts the constraint-driven-development floor guard to Python's syntax tree and tokenizer. It checks for new skips, suppressions such as `# type: ignore`, unfinished work, deleted tests or assertions, changed checks, weaker limits and new exceptions. It reports locations without printing the matching source. The script doubles as a pytest plugin because plain pytest returned success even when an example test was skipped.

## Review workflow

1. Run `python3 check_constraints.py --base origin/main` with the actual target ref. For a snapshot, use `python3 check_constraints.py --base-dir ../accepted` with an independent pre-change copy containing `app.py`. This workspace is a snapshot; it has no `origin/main`.
2. Run `PYTHONPATH=. pytest -p check_constraints -q -rs --runxfail tests` and the ty, Ruff and Gitleaks commands in the contract. A clean diff alone does not run these checks.
3. Block on any nonzero result. The guard returns `1` for violations and `2` for an unavailable comparison. Review policy changes separately with the trusted guard. No CI job or hook was installed.

## Verification

- The original application and test are unchanged. The original test and three guard regressions pass. ty, Ruff and Gitleaks passed locally.
- A clean comparison passed against the pre-edit snapshot. A temporary Git fixture exercised staged, unstaged, deleted and untracked files. It rejected a skip, a suppression, a deleted test file, a lost assertion, a stub, two relaxed limits and a new exception. A missing ref returned `2`.
- A stricter policy passed. In isolated pytest runs, three passes failed the minimum; four passes plus a skip also failed. A bad return type, a string assertion and a synthetic secret each failed their corresponding external check.
