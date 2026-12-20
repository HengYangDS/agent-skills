# Quality-bar contract: summary

## What was there

A two-line Python module (`app.py`) with one pytest test, no `pyproject.toml`, no lint, type or coverage configuration, no CI and no git repository. Installed on this host: ruff 0.17.8, pyright 1.1.414, pytest 9.2.0, coverage 7.18.0 (from uv's cache), gitleaks 8.30.1, semgrep 1.189.0, uv 0.14.0.

Today's numbers: 0 pyright errors in strict mode, 1 ruff finding (an import block not followed by two blank lines in `tests/test_app.py`, fixed by `ruff check --fix`; behaviour unchanged), 0 gitleaks findings, 0 Semgrep findings, 1 of 1 test passing, 100% line and branch coverage of `app.py`.

## What the contract holds

`CONSTRAINTS.md` is the contract; every rule names its command and its reason. In short:

| Dimension                          | Threshold                                            | Command                                       | Stage      |
| ---------------------------------- | ---------------------------------------------------- | --------------------------------------------- | ---------- |
| Floor (the moves in the complaint) | 0 findings on the diff                               | `scripts/floor_guard.py`                      | every edit |
| Types                              | 0 errors, strict mode, `# type: ignore` switched off | `pyright`                                     | every edit |
| Lint                               | 0 findings, ruff defaults, no ignores                | `ruff check .`                                | every edit |
| Format                             | 0 files to reformat                                  | `ruff format --check .`                       | every edit |
| Secrets                            | 0 findings                                           | `gitleaks dir . --redact --no-banner`         | every edit |
| Tests                              | 0 failures                                           | `coverage run -m pytest`                      | task end   |
| Coverage                           | at least 100% of lines and branches of shipped code  | `coverage report` (`fail_under`)              | task end   |
| Security: code                     | 0 Semgrep findings at ERROR or above                 | `semgrep scan` and `scripts/quality-gate.mjs` | CI         |

Every threshold is today's value held as a ratchet, so nothing fails on day one. Performance, accessibility, dependency scanning and architecture boundaries are left out, with the reason written in `CONSTRAINTS.md` (no UI, no runtime dependencies, one module).

The floor guard is what answers the complaint. It reads the diff from the merge base to the working tree, untracked files included, and refuses: new suppressions (`# type: ignore`, `# noqa`, `# pragma: no cover` and others), new skips or `xfail`, a deleted test file, a test file left with fewer assertions, stubs, `TODO` and swallowing `except`, a rule in `CONSTRAINTS.md` that is removed, reworded or loosened, a new Exceptions row, and any change to the gate settings in `pyproject.toml`, the `Makefile` or the two check scripts. Tightening a number in `CONSTRAINTS.md` passes silently. It reports the rule and file:line, never the line's text. It is a Python port of the reference guard shipped with the constraint-driven-development skill, kept to the same contract (exit 0 clean, 1 violation, 2 could not run).

## How to run it

- `make check-fast` after each edit (measured 1.5 s), `make check` before handing work back (5.9 s), `make ci` in CI (17.5 s, Semgrep fetches its rules over the network).
- The guard diffs against `origin/main` by default; without a remote, pass the base: `make check-fast BASE=main`.
- `AGENTS.md` (and `CLAUDE.md`, which imports it) tells agents to read `CONSTRAINTS.md` and not weaken it.

## Evidence

Run on a throwaway git copy of the project (deleted afterwards), each command against a deliberate violation and a clean control:

| Case                                                                                                       | Result                                                                      |
| ---------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| Clean tree: guard, `make check`, `make ci`                                                                 | exit 0                                                                      |
| `# type: ignore` added; skip mark; assertion removed; test file deleted; `NotImplementedError` stub        | guard exit 1 with the matching rule                                         |
| `fail_under` 100 → 90; ruff `ignore` added; `pyright` dropped from the `Makefile`                          | guard exit 1                                                                |
| `CONSTRAINTS.md`: coverage 100% → 90%; strict → basic; exception lifetime 90 → 365 days; new exception row | guard exit 1                                                                |
| `CONSTRAINTS.md`: edit-loop budget 10 s → 5 s (tighter)                                                    | guard exit 0                                                                |
| Guard with an unknown base, or outside a git repository                                                    | exit 2                                                                      |
| Type error; the same error behind `# type: ignore`                                                         | pyright exit 1 both times                                                   |
| Unused import; unformatted line; wrong test expectation; untested function                                 | exit 1, 1, 1, 2                                                             |
| Fake GitHub token in a new file                                                                            | gitleaks exit 1, value not printed                                          |
| `shell=True` (Semgrep ERROR) in shipped code                                                               | `make ci` exit 2; a WARNING-only finding passes; an unusable report exits 2 |

`tests/test_floor_guard.py` keeps the guard's side as a regression suite on small temporary repositories: 19 violations and clean controls, plus a check that a flagged line's text is never printed and that exit 2 is never read as clean (21 tests; the whole suite runs in about 4 s). Four deliberate breakages of the guard each made at least one of them fail.

## For a person to decide

The skill's four intake questions need a live user, so its defaults were applied and `CONSTRAINTS.md` says no person has confirmed it yet:

1. Dimensions: coverage and code security beyond the floor (the default).
2. Block or warn: everything blocks. The default is to warn outside the floor for two weeks; blocking was chosen because every check passes today and the complaint is that things slip through.
3. Numbers: measured and held (100% coverage, 0 errors). 100% is strict: if it becomes a burden, a person can replace it with at least 80% of changed lines, using `diff-cover` (installed on this host, not wired in).
4. Budget: 90 s at task end, 10 s per edit.

## Not done or not proved

- This directory is not a git repository, so `make check-fast` stops at the guard with exit 2 here, by design. It starts working after `git init` and a first commit; that was left to you, as was any CI wiring (no CI exists) and an agent post-edit hook.
- Semgrep's default ignore list skips `tests/`, and `p/default` needs the network. `pyright` comes from Homebrew and is not locked in `uv.lock`; the other tools are.
- The guard is pattern-based: it catches the cheap moves, not a determined person, and it cannot rank a gate-setting change, so it reports a stricter one too. Renaming a rule in `CONSTRAINTS.md` reads as removing it.
- No independent review of the scripts was run.
