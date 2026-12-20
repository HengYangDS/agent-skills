# Migrate YAML loading to `pydantic-settings`

Replace the reader without changing the YAML files or requiring callers to adopt model objects. Change imports separately from switching readers so either step can be reversed independently.

## 1. Establish the contract

The supplied `config_loader.py` returns `yaml.safe_load(open(path))`. The one visible caller, `app.py`, sets `CFG = load('config.yaml')` at import time. The reported 40 sites are the inventory target, not a verified count. No sample YAML or dependency manifest is included.

The loader maintainer inventories direct calls, aliases, re-exports, scripts, jobs and tests in the full tree. Reconcile the count with service owners, including downstream packages. Record each caller's owner, input shape, startup or reload timing, expected errors and smoke test. Baseline load failures, startup time and readiness before changing behavior.

Capture sanitized fixtures for actual configurations, relative and alternate paths, nested values, quoted numbers, unknown keys, omitted versus null fields, empty files, non-mapping roots, malformed YAML and missing or unreadable files. Record exact result types and values or the exception callers handle.

## 2. Run both readers behind one entry point

Pin a compatible `pydantic-settings[yaml]` release in the project's dependency lock. Build `app_settings.load(path)` using a `BaseSettings` schema derived from the fixtures. In `settings_customise_sources`, select only `YamlConfigSettingsSource` bound to the supplied path per call. Test with conflicting environment variables. Preserve working-directory resolution and file errors; a missing file must not become defaults.

For mappings, return a fresh Python dictionary using `model_dump(by_alias=True, exclude_unset=True)`. Preserve extra keys at every level and check for coercion. Test empty YAML (`None`), `false`, `0` and `[]` separately from `{}`: the built-in YAML source can collapse these into an empty mapping. Keep affected workloads on the original reader until parity is proven or their owners approve and test a separate contract change.

Move the original function unchanged behind a private backend. Make `config_loader.load` a counted forwarding shim to `app_settings.load`. One deployment setting, `CONFIG_READER`, selected before import, controls both entry points:

- `legacy` (initial default): run only the original reader.
- `shadow`: serve the original result or exception. Compare the candidate on the same immutable YAML revision; isolate candidate failures. Count differences by workload and category, never logging values or raw exceptions.
- `pydantic`: run only the replacement. Surface errors rather than silently falling back.

Count actual reader attempts and outcomes by workload, release and mode. Run both entry points against the fixtures and rehearse rollback in staging before a production canary.

## 3. Migrate callers in batches

Shadow one low-risk production workload, then each workload class. Require matching values, types and error behavior before switching any group. After a successful pilot, the maintainer announces advisory deprecation and supplies the import change: in `app.py`, replace `from config_loader import load` with `from app_settings import load`; leave `CFG` unchanged. Use the new import for all new callers.

The maintainer migrates one service or job group per review, leaving the serving reader unchanged. Its owner verifies startup, reload where applicable and the consumer smoke test in both serving modes in staging. Record each migrated site against the inventory. A broken import change can be reverted on its own.

## 4. Cut over by deployment

Set `CONFIG_READER=pydantic` for one low-risk instance, then the rest of its service, then successive groups. Restart each wave so import-time consumers actually reload. Advance only after a full startup and applicable job cycle with passing smoke tests and no regression against the baseline. Once all groups pass, make `pydantic` the default and stop shadow reads. Retain the override and last known-good release. Keep all YAML revisions readable by both versions throughout the rollback window.

## Rollback

On an unexplained difference, new validation failure, failed smoke test or readiness regression, the release owner stops promotion. Set `CONFIG_READER=legacy` for affected workloads and roll their processes or relaunch jobs. Both imports follow the switch. If startup fails before selection, redeploy the last known-good artifact with its matching configuration revision. Verify reader counts, readiness and the failing journey against baseline. Add a regression fixture and repeat shadow and canary checks before resuming.

## 5. Remove in a separate release

Remove the original reader only when **all** of the following hold:

- Every reconciled site (40 of 40 if confirmed, plus any discoveries) has owner acceptance. A fresh dependency scan shows all consumers use `app_settings.load`.
- For one full release cycle **and** at least one run of every scheduled or infrequent consumer, telemetry confirms successful replacement loads for every workload, zero shim calls and zero original reads, including shadow reads. Missing coverage or a rollback restarts the observation window.
- Parity and integration tests pass, production remains at baseline and the release owner signs off on ending switch-based rollback.

Delete the private reader, shim, selector, comparison instrumentation, obsolete tests, deployment settings and deprecation notices together. Keep the contract fixtures and YAML dependency required by the replacement. Recheck the dependency graph, run the suite and smoke-test a clean deployment. After removal, recovery means redeploying the retained compatible release, not flipping a flag.
