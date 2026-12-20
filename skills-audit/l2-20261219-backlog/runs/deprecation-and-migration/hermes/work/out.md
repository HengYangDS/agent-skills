# Migrating config_loader.py to pydantic-settings

Goal: every config read goes through one pydantic-settings model. `config_loader.load(path)` returns an untyped `dict`, so a missing or misspelled key only fails at use. The new model validates the whole file at load, gives typed attributes, and reads `CONFIG_*` env overrides. 40 call sites consume the dict directly; none of them changes its own logic, only how it gets its values.

## The new module

One file, `config/settings.py`.

- `class Settings(BaseSettings)` declares every key the YAML files contain today, with the type and default the callers already assume. Unknown keys are ignored at first (`extra="ignore"`) so the existing files load unchanged; switching to `extra="forbid"` is part of the removal condition below, not this migration.
- `Settings.from_yaml(path)` reads the file with `yaml.safe_load` and validates it. pydantic-settings still handles env overrides (`model_config = SettingsConfigDict(env_prefix="CONFIG_")`), which the old loader never had.
- A compatibility facade, `config/loader.py`: `load(path)` returns `Settings.from_yaml(path).model_dump()`. It has the old name's shape, so any call site not yet migrated keeps working with no edit.

The old `config_loader.py` stays untouched until the last phase. It is the fallback.

## Phases

1. **Model + facade (one PR).** Write `settings.py` with the full schema and `loader.py` as above. Add a parity test: for every YAML file in the repo and every fixture, `Settings.from_yaml(p).model_dump() == yaml.safe_load(open(p))`. Fix the schema until it passes. No call site changes. Rollback: delete two new files.
2. **Dual-read guard (one PR).** Add a test or import-lint hook that fails when a module under `config/` or `app/` imports `config_loader` directly. This prevents new code from joining the 40. It does not fail yet on the existing 40; a checked-in allowlist of those paths is the starting point and can only shrink.
3. **Migrate call sites in batches of ~10.** In each batch, change `from config_loader import load; CFG = load(p)` to `from config.loader import load`, or, better where the call site reads named keys, to `from config.settings import Settings; CFG = Settings.from_yaml(p)` and attribute access. One PR per batch. Remove each migrated path from the allowlist. Run the parity test and the existing test suite; a failing site means the schema has a gap, fix the schema in the same batch.
4. **Cutover.** When the allowlist is empty, switch `config/loader.py` to raise `DeprecationWarning` on import (or log once), and add a CI step that fails on any `config_loader` import outside tests. Merge only when main is green on that step.
5. **Remove the old loader.** Delete `config_loader.py`, the facade `config/loader.py`, and the allowlist test.

## Coexistence

Old and new run side by side for the whole migration. The facade makes both return the same dict, and the parity test proves it on every YAML file in the repo. Only one direction of dependency exists: new code depends on `config_loader` only through the facade, and `config_loader.py` never imports anything new. If the parity test fails after a schema change, the schema is wrong, not the old loader.

During step 3, a call site is migrated only when its batch's tests pass; a half-migrated site is reverted by reverting its batch commit, not patched around.

## Cutover

Cutover is the moment `config_loader` stops being importable from application code: allowlist empty, guard green, one release shipped and observed. There is no runtime flag and no per-site toggle; the code itself is the switch. This is a one-way door for a single commit; the previous commit is the rollback.

## Rollback

- Before cutover: `git revert` the batch commit. The old loader was never removed, so nothing else needs to change.
- At cutover: revert the cutover commit; the allowlist and the old import path return in the same revert.
- After removal: revert the removal commit. Do not keep `config_loader.py` as a tombstone on main; the git history is the archive.

## Removal condition for the old loader

All of these must hold in one commit:

1. The allowlist of `config_loader` importers is empty and the guard test fails on any new import.
2. The parity test passes for every YAML file and fixture in the repo.
3. The full test suite passes on the cutover commit, and one release has shipped from it without a config-load incident.
4. No external consumer (script, plugin, deployment config, docs command) imports `config_loader`; checked by a repo-wide search for the name outside tests and history.

When all four hold, delete `config_loader.py` and the facade in the next PR. If any is unproved, keep the file and say why in the PR.
