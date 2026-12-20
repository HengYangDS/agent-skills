# Migration plan: `config_loader.py` to pydantic-settings

## Starting point

`config_loader.load(path)` is `yaml.safe_load(open(path))`. It returns whatever the YAML yields (a dict, `None` for an
empty file, a list if the top level is a list), with no validation, no defaults and no environment overrides, and it
leaks the file handle. It has 40 call sites; `app.py` calls it at import time (`CFG = load('config.yaml')`).

We own every call site, so we migrate them ourselves (the churn rule): no deadline is announced and nobody else is
asked to move. If Phase 0 finds consumers outside the repository, they are added to the inventory and migrated the
same way.

The config files themselves are not changed by any phase. No key is renamed or reformatted during this migration, so
no rollback ever needs to restore data. A key rename is a separate expand/contract change after this one.

## What changes in behaviour

Under Hyrum's law, each row below is something some caller may depend on. The parity test (Phase 1) and the shadow
phase (Phase 2) exist to prove each row in practice.

| Behaviour     | Legacy loader                                          | pydantic-settings default                                        | Decision for this migration                                                                              |
| ------------- | ------------------------------------------------------ | ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| Return value  | plain `dict`, read with `cfg['x']` or `.get`           | model instance, read as `cfg.x`                                  | The adapter keeps returning a dict until each call site is migrated                                      |
| Missing file  | `FileNotFoundError`                                    | file skipped silently; defaults or a required-field error follow | `get_settings()` checks the file exists and raises `FileNotFoundError`, as before                        |
| Empty file    | `None`                                                 | `{}`                                                             | Inventory looks for callers that test for `None`; each one is fixed before Phase 3                       |
| Unknown keys  | kept                                                   | `extra='forbid'`: `ValidationError`                              | Model every key found in every real file; keep `forbid` so typos fail loudly                             |
| Env variables | ignored                                                | env source is active and outranks files placed after it          | Sources are `(init_settings, YamlConfigSettingsSource)` only; env overrides are a later, separate change |
| Bad values    | `KeyError`/`TypeError` at first use, if ever           | `ValidationError` at load                                        | Intended. Shadow finds configs that only "worked" because a bad key was never read                       |
| Types         | raw YAML 1.1 types (`yes` is `True`, dates are `date`) | coerced to the declared type; a `str` field rejects a `bool`     | Declare each field as the type YAML yields today; the parity test proves equality                        |
| Identity      | a fresh dict on every call                             | one cached instance shared by all callers                        | `frozen=True`; callers that mutate their config are found in Phase 0 and changed first                   |

## Phases

Each phase is its own deploy and can be undone on its own (see Rollback).

### Phase 0: inventory and baseline (no behaviour change)

1. List every call site (`rg -n "config_loader" .`) and record, for each: the path it passes, the keys it reads, how
   it reads them (subscript, `.get`, `in`, iteration), whether it mutates the result, tests it for `None`, or passes
   the dict on to other code.
2. Collect every real config file, including any rendered at deploy time outside the repository, and any scripts,
   notebooks, cron jobs or other repositories that import `config_loader`.
3. Add a characterization test that snapshots `load(file)` for every collected file.
4. Add the dependency `pydantic-settings[yaml]` through the project's normal dependency review. PyYAML is already
   used, and the extra keeps it.
5. Add an importer allowlist: a file listing exactly the modules that still import `config_loader`, and one CI test
   asserting that the set of importers **equals** the allowlist. Each migration batch removes its own lines, and a
   new import fails CI.

Exit: the inventory covers all 40 call sites and every config file; the allowlist and the CI test are green.

### Phase 1: build the replacement beside the old loader

Add `settings.py`. Its fields mirror the current files exactly: nested sections are `BaseModel` subclasses, keys that
are not Python identifiers get `Field(alias=...)`, and no new defaults are added during the migration.

```python
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict, YamlConfigSettingsSource


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(yaml_file="config.yaml", frozen=True)  # extra='forbid' is the default

    @classmethod
    def settings_customise_sources(cls, settings_cls, init_settings, env_settings, dotenv_settings, file_secret_settings):
        return (init_settings, YamlConfigSettingsSource(settings_cls))  # no env/dotenv: parity with the legacy loader


@lru_cache
def get_settings() -> AppSettings:
    path = Path(AppSettings.model_config["yaml_file"])
    if not path.is_file():  # pydantic-settings skips a missing file silently; the legacy loader raised
        raise FileNotFoundError(path)
    return AppSettings()
```

If Phase 0 finds call sites loading more than `config.yaml`, each distinct file gets its own subclass with its own
`yaml_file`. The path stays relative to the working directory, as it is today.

Turn `config_loader.load` into an adapter with the same signature. The environment variable `CONFIG_BACKEND` selects
the backend inside it:

- `legacy` (default): today's code, with `open` moved into a `with` block.
- `shadow`: returns the legacy result, also builds `AppSettings` and compares
  `model_dump(by_alias=True, exclude_unset=True)` with the legacy dict. It logs the paths of differing keys, never
  their values (config may hold secrets), and never raises: an exception while building the new value is logged as a
  difference.
- `new`: returns `get_settings().model_dump(by_alias=True, exclude_unset=True)`, a fresh dict on every call as before.
  It raises if `path` is not the file the model reads, so it never silently reads a different file.
- Any other value raises at startup.

Add a parity test: for every collected file, the `new` result equals the legacy result. This test is the main gate.
It also proves that `exclude_unset=True` reproduces the legacy dict's key set.

Exit: the parity test and the adapter's tests for all three modes are green. Production still runs `legacy`.

### Phase 2: shadow in every environment

Set `CONFIG_BACKEND=shadow` one environment at a time (dev, staging, production). This phase can be skipped only if
Phase 0 proved that every config file in use is in the repository and covered by the parity test.

Exit: every environment has started and run under `shadow` for the agreed bake period (suggested: one week, including
at least one deploy and one restart), with zero logged differences and zero validation errors.

### Phase 3: cut over the parsing path

Set `CONFIG_BACKEND=new` one environment at a time. Call sites do not change: they still receive a dict, now produced
by pydantic-settings. This is the one cutover point, and undoing it takes no code change.

From here on there is one parser: migrated and unmigrated call sites both read the same `get_settings()` instance.
New config keys go into `AppSettings` only; `config_loader` gets no new features.

Exit: production has run `new` for the bake period with no rollback.

### Phase 4: migrate the 40 call sites to typed access

Migrate in batches, one module or package per pull request, low-risk modules first:

- Replace `load('config.yaml')['db']['host']` with `get_settings().db.host`.
- Keep the call where it was: an import-time load stays at import time, so startup still fails in the same place.
- Remove the batch's modules from the importer allowlist in the same pull request.
- Run the batch's tests; each pull request can be reverted alone.

Exit: the importer allowlist is empty.

### Phase 5: remove the old loader

Only once the removal condition below holds, remove in one pull request: `config_loader.py`, its tests, the
`CONFIG_BACKEND` handling and every deploy setting of it, the shadow comparison, the characterization snapshots and
the allowlist test. Convert the parity fixtures into plain `AppSettings` tests. A direct PyYAML dependency stays only
if other code imports `yaml`.

## How old and new coexist

| Phase | What call sites receive                          | Who parses the file                                   | Flag that matters                             |
| ----- | ------------------------------------------------ | ----------------------------------------------------- | --------------------------------------------- |
| 0–1   | dict                                             | legacy loader                                         | none (`legacy`)                               |
| 2     | dict                                             | legacy loader; pydantic-settings runs and is compared | `shadow`                                      |
| 3     | dict                                             | pydantic-settings                                     | `new`                                         |
| 4     | dict at unmigrated sites, model at migrated ones | pydantic-settings for both                            | `new`; `legacy` affects unmigrated sites only |
| 5     | model                                            | pydantic-settings                                     | flag removed                                  |

## Rollback

| Phase | Trigger                                                | Action                                                                                                          | Needs a deploy?                        |
| ----- | ------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| 0–1   | a test or CI problem                                   | revert the pull request                                                                                         | yes, but nothing in production uses it |
| 2     | the shadow path misbehaves (errors escape, slow start) | set `CONFIG_BACKEND=legacy` and restart                                                                         | no                                     |
| 3     | startup `ValidationError`, or a behaviour difference   | set `CONFIG_BACKEND=legacy` and restart; fix the model; rerun Phase 2 for that environment                      | no                                     |
| 4     | a regression in one batch                              | revert that batch's pull request (its allowlist lines come back with it); the flag does not help migrated sites | yes                                    |
| 5     | anything                                               | revert the removal commit, which restores the loader and the flag                                               | yes                                    |

No phase writes to the config files, so no rollback restores data.

## Condition for removing the old loader

All of these hold, each checked at the time of removal:

1. The importer allowlist is empty and the CI equality test passes with it empty: no module in the repository imports
   `config_loader`.
2. No consumer outside the repository imports it: the scripts, notebooks, cron jobs and other repositories listed in
   Phase 0 have been searched again.
3. Every environment has run `CONFIG_BACKEND=new` for the bake period since the last Phase 4 batch landed, with no
   rollback.
4. No deploy configuration sets `CONFIG_BACKEND` to `legacy` or `shadow`.

## Out of scope

- Environment-variable, `.env` or secret overrides: a separate change once the old loader is gone, because each
  changes which value wins.
- Renaming or restructuring config keys.
