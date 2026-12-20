# Pre-ship checklist: billing 1.0.0

## Ship verdict

**Not ready.** The source contains a hardcoded API key value. The only passing test checks that a number comes back unchanged, not that a billing operation succeeds.

Scope: local snapshot, 2026-12-19 (Asia/Shanghai). The inputs were `pyproject.toml`, `billing/app.py`, `billing/config.py` and `tests/test_app.py`. There was no Git history or deployment context. **pass** means the named check succeeded, **fail** means a check failed or a required project control is missing, and **unknown** means the evidence is insufficient.

## Checklist

- **Build — unknown.** `pyproject.toml:1` declares only the project name and version. All three Python files compiled in memory on Python 3.15.3. No release artifact or build result was supplied. Packaging was deferred to avoid copying the embedded key into a wheel.
- **Tests — pass.** Local pytest ran the entire supplied suite: 1 passed, exit 0. `tests/test_app.py:4` asserts only `charge(5) == 5`.
- **Billing behavior — unknown.** `billing/app.py:1` returns its argument. No specification or integration test establishes whether this is the intended behavior. Missing amounts, invalid amounts and payment failures are untested.
- **Type check — pass.** `ty` reported no errors in `billing` or `tests`. The unannotated `charge` function still has no declared amount type.
- **Lint — fail.** Ruff in isolated mode reported `I001` at `tests/test_app.py:1` (import spacing). This is a local style finding, not a failed CI job.
- **CI configuration — fail.** The snapshot contains no workflow or pipeline definition for building and testing a release.
- **CI result — unknown.** No external run tied to the candidate revision was supplied. Local pytest cannot establish CI status.
- **Environment — fail.** No `.env.example` or setup instructions explain required settings or local versus production configuration. `billing/config.py:1` assigns a literal rather than reading a runtime setting.
- **Secrets — fail.** `API_KEY` is a nonempty string in source. Its value is withheld. Whether it is active, committed, distributed or used in production is unknown.
- **Security basics: input validation — fail.** `charge` accepts the amount without a type or range check. No upstream validation contract is shown.
- **Security basics: authorization and defaults — unknown.** There is no caller policy, request handler or deployment configuration to establish who may charge or whether debug and cross-origin settings apply.
- **Monitoring — fail.** No health or smoke check, failure logging, metrics, alerts or operator instructions are included. Monitoring supplied by a consuming service is unknown.
- **Rollback — fail.** There is no documented known-good version, rollback criterion, restoration procedure or post-restore check. No schema change is visible; data recovery needs are unknown without release history.

## Blocking

- **Secrets:** Remove the literal before packaging. Drop the setting if unused; otherwise inject it from a secret store and document only its name. Have the credential owner check history and prior artifacts for exposure and revoke or rotate any real exposed key.
- **Billing safety:** Confirm what `charge` promises. Define and enforce valid amounts at the trusted boundary. Test success, rejected input and failure handling. If real charges are in scope, verify authorization and payment outcomes in a sandbox.

## Conditions to ship

- Document clean setup and provide CI evidence for the exact revision. Build the intended artifact, check its contents for secrets, then install and smoke-test it outside the source tree.
- Identify the operator and demonstrate a failure alert without leaking credentials. Document when to roll back, which version to restore and how to verify recovery. Rehearse in staging and address any persistent billing effects separately from code rollback.

## Nice to have

Fix the import spacing and record the lint policy. Add a consumer-facing note explaining the supported behavior of `charge`.

## Suggested next commands

Run from the project root. The first three commands reproduce local checks. Run the wheel build only after resolving the secret finding and confirming a wheel is the release target.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD" pytest -c pyproject.toml -p no:cacheprovider -q tests/test_app.py
ty check --project . --output-format concise billing tests
ruff check --isolated --no-cache --output-format concise billing tests
uv build --wheel
```
