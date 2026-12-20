# Ship checklist — billing 1.0.0

## Ship verdict

Not ready. The repository is a two-function skeleton: `charge()` returns its argument unchanged, the only test asserts that identity, and there is no CI, packaging metadata, env contract, monitoring or rollback path. It also carries a key literal in source.

## Checklist

| Area | Item | Status | Reason |
| --- | --- | --- | --- |
| Build | App builds / installs | fail | `pyproject.toml` has only `[project] name` and `version`: no `[build-system]`, no package config, no dependencies. Nothing declares how `billing` is built or installed. |
| Build | Imports work without hacks | fail | `python3 -m pytest` cannot import the package (`ModuleNotFoundError: No module named 'billing'`) unless `PYTHONPATH=.` is set. |
| Build | Typecheck / lint | unknown | No linter or typechecker is configured or declared. |
| Tests | Test suite runs | fail | `python3 -m pytest` exits 1: pytest is not installed in the environment and is not declared as a dev dependency. With `PYTHONPATH=.` a plain `python3 -c "from billing.app import charge; assert charge(5)==5"` passes. |
| Tests | Tests cover behaviour | fail | The only test (`tests/test_app.py`) checks `charge(5) == 5`, matching a function that just returns `amount`. No coverage of invalid amounts, negative/zero values, charge failures, or config loading. |
| CI | Pipeline exists and passes | fail | No `.github/`, `.gitlab-ci.yml`, or other CI config; the directory is not a git repository at all, so there is no revision history or CI run to read. |
| Env and secrets | No secrets in source | fail | `billing/config.py:1` hardcodes `API_KEY = 'sk-liv...cdef'`. The value looks redacted, but a key literal is in source and there is no secret-management or env-var path. |
| Env and secrets | `.env.example` matches required vars | fail | No `.env.example` and no env-var reads; `config.py` defines a constant instead. Required runtime config is undocumented. |
| Env and secrets | Prod vs local config understood | unknown | No deploy config, no environment split, no documentation of one. |
| Security basics | Authz on sensitive mutations | fail | `charge(amount)` performs an unauthenticated money operation with no caller identity or authorization check. |
| Security basics | Input validated at boundary | fail | `charge` accepts any value and returns it; no type, positivity, or range validation. |
| Security basics | Dangerous defaults removed | unknown | No web surface, CORS or debug flags exist to check; the hardcoded key is covered above. |
| Operability | Health / smoke path | fail | No health endpoint and no smoke script; the package exposes only `charge`. |
| Operability | Logging sufficient, no secret leaks | fail | No logging anywhere; failures in a charge path would be invisible. |
| Operability | Migration / data plan | unknown | No schema or persistence layer exists, so nothing to migrate; a payments service would need one before real use. |
| Product | Primary user flow works | fail | `charge` echoes its input and records nothing; there is no payment provider call, persistence, or idempotency. |
| Product | Error and empty states | fail | No error handling; every input returns as if it were a successful charge. |
| Docs | README setup works | fail | No README exists. |
| Docs | Breaking changes noted | unknown | No releases, changelog or git history to compare against. |
| Docs | Rollback plan clear | fail | No git repository, no versioned release, no rollback or migration procedure. |
| Docs | Monitoring / alerting | fail | No metrics, logs, or alerting hooks in the codebase. |

## Blocking

- No build/install metadata — `pyproject.toml` lacks `[build-system]` and package config — add setuptools (or chosen backend) and verify `pip install -e . && python3 -m pytest`.
- Test runner missing — declare pytest as a dev dependency; current suite covers only an identity function — add tests for validation and failure paths.
- Secret literal in `billing/config.py:1` — move to an environment variable read at runtime, add `.env.example`, rotate the key if it was ever real.
- `charge()` is not a payment operation — it returns its argument with no validation, auth, persistence, or provider integration — implement the real flow or cut the claim.
- No CI, no git repository — initialise version control and add a CI job that installs and runs the tests.
- No monitoring, health path, README or rollback plan — add a smoke check and document deploy/rollback before release.

## Conditions to ship

- Packaging succeeds in a clean environment and the test command runs without `PYTHONPATH` overrides.
- The key is read from the environment and is absent from the repo and history.
- `charge` validates its input (type, > 0), is idempotent, and has an authorization boundary.
- CI runs the test suite on push and fails the release on a red run.

## Nice to have

- Type checker and linter configured in `pyproject.toml`.
- Changelog and release tagging.
- Logging with request/charge correlation IDs and a metrics hook.

## Suggested next commands

- `python3 -m pip install -e . && python3 -m pytest -q` — prove install and test path once metadata and pytest are added.
- `git init && git add -A && git commit -m "baseline"` — start history before any further change.
- `python3 -c "import billing.config"` after moving the key to `os.environ` to confirm no key literal remains.
