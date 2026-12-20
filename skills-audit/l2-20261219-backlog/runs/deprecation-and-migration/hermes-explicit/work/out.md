# Migrating `config_loader.py` to pydantic-settings

Current state: `config_loader.load(path)` returns `yaml.safe_load(...)` as a raw dict.
40 call sites depend on that dict (key lookup, `.get()`, no validation, no env overrides).
The replacement is a `pydantic-settings` `BaseSettings` model (`AppSettings`) fed by the
same YAML file plus environment variables.

This is a **compulsory** migration: keeping two loaders doubles the semantics of
"what the config is", and the typed replacement is what lets keys be checked at startup.

## Phase 0 — Pin the observable contract first

Before writing the model, record what the old loader actually does so the new one can be
compared against it:

- Collect the real key set from production `config.yaml` files and from every `cfg[...]` /
  `cfg.get(...)` in the 40 call sites. Any key read by a call site must be a field.
- Note the coercions call sites rely on: `"true"` vs `True`, numeric strings, `None`
  values, missing keys that `.get(k, default)` supplies vs keys that must be present.
- Decide for each: keep behaviour identical in the model, or record the deliberate
  difference and fix the call sites that depended on it (those fixes belong in Phase 2,
  not hidden in the model).

Model settings that protect parity:

- `extra="allow"` initially, so an unknown key in a config file does not break startup
  until Phase 4 audits it; tighten to `extra="forbid"` only after the key set is closed.
- Explicit validators/type choices wherever pydantic's coercion would differ from raw YAML
  (e.g. `bool` from `"yes"`, int from `"1.0"`).
- Configure the YAML source explicitly (`YamlConfigSettingsSource`) rather than relying on
  `BaseSettings`'s default env-only loading; keep the file path injected, never hard-coded.

## Phase 1 — Build the replacement alongside the old loader

Add `settings.py` with `AppSettings(BaseSettings)` and one factory
`get_settings(path)`. Do not touch `config_loader.py` or any call site in this phase.

Acceptance for the model itself:

- A parity test loads every fixture `config.yaml` through both `config_loader.load` and
  `get_settings(...).model_dump()` and asserts equal dicts (modulo documented differences).
- Missing required key → `ValidationError` naming the key, replacing the old
  `KeyError`/`None` failure.
- Environment override works for at least one nested key (`APP_<SECTION>__<KEY>`).

## Phase 2 — Coexist: adapter + per-site switch

Old and new run side by side with **no change to config files**. The config file stays
the single source; nothing is written twice, so there is no dual-write to reconcile.

Coexistence shape:

- `config_loader.load(path)` keeps its signature and stays untouched. It is the rollback
  target for the whole migration.
- A thin adapter `settings_compat.load(path) -> AppSettings` wraps `get_settings` for call
  sites that are not ready to take the typed object.
- A single module-level switch (`CONFIG_BACKEND = "legacy" | "typed"`, env-overridable)
  read in one place — the app entry point that builds `CFG` — picks which object runs.
  Not one flag per call site: 40 flags is 40 things to remember to remove.
- In `"typed"` mode with `SHADOW_CHECK=1`, the app loads both and logs a structured diff
  on any mismatch (key, old value, new value) without failing the request. This shadow
  comparison is the evidence gate for the next phase.

Migrate call sites in batches by module/feature, each batch one small commit:

1. Replace `cfg["key"]` with `settings.key` (or nested attribute), fixing any type
   difference the parity test surfaced.
2. Run the batch's tests plus the shadow check.
3. Remove that batch's raw-dict access; do not leave a half-converted function.

The switch defaults to `"legacy"` until every batch is converted and the shadow log is
clean; flipping it is the cutover, not a per-batch event.

## Phase 3 — Cutover

1. Run the app in `"typed"` + shadow mode for one release cycle on real configs; require
   zero diff entries.
2. Flip `CONFIG_BACKEND` default to `"typed"` in one commit. Old path still present and
   reachable by setting the env var back.
3. Verify: startup succeeds on all deployed config files, env overrides behave, and the
   parity + shadow tests pass against the deployed configs.

## Rollback

- **During Phase 2:** nothing to roll back beyond the batch's commit; legacy is still the
  default and `config_loader.load` is unchanged.
- **After cutover:** set `CONFIG_BACKEND=legacy` (no code deploy) or revert the single
  cutover commit. Config files were never migrated or rewritten, so there is no data or
  schema rollback to perform.
- **After Phase 4 (loader removed):** rollback is `git revert` of the removal commit. Keep
  the removal and the cutover as separate commits so this stays a one-commit revert.

## Phase 4 — Remove the old loader (removal condition)

Remove `config_loader.py` only when all of these hold at the same commit:

- Zero call sites read a raw dict: `config_loader` has no imports outside its own test,
  `CFG` is typed (`AppSettings`) at the entry point, and a repo search for `config_loader`
  / `CFG[` finds nothing live.
- All 40 call sites are converted (checked against the Phase 0 inventory list, not by
  memory of the count).
- Shadow mode has run with zero diffs for one release cycle, and the `CONFIG_BACKEND`
  switch and `SHADOW_CHECK` flag have been removed, because after removal there is only
  one backend and a flag selecting a missing one is dead config.
- `extra="forbid"` is on and every deployed config file validates, so unknown keys are
  caught by the schema rather than silently dropped.
- `config_loader`'s tests and any docs describing the dict interface are deleted with it.

Then, in a separate commit: delete `config_loader.py`, its tests, and the Phase 2 adapter
and switch. Announce the removal in the changelog as the end of the deprecation.
