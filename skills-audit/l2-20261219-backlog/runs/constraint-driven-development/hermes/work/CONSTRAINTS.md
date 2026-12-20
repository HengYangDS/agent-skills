# Constraints

Last reviewed: 2026-12-19. Non-interactive setup: the floor and the default thresholds below were applied without an interview; the numbers are the skill's sane defaults and can be adjusted by a human.

Read this before writing code. Do not weaken it to make a change pass.

## Floor (always enforced, no setup required)

Checked by `python3 scripts/floor-guard.py` on the diff against `HEAD` (exit 1 blocks the change, exit 2 means the guard could not run).

- No new suppression comments: `# type: ignore`, `# noqa`, `# fmt: off`, `# pragma: no cover`, `# pyright: ignore`, `# pylint: disable`, `# nosec`, `# nosemgrep`, `# gitleaks:allow`
- No unfinished work: `raise NotImplementedError`, `TODO`, `FIXME`, empty `except` block
- No test made easier: a skipped or xfailed test, a deleted test file, an assertion removed from a test that stayed
- No secrets in source: a gitleaks finding blocks
- No weakened rule list: a floor rule may not be removed, a threshold may not move the wrong way, and a new exception row needs an owner and an expiry date

## Enforced with numbers

| Dimension | Rule | Checked by | Runs at |
|-----------|------|-----------|---------|
| Tests | 0 failures and 0 errors | `pytest -q` | every edit |
| Types | 0 errors | `pyright app.py tests` | every edit |
| Lint | 0 errors | `ruff check .` | every edit |
| Secrets | 0 findings | `gitleaks dir . --redact --no-banner` | every edit |
| Coverage | Changed lines >= 80% covered | `uvx --from pytest-cov pytest -q --cov=app --cov-report=xml:coverage.xml && uvx diff-cover coverage.xml --compare-branch=HEAD --fail-under=80` | task end, CI |

## Measured, not yet enforced

Measured 2026-12-19.

| Metric | Today | Direction |
|--------|-------|-----------|
| Project line coverage | 100% | must not fall |
| Test count | 1 | must not fall |
| Runtime dependencies | 0 | must not grow |

## Exceptions

An exception is a row in this table with an owner and an expiry date no more than 90 days out. `scripts/floor-guard.py` flags any new row, so it shows up in review.

| ID | Rule | Path | Reason | Owner | Expires |
|----|------|------|--------|-------|---------|
