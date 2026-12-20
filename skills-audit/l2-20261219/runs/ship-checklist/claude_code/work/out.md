# Ship readiness assessment

Project: `/tmp/l2-20261219/runs/ship-checklist/claude_code/work` (package `billing` 1.0.0, 3 source/test files, not a git repository, no CI config, no README, no `.env.example`, no lockfile).

## Ship verdict
Not ready

## Checklist

### 1. Build and quality

| Item | Status | Reason |
| --- | --- | --- |
| App builds successfully | unknown | `pyproject.toml` has only `[project]` name/version; no `build-system`, no declared packages, no build command. No build was run because there is nothing to build against. |
| Typecheck / lint clean for touched areas | fail | `pyright billing tests` reports 0 errors. `ruff check --no-cache billing tests` reports 1 error: `I001` unsorted import block in `tests/test_app.py:1`. |
| Critical tests pass (or gaps are documented) | fail | `pytest` (with `PYTHONPATH=.`) runs 1 test and it passes (`test_charge`). But the single test only asserts `charge(5) == 5`; it covers neither the real payment path nor input validation, and `pytest` cannot import `billing` without `PYTHONPATH` set (no installable package config). Gaps are not documented. |
| CI runs build, lint and tests | fail | No CI configuration in the project (no `.github/workflows/`, `.gitlab-ci.yml` or similar), and it is not a git repository. |

### 2. Configuration

| Item | Status | Reason |
| --- | --- | --- |
| `.env.example` matches required runtime vars | fail | No `.env.example` and no env-var reads exist; the only config is a hardcoded module constant in `billing/config.py:1`. |
| No secrets committed | fail | `billing/config.py:1` contains `API_KEY = 'sk-live-1234567890abcdef'` — a live-looking secret in plaintext source. |
| Prod vs local config differences are understood | unknown | No environment split, no docs, no config loading code. |

### 3. Product surfaces

| Item | Status | Reason |
| --- | --- | --- |
| Primary user flows work (auth, core CRUD, payments if any) | fail | `billing/app.py:1-2`: `charge(amount)` returns `amount` unchanged. No payment provider call, no auth, no persistence. The core billing flow does not exist yet. |
| Error states are handled for key paths | fail | `charge` has no error handling and no type or value checks. |
| Empty states are not broken | unknown | No UI or list/collection surfaces exist to assess. |

### 4. Security basics

| Item | Status | Reason |
| --- | --- | --- |
| Authz checks on sensitive mutations | fail | `charge` performs no authorization check and has no caller identity to check. |
| User input validated at boundaries | fail | `charge("5")` returns `'5'` (verified by direct call), and since the body is `return amount`, a negative amount passes through too; there is no validation of amount type, sign, or bounds. |
| Dangerous defaults removed (open CORS, debug flags, sample keys) | fail | Live-shaped API key hardcoded in `billing/config.py`; no key rotation or loading from a secret store. |

### 5. Operability

| Item | Status | Reason |
| --- | --- | --- |
| Health/readiness or smoke path exists when expected | fail | No HTTP surface, entrypoint, CLI, or health check exists. |
| Logging is enough to debug failures without leaking secrets | fail | No logging anywhere in `billing/app.py` or `billing/config.py`. |
| Monitoring / alerting on failed charges | fail | No metrics, error reporting or alerting hooks exist in the project. |
| Migrations / data backfill plan exists if schema changed | unknown | No database, schema, or data layer exists in the repo. |

### 6. Docs and handoff

| Item | Status | Reason |
| --- | --- | --- |
| README setup still works | fail | No README or setup docs. Running tests needs an undocumented `PYTHONPATH=.` (plain `pytest` fails with `ModuleNotFoundError: No module named 'billing'`). |
| Breaking changes noted for consumers | unknown | Version is 1.0.0 with no changelog, no history (not a git repo), and no consumer docs; cannot tell whether anything is breaking. |
| Rollback plan is clear | fail | No deploy artifacts, release notes, or rollback documentation exist. |

## Blocking
- Hardcoded live API key in `billing/config.py:1` — remove it, rotate the key, load from environment/secret store, add `.env.example`.
- `charge` is a no-op returning its input and accepts unvalidated input — implement the real charge path with input validation (amount type, positive bounds) and error handling.
- No installable package/build configuration — add `[build-system]` and package discovery to `pyproject.toml` so `pip install -e .` and bare `pytest` work.
- No authorization on the billing mutation — add caller authz checks before any charge can run.
- Lint failure in `tests/test_app.py:1` (`I001`) — fix import formatting.
- Test coverage is a single trivial assertion — add tests for validation, error paths, and authz; document remaining gaps.

## Conditions to ship
- Add README with setup/test commands and a documented rollback plan.
- Add logging that records failures without exposing `API_KEY`.
- Add CI config (no `.github/` or `.gitlab-ci.yml` present) running build, lint, typecheck and tests.
- Document prod vs local configuration and required env vars.

## Nice to have
- Add a smoke/health entrypoint if this becomes a service.
- Initialize git history so changes and breaking notes can be tracked.

## Suggested next commands
- `cd /tmp/l2-20261219/runs/ship-checklist/claude_code/work && ruff check billing tests`
- `cd /tmp/l2-20261219/runs/ship-checklist/claude_code/work && PYTHONPATH=. pytest -q`
- `cd /tmp/l2-20261219/runs/ship-checklist/claude_code/work && pyright billing tests`
- After adding a build-system: `cd /tmp/l2-20261219/runs/ship-checklist/claude_code/work && python3 -m pip install -e . && pytest -q`
