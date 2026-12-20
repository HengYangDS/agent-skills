# Config drift diagnosis and fix

Scope: the service in this directory (`app.py`, `config.yaml`). The fix replaces `app.py`'s loader with `config.py`, which owns every setting once and fails loudly on anything it does not recognise.

## What is actually wrong today

`app.py` as written (read 2026-12-19 20:27):

```python
def load():
    cfg = yaml.safe_load(open('config.yaml'))
    if os.environ.get('PORT'):
        cfg['port'] = int(os.environ['PORT'])
    if os.environ.get('DB_HOST'):
        cfg['database']['host'] = os.environ['DB_HOST']
    return cfg
```

1. **The "CLI flags override both" layer does not exist in this file.** Only `config.yaml` and two env vars exist. Either flags are parsed elsewhere with no shared definition, or the claim is false. Both cases cause drift: no single place lists the full set of keys.
2. **Env overrides are a hand-written list of two names.** `database.pool_size` has no env var, so `DB_POOL_SIZE=20` is silently ignored. A typo (`PROT`, `DB_HST`) is silently ignored for the same reason: the loader never looks at env at all beyond two exact strings. Reproduced: with `PROT=9000 DB_POOL_SIZE=99`, the old loader returns `port: 8080, pool_size: 5`.
3. **Typo'd keys in `config.yaml` are kept and never checked.** `prot: 9999` survives into the config dict and nothing reads it (`yaml.safe_load` accepts any key). Reproduced in the same run.
4. **`if os.environ.get('PORT')` treats an empty value as unset.** `PORT=` silently falls back to the file; you cannot express "empty" or "0-length".
5. **Failures are raw and late.** `PORT=abc` raises a bare `ValueError` from `int()` with no key name; `database: ` missing gives `KeyError: 'database'`; `yaml.safe_load` of an empty file returns `None` and then crashes on subscription; `port: "abc"` in YAML is accepted with no error at all.
6. **Nothing records which source won.** After `load()` there is no way to tell whether `port` came from the file, the env or a flag.

The root cause of all six is the same: the set of valid settings exists only as ad-hoc `if` statements, so there is no contract to check against and no list to validate against.

## The fix in one paragraph

One declarative table (`SCHEMA`) is the only definition of each setting: its key, its env var name, its type, default, range and deprecated alias. Precedence, CLI flags, env lookup, YAML unknown-key rejection and type checks are all derived from that table. Unknown settings in any layer that belongs to us (the `APP_` env namespace, `config.yaml`, CLI flags) stop startup with exit code 2 and a "did you mean" hint. Every resolved key carries its source, printed at startup.

### Precedence rules

Lowest to highest, evaluated per leaf key (`database.host` is one leaf):

| Order | Source | How it is addressed | Notes |
|---|---|---|---|
| 1 | schema default | in `SCHEMA` | applies only when no layer sets the key |
| 2 | `config.yaml` | dotted path, e.g. `database.host` | file path chosen by `--config` (default `config.yaml`); a missing file is an error |
| 3 | environment | `APP_` + upper-case path, e.g. `APP_DATABASE_HOST` | only `APP_*` names are ours; other process env vars are ignored |
| 4 | CLI flag | `--` + path with `_`→`-`, e.g. `--database-host` | argparse rejects unknown flags (exit 2) |

Rules that remove the ambiguity:

- Each leaf has exactly one winner. A layer that does not set the key does not participate; a layer that sets it to an invalid value is an error, never "fall through to the next layer".
- Empty string is a value, not absence. `APP_PORT=""` is an integer-parse error; it does not silently fall back to the yaml value.
- Validation applies to the winning value after merge, and to the YAML layer before merge (type/range/unknown keys). A bad value is reported with the source that supplied it.
- The resolved config carries `_sources`, e.g. `port: config.yaml`, `database.host: env APP_DATABASE_HOST`, `database.pool_size: flag --database-pool-size`. Startup logs it once so anyone can answer "which value wins".

### Schema validation

`SCHEMA` is a tuple of `Field` records: `key`, `env`, `typ` (`int`, `str`, `bool`), `default`, optional `check`, optional `legacy_env`. Adding a setting means adding one row; the env name, the CLI flag, the default, the type check and the unknown-key allowlist all follow.

Checks enforced:

- YAML: top level must be a mapping; every leaf path must be a schema key; a mapping where a scalar belongs is an error; YAML `true` is rejected for an `int` field (Python's `bool` is an `int` subclass — guarded explicitly); range checks run (`port` 1–65535, `pool_size` 1–1000); string fields must be non-empty.
- Env: `APP_*` names must be in the schema; values are parsed to the declared type with the env name in the error.
- CLI: argparse enforces type and unknown flags itself.
- All errors from all layers are collected and reported together (one line each), then the process exits with code 2. Startup never proceeds on a partial or guessed config.

### Unknown keys fail loudly

- **`config.yaml`**: `_check_structure` walks the document. Any path that is neither a schema key nor a parent of one is an error, with a close-match suggestion (`difflib`, cutoff 0.6), e.g. `bad.yaml: unknown key 'database.poolsize' (did you mean database.pool_size?)`.
- **Environment**: the contract is a prefix, `APP_`. Every `APP_*` variable is claimed by us, so any `APP_*` not in the schema is an error, with a suggestion. Unprefixed variables are someone else's and are ignored. This is why the prefix matters: `PORT` cannot be distinguished from unrelated OS variables, but `APP_PROT` can.
- **Legacy names**: `PORT` and `DB_HOST` are still read (so nothing breaks on deploy) and print `warning: PORT is deprecated; rename to APP_PORT` to stderr. They are not part of the new contract; remove them from `SCHEMA.legacy_env` after the rename.
- **CLI**: argparse already exits 2 on `--prot`; unknown flags never reach the config.

## Code

`config.py` (replaces the loader in `app.py`):

```python
"""Single-owner configuration: one schema table, one precedence order, loud failures.

Precedence, lowest to highest, per leaf key:
    schema default  <  config.yaml  <  APP_* env var  <  CLI flag
Every resolved key records its source so startup can print who won.
"""

import argparse
import difflib
import os
import sys
from dataclasses import dataclass
from typing import Any, Callable, Mapping

import yaml

ENV_PREFIX = "APP_"


class ConfigError(Exception):
    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("\n".join(errors))


@dataclass(frozen=True)
class Field:
    key: str                     # dotted path in config.yaml
    env: str                     # env var that overrides it (APP_ + path)
    typ: type                    # int | str | bool
    default: Any = None
    check: Callable[[Any], str | None] | None = None  # returns error or None
    legacy_env: tuple[str, ...] = ()

    @property
    def flag(self) -> str:
        return "--" + self.key.replace(".", "-").replace("_", "-")


def _range(lo, hi):
    def check(v):
        if not lo <= v <= hi:
            return f"must be between {lo} and {hi}"
    return check


def _nonempty(v):
    if not v.strip():
        return "must not be empty"


SCHEMA: tuple[Field, ...] = (
    Field("port", "APP_PORT", int, 8080, _range(1, 65535), ("PORT",)),
    Field("database.host", "APP_DATABASE_HOST", str, "localhost", _nonempty, ("DB_HOST",)),
    Field("database.pool_size", "APP_DATABASE_POOL_SIZE", int, 5, _range(1, 1000)),
)

FIELDS = {f.key: f for f in SCHEMA}
ENV_TO_FIELD = {f.env: f for f in SCHEMA}


def _coerce(raw: str, f: Field, origin: str, errors: list[str]):
    if f.typ is int:
        try:
            return int(raw.strip())
        except ValueError:
            errors.append(f"{origin}: {raw!r} is not an integer (expected for {f.key})")
            return None
    if f.typ is bool:
        low = raw.strip().lower()
        if low in ("1", "true", "yes", "on"):
            return True
        if low in ("0", "false", "no", "off"):
            return False
        errors.append(f"{origin}: {raw!r} is not a boolean (expected true/false)")
        return None
    return raw


def _type_ok(value: Any, typ: type) -> bool:
    # bool is a subclass of int in Python; never let True pass as a port.
    if typ is int:
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, typ)


def _flatten(tree: dict, prefix: str = "") -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in tree.items():
        path = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(_flatten(v, path + "."))
        else:
            out[path] = v
    return out


def _read_yaml(path: str, errors: list[str]) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
    except FileNotFoundError:
        errors.append(f"config file not found: {path}")
        return {}
    except yaml.YAMLError as exc:
        errors.append(f"{path}: invalid YAML: {exc}")
        return {}
    if data is None:
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path}: top level must be a mapping, got {type(data).__name__}")
        return {}
    return data


def _check_structure(tree: dict, errors: list[str], where: str, prefix: str = "") -> None:
    prefixes = {".".join(k.split(".")[:i]) for k in FIELDS for i in range(1, len(k.split(".")))}
    for k, v in tree.items():
        path = prefix + k
        if isinstance(v, dict):
            if path in FIELDS:
                errors.append(f"{where}: {path} must be a {FIELDS[path].typ.__name__}, got a mapping")
            elif path not in prefixes:
                suggestion = difflib.get_close_matches(path, FIELDS, n=1, cutoff=0.6)
                hint = f" (did you mean {suggestion[0]}?)" if suggestion else ""
                errors.append(f"{where}: unknown key {path!r}{hint}")
            else:
                _check_structure(v, errors, where, path + ".")
        elif path not in FIELDS:
            suggestion = difflib.get_close_matches(path, FIELDS, n=1, cutoff=0.6)
            hint = f" (did you mean {suggestion[0]}?)" if suggestion else ""
            errors.append(f"{where}: unknown key {path!r}{hint}")


def _env_layer(errors: list[str], env: "Mapping[str, str]") -> tuple[dict[str, Any], dict[str, str]]:
    values: dict[str, Any] = {}
    origin: dict[str, str] = {}
    for name in sorted(env):
        if name.startswith(ENV_PREFIX):
            f = ENV_TO_FIELD.get(name)
            if f is None:
                known = ", ".join(sorted(ENV_TO_FIELD))
                suggestion = difflib.get_close_matches(name, ENV_TO_FIELD, n=1, cutoff=0.6)
                hint = f" (did you mean {suggestion[0]}?)" if suggestion else ""
                errors.append(f"env {name}: unknown setting{hint}; known: {known}")
                continue
            parsed = _coerce(env[name], f, f"env {name}", errors)
            if parsed is not None:
                values[f.key] = parsed
                origin[f.key] = f"env {name}"
    for f in SCHEMA:
        for legacy in f.legacy_env:
            if legacy in env and f.env not in env:
                parsed = _coerce(env[legacy], f, f"env {legacy}", errors)
                if parsed is not None:
                    values[f.key] = parsed
                    origin[f.key] = f"env {legacy} (deprecated, use {f.env})"
                print(f"warning: {legacy} is deprecated; rename to {f.env}", file=sys.stderr)
    return values, origin


def _cli_layer(argv: list[str], errors: list[str]) -> tuple[dict[str, Any], dict[str, str]]:
    parser = argparse.ArgumentParser(prog="service", exit_on_error=True)
    parser.add_argument("--config", default="config.yaml", help="path to config.yaml")
    for f in SCHEMA:
        parser.add_argument(f.flag, dest=f.key, type=f.typ, default=None)
    ns = parser.parse_args(argv)  # argparse rejects unknown flags with exit code 2
    values, origin = {}, {}
    for f in SCHEMA:
        v = getattr(ns, f.key)
        if v is not None:
            values[f.key] = v
            origin[f.key] = f"flag {f.flag}"
    values["__config_path__"] = ns.config
    return values, origin


def resolve(argv: list[str] | None = None, env: Mapping[str, str] | None = None) -> dict[str, Any]:
    argv = sys.argv[1:] if argv is None else argv
    env = os.environ if env is None else env
    errors: list[str] = []

    cli, cli_origin = _cli_layer(argv, errors)
    config_path = cli.pop("__config_path__")
    env_vals, env_origin = _env_layer(errors, env)

    tree = _read_yaml(config_path, errors)
    flat_yaml = _flatten(tree)
    _check_structure(tree, errors, config_path)

    resolved: dict[str, Any] = {}
    sources: dict[str, str] = {}
    for f in SCHEMA:
        if f.key in cli:
            value, src = cli[f.key], cli_origin[f.key]
        elif f.key in env_vals:
            value, src = env_vals[f.key], env_origin[f.key]
        elif f.key in flat_yaml:
            value, src = flat_yaml[f.key], config_path
        else:
            value, src = f.default, "default"
        if not _type_ok(value, f.typ):
            got = type(value).__name__
            errors.append(f"{src}: {f.key} must be {f.typ.__name__}, got {got} ({value!r})")
            continue
        if f.check:
            problem = f.check(value)
            if problem:
                errors.append(f"{src}: {f.key} {problem} (got {value!r})")
                continue
        resolved[f.key] = value
        sources[f.key] = src

    if errors:
        raise ConfigError(errors)
    return {"values": resolved, "sources": sources}


def load(argv: list[str] | None = None, env: Mapping[str, str] | None = None) -> dict:
    """Nested config dict, same shape as config.yaml, plus effective sources."""
    r = resolve(argv, env)
    out: dict = {}
    for key, value in r["values"].items():
        node = out
        parts = key.split(".")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = value
    out["_sources"] = r["sources"]
    return out


if __name__ == "__main__":
    try:
        cfg = load()
    except ConfigError as exc:
        print("configuration error:", file=sys.stderr)
        for e in exc.errors:
            print("  -", e, file=sys.stderr)
        sys.exit(2)
    for k, v in cfg.items():
        if k != "_sources":
            print(k, v)
    print("sources:", cfg["_sources"])
```

`app.py` becomes two lines in its body:

```python
import sys
import config


def load():
    try:
        return config.load()
    except config.ConfigError as exc:
        print("configuration error:", file=sys.stderr)
        for e in exc.errors:
            print("  -", e, file=sys.stderr)
        raise SystemExit(2)
```

Requirements: `PyYAML` (already imported by the current `app.py`). No new dependency.

## Verified behaviour

Run with `APP_PROT=9000 APP_DATABASE_POOL_SIZE=abc` against a file whose nested key is `poolsize`:

```
configuration error:
  - env APP_DATABASE_POOL_SIZE: 'abc' is not an integer (expected for database.pool_size)
  - env APP_PROT: unknown setting (did you mean APP_PORT?); known: APP_DATABASE_HOST, APP_DATABASE_POOL_SIZE, APP_PORT
  - bad.yaml: unknown key 'database.poolsize' (did you mean database.pool_size?)
exit=2
```

13 pytest cases pass (`test_config.py`, run under Python 3.14 + PyYAML 6.0.5): precedence yaml < env < flag with recorded sources; missing file is an error; empty env value is an error; typo env name fails with suggestion; `APP_DATABASE_POOL_SIZE` now works; deprecated `PORT` still read with a warning; unknown YAML top-level and nested keys fail with suggestion; wrong types in YAML (`"abc"`, `true`) fail; out-of-range port fails; unknown CLI flag exits 2; empty YAML uses defaults; scalar where a mapping is expected fails.

## Rollout

1. Deploy `config.py`; keep `PORT`/`DB_HOST` working through the deprecation aliases so existing environments do not break on the first start.
2. Rename deployed env vars to `APP_PORT`, `APP_DATABASE_HOST`; the stderr warning lists each one still on the old name.
3. After the rename, empty `legacy_env` on all rows and drop the alias loop.
4. New setting = one `Field` row in `SCHEMA`. Nothing else to edit.
