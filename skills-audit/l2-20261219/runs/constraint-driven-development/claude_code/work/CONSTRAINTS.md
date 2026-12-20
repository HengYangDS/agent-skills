# Constraints

Last reviewed: 2026-12-19, drafted by an agent from the defaults of the constraint-driven-development skill. No person has confirmed it yet; `out.md` lists what a person should decide.

This file is the project's quality bar. Every rule names the command that gives its verdict. The `Makefile` runs those commands and must match this file; where the two disagree, this file wins.

## Floor (always enforced)

Checked by `scripts/floor_guard.py` on the diff from the merge base to the working tree, untracked files included, as the first step of `make check-fast`. Exit 1 blocks the change. Exit 2 means the guard could not run (no git repository, no merge base) and blocks too: it never counts as clean. A finding names the rule and the file and line, never the line's text.

- No new suppression comments: `# type: ignore`, `# pyright:` other than `# pyright: strict`, `# noqa`, `# pragma: no cover`, `# nosec`, `nosemgrep`, `gitleaks:allow`, `@no_type_check`
- No skipped tests: no new `pytest.mark.skip`, `skipif` or `xfail`, `pytest.skip(`, `pytest.importorskip(`, `unittest.skip` or `collect_ignore`
- No deleted tests: no test file deleted, and no test file left with fewer assertions than it had
- No unfinished work: no `raise NotImplementedError`, `TODO`, `FIXME` or `XXX`, and no `except` whose whole body is `pass` or `...`
- No secrets in source: see the Secrets row below
- No weakened bar: no rule in this file removed, reworded or loosened; no new Exceptions row; no change to the gate settings in `pyproject.toml` (`[tool.pyright]`, `[tool.ruff]`, `[tool.pytest]`, `[tool.coverage]`), to the `Makefile`, to `scripts/floor_guard.py` or to `scripts/quality-gate.mjs`

## Enforced with numbers

| Dimension      | Rule                                                                                           | Checked by                                                      | Runs at    | Why                                                                                                                                                                    |
| -------------- | ---------------------------------------------------------------------------------------------- | --------------------------------------------------------------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Types          | at most 0 errors from pyright in strict mode, with `# type: ignore` switched off               | `pyright`                                                       | every edit | The code has none today. Strict mode keeps untyped values from spreading while the code is small, and with ignore comments switched off a type error cannot be hidden. |
| Lint           | at most 0 findings from ruff's default rules, with no ignores                                  | `uv run ruff check .`                                           | every edit | The code has none today. `pyproject.toml` is ruff's config root, so no parent or user config changes the rule set.                                                     |
| Format         | at most 0 files that ruff would reformat                                                       | `uv run ruff format --check .`                                  | every edit | Keeps formatting out of review.                                                                                                                                        |
| Secrets        | at most 0 gitleaks findings                                                                    | `gitleaks dir . --redact --no-banner`                           | every edit | An outside rule set the project does not write. `--redact` keeps a matched value out of terminals and agent logs.                                                      |
| Tests          | at most 0 failed tests or collection errors                                                    | `uv run coverage run -m pytest -q`                              | task end   | A red suite is never handed back.                                                                                                                                      |
| Coverage       | at least 100% of lines and branches of shipped code, with `tests/` and `scripts/` not measured | `uv run coverage report` (its `fail_under` in `pyproject.toml`) | task end   | Today's value, held as a ratchet. It is cheapest to keep now, and the floor refuses `# pragma: no cover`, so new code arrives with a test.                             |
| Security: code | at most 0 Semgrep findings at ERROR, HIGH or CRITICAL from the `p/default` rules               | `make ci`: `semgrep scan` and `scripts/quality-gate.mjs`        | CI         | An outside opinion the suite cannot argue with. It fetches its rules over the network and takes seconds, so it stays out of the edit loop.                             |

## Stage budgets

| Stage      | Command           | Budget           | Why                                       |
| ---------- | ----------------- | ---------------- | ----------------------------------------- |
| Every edit | `make check-fast` | under 10 seconds | A slower edit-loop check gets skipped.    |
| Task end   | `make check`      | under 90 seconds | The skill's default for work handed back. |
| CI         | `make ci`         | no limit         | It runs unattended.                       |

## Measured, not yet enforced

None: every metric with a number today is enforced above. A new metric starts here with today's value and a direction (must not fall, or must not grow).

## Not covered, and why

- Performance and accessibility: the project has no UI and no URL to measure.
- Dependency vulnerabilities: the project has no runtime dependencies, and its dev tools are locked in `uv.lock`. With the first runtime dependency, add `osv-scanner scan source -r .` at CI with a rule of nothing at high or above.
- Architecture boundaries: there is one module.

## Changing the bar

The floor guard reports a rule here as removed or reworded when its bullet or row changes, so the policy below is held as bullets.

- Tightening: a stricter number in this file, a new rule, or a dropped exception lands with any change and the guard stays quiet; a changed gate setting in `pyproject.toml` or the `Makefile` is reported even when it is stricter, because the guard cannot rank it
- Loosening: any other change to the bar lands on its own, never in the commit of the code that was failing; a person reads the guard's findings, merges it, and updates "Last reviewed"
- Agents: an agent never loosens the bar to get a check green; it fixes the code, or asks a person for an exception

## Exceptions

- Exception lifetime: every exception has an owner and expires at most 90 days after it is added, long enough to plan the fix and short enough to remember it

| ID  | Rule | Path | Reason | Owner | Expires |
| --- | ---- | ---- | ------ | ----- | ------- |
