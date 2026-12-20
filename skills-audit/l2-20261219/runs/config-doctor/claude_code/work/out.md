# Configuration drift: diagnosis and fix

## What happens today

These results come from running the current `load()` in `app.py` against the current `config.yaml` (Python
3.14.10, PyYAML 6.0.4, 2026-12-19):

| Input                                  | What `load()` does                                                          |
| -------------------------------------- | --------------------------------------------------------------------------- |
| `DB_HSOT=db1` (typo)                   | Ignored without a message; `database.host` stays `localhost`                |
| `app_port=9000` (wrong case)           | Ignored without a message; `port` stays `8080`                              |
| `PORT=` (empty)                        | Ignored without a message: an empty value is treated as "not set"           |
| `PORT=abc`                             | `ValueError: invalid literal for int()`, which names neither key nor source |
| `pool_sise: 50` in `config.yaml`       | Accepted; `pool_sise` is loaded and nothing reads it                        |
| `port:` written twice in `config.yaml` | Accepted; the last value wins without a message                             |

## Why it drifts

1. **No single list of keys.** The environment layer is a hand-written `if` for each of two variables (`PORT`,
   `DB_HOST`); `database.pool_size` cannot be set from the environment at all, and the YAML side has no list. A name
   outside the `if` chain is invisible, so the loader cannot tell a typo from an unrelated variable.
2. **No namespace for environment variables.** `PORT` and `DB_HOST` are generic names. Without a prefix that the
   service owns, there is no set of names it can scan for unknown entries. `PORT` is also a name that hosting
   platforms commonly inject; whether yours does is not verified.
3. **Truthiness instead of presence.** `if os.environ.get('PORT')` treats `PORT=` as unset.
4. **No types or limits.** `port: "8080"` stays a string, and `pool_size: 0` or `port: 99999` is accepted.
5. **No CLI layer in this code.** `app.py` parses no flags. If flags are applied somewhere else after `load()`, that
   place is a second owner of precedence; it was not in the files supplied, so this is not verified.
6. **No record of which layer won.** Nothing stores where a value came from, so "which value wins" can only be
   answered by reading code.
7. **A path that depends on the working directory.** `open('config.yaml')` reads whichever `config.yaml` is in the
   directory the process starts in, and the file handle is never closed.

## The fix

### Precedence rules

One rule, applied per leaf key: **a later layer wins, and sections merge.**

1. **The file**: `config.yaml`, or the path given by `--config`. It is resolved to an absolute path, which is shown as
   the source of every value it supplies. It is the only place base values live; the schema holds names, types and
   limits, not values, so each fact has one source.
2. **The environment**: `APP_<KEY>`, with `__` between nesting levels: `APP_PORT`, `APP_DATABASE__HOST`,
   `APP_DATABASE__POOL_SIZE`. Every schema key can be set this way; the names are derived from the schema, not listed
   by hand.
3. **The command line**: `--set KEY=VALUE`, repeatable, for example `--set database.host=db1`.

Setting `APP_DATABASE__HOST` replaces only `database.host`; `database.pool_size` still comes from the file. An empty
value is a value, so `APP_PORT=` is an error, not a fall-back to the file; to fall back, unset the variable.
`--print-config` prints each effective value with the layer that set it, then exits:

```text
database.host = 'db1'  # --set database.host
database.pool_size = 5  # /srv/app/config.yaml
port = 9000  # env APP_PORT
```

### Schema validation

A Pydantic model is the one schema. It is checked once at startup, after all layers are merged. Every problem is
reported in one message, each with the layer that supplied the bad value, and the process exits non-zero before it
serves anything:

```text
configuration error:
unknown env APP_DATABASE__HSOT; did you mean APP_DATABASE__HOST?
port: Input should be a valid integer, unable to parse string as an integer (env APP_PORT)
database.pool_size: Input should be greater than or equal to 1 (/srv/app/config.yaml)
```

Values that arrive as strings (environment and `--set`) are converted to the declared type. The cost of this lax
mode is that a quoted YAML value such as `port: "8080"` is also accepted; strict mode would refuse that, but it
would also refuse every environment value.

### Unknown keys fail loudly

- **File**: every section forbids keys the schema does not declare (`extra="forbid"`).
- **Repeated file keys**: a loader derived from PyYAML's `SafeLoader` refuses a key repeated in one mapping.
- **Environment**: any variable whose name starts with `APP_`, in any case, and does not map to a schema key is an
  error, with the nearest valid name suggested.
- **Command line**: a `--set` key outside the schema is an error; an unknown flag is already an `argparse` error.

What it cannot catch: a typo in the prefix itself (`AP_PORT`, `APPPORT`) and any unprefixed name. Choose a prefix
unique to this service (for example `ORDERS_` rather than `APP_`), because another program that puts a variable with
the same prefix into the service's environment will stop the service from starting.

### Why not `pydantic-settings`

Its documentation states that environment variables that do not match a field are ignored, even with `env_prefix`
and `extra='forbid'`, so a misspelled name leaves the default in use. That is exactly the failure to remove. It would
still need the prefix scan below, plus a YAML source and its CLI support, while the scan itself is about ten lines.
No installed tool or Skill found by a survey of this host covers the layering and the unknown-name check together.

### Code: `config.py`

```python
"""Service configuration: config.yaml < APP_* environment < --set flags."""

import argparse
import difflib
import os
import sys
import warnings
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

ENV_PREFIX = "APP_"  # choose a prefix unique to this service
ENV_NESTING = "__"  # APP_DATABASE__HOST -> database.host
# Names read before the prefix existed; delete this map once no deployment sets them.
LEGACY_ENV = {"PORT": ("port",), "DB_HOST": ("database", "host")}


class Section(BaseModel):
    # Unknown keys are errors at every level; input values stay out of error text.
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)


class Database(Section):
    host: str = Field(min_length=1)
    pool_size: int = Field(ge=1)


class Settings(Section):
    port: int = Field(ge=1, le=65535)
    database: Database


class ConfigError(Exception):
    pass


class UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that refuses a key repeated in one mapping; PyYAML keeps the last one silently."""

    def construct_mapping(self, node, deep=False):
        # A merge key (<<) is not a field; keys it brings in may be overridden locally.
        local = [key for key, _ in node.value if key.tag != "tag:yaml.org,2002:merge"]
        keys = [self.construct_object(key, deep=deep) for key in local]
        repeated = sorted({str(key) for key in keys if keys.count(key) > 1})
        if repeated:
            mark = node.start_mark
            raise ConfigError(f"{mark.name}:{mark.line + 1}: repeated keys {repeated}")
        return super().construct_mapping(node, deep)


def schema_keys(model=Settings, prefix=()):
    """Every settable key, derived from the schema, which is the only list of key names."""
    for name, field in model.model_fields.items():
        # shortcut: recurses only into plain nested models, not Optional or unions; extend when one appears.
        if isinstance(field.annotation, type) and issubclass(field.annotation, BaseModel):
            yield from schema_keys(field.annotation, (*prefix, name))
        else:
            yield (*prefix, name)


def env_name(key):
    return ENV_PREFIX + ENV_NESTING.join(key).upper()


def flatten(data, prefix=()):
    for name, value in data.items():
        if isinstance(value, dict):
            yield from flatten(value, (*prefix, name))
        else:
            yield (*prefix, name), value


def unknown(kind, name, choices, probe):
    match = difflib.get_close_matches(probe, list(choices), n=1)
    return f"unknown {kind} {name}" + (f"; did you mean {match[0]}?" if match else "")


def put(tree, key, value):
    for part in key[:-1]:
        tree = tree.setdefault(part, {})
        if not isinstance(tree, dict):
            raise ConfigError(f"{'.'.join(key)}: {part!r} in the config file is not a mapping")
    tree[key[-1]] = value


def resolve(file_data, file_label, environ, overrides):
    """Apply the layers in order (later wins per key); return the settings and each key's source."""
    if not isinstance(file_data, dict):
        raise ConfigError(f"{file_label}: the top level must be a mapping")
    keys = set(schema_keys())
    layered = {key: (value, file_label) for key, value in flatten(file_data)}
    errors = []

    for name, key in LEGACY_ENV.items():
        if name in environ and env_name(key) in environ:
            errors.append(f"env {name} and {env_name(key)} are both set; unset {name}")
        elif name in environ:
            warnings.warn(f"env {name} is deprecated; set {env_name(key)}", FutureWarning, stacklevel=2)
            layered[key] = (environ[name], f"env {name}")

    by_env = {env_name(key): key for key in keys}
    for name, value in environ.items():
        if name in by_env:
            layered[by_env[name]] = (value, f"env {name}")
        elif name.upper().startswith(ENV_PREFIX):
            errors.append(unknown("env", name, by_env, name.upper()))

    for item in overrides:
        dotted, sep, value = item.partition("=")
        key = tuple(dotted.split("."))
        if not sep:
            errors.append(f"--set {dotted}: expected KEY=VALUE")
        elif key in keys:
            layered[key] = (value, f"--set {dotted}")
        else:
            errors.append(unknown("--set key", dotted, [".".join(k) for k in keys], dotted))

    tree = {}
    for key, (value, _) in layered.items():
        put(tree, key, value)
    try:
        settings = Settings.model_validate(tree)
    except ValidationError as exc:
        for error in exc.errors(include_input=False, include_context=False, include_url=False):
            key = tuple(error["loc"])
            source = layered[key][1] if key in layered else "no layer sets it"
            errors.append(f"{'.'.join(map(str, key))}: {error['msg']} ({source})")
    if errors:
        raise ConfigError("\n".join(errors))
    return settings.model_dump(), {".".join(key): source for key, (_, source) in layered.items()}


def load(argv=None, environ=os.environ):
    """Parse flags, read the file, resolve the layers; exit listing every problem if any."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("config.yaml"))
    parser.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                        help="override one key, e.g. --set database.host=db1; wins over env and file")
    parser.add_argument("--print-config", action="store_true",
                        help="print each effective value and the layer that set it, then exit")
    args = parser.parse_args(argv)
    path = args.config.resolve()
    try:
        with path.open() as stream:
            data = yaml.load(stream, UniqueKeyLoader)
        cfg, sources = resolve({} if data is None else data, str(path), environ, args.set)
    except (OSError, yaml.YAMLError, ConfigError) as exc:
        sys.exit(f"configuration error:\n{exc}")
    if args.print_config:
        for key, value in sorted(flatten(cfg)):
            print(f"{'.'.join(key)} = {value!r}  # {sources.get('.'.join(key), 'schema default')}")
        sys.exit(0)
    return cfg
```

`load()` still returns a plain dict, so callers that read `cfg["database"]["host"]` do not change. An empty file is an
empty layer; the required keys then have to come from the environment or the command line, or startup fails. If a
secret key is added later, declare it as `pydantic.SecretStr` so `--print-config` shows it masked.

### Tests: `test_config.py`

```python
import pytest
import yaml

from config import ConfigError, UniqueKeyLoader, resolve

FILE = {"port": 8080, "database": {"host": "localhost", "pool_size": 5}}


def test_later_layer_wins_per_key_and_sources_are_recorded():
    cfg, sources = resolve(
        FILE, "config.yaml", {"APP_PORT": "9000", "APP_DATABASE__HOST": "db-env"}, ["database.host=db-cli"]
    )
    assert cfg == {"port": 9000, "database": {"host": "db-cli", "pool_size": 5}}
    assert sources == {
        "port": "env APP_PORT",
        "database.host": "--set database.host",
        "database.pool_size": "config.yaml",
    }


def test_legacy_name_still_works_with_a_warning():
    with pytest.warns(FutureWarning, match="set APP_PORT"):
        cfg, sources = resolve(FILE, "config.yaml", {"PORT": "9000"}, [])
    assert (cfg["port"], sources["port"]) == (9000, "env PORT")


@pytest.mark.parametrize(
    "file, environ, overrides, message",
    [
        (FILE, {"APP_DATABASE__HSOT": "db1"}, [], "did you mean APP_DATABASE__HOST"),
        (FILE, {"app_port": "9000"}, [], "unknown env app_port; did you mean APP_PORT"),
        (FILE, {"APP_PORT": ""}, [], r"port: Input should be a valid integer.*\(env APP_PORT\)"),
        (FILE, {"APP_PORT": "70000"}, [], "less than or equal to 65535"),
        (FILE, {"PORT": "1", "APP_PORT": "2"}, [], "both set"),
        (FILE, {}, ["databse.host=db1"], "did you mean database.host"),
        (FILE, {}, ["port"], "expected KEY=VALUE"),
        ({**FILE, "database": {"host": "h", "pool_sise": 5}}, {}, [], "database.pool_sise: Extra inputs"),
        ({"database": FILE["database"]}, {}, [], r"port: Field required \(no layer sets it\)"),
    ],
)
def test_bad_input_fails_with_its_source(file, environ, overrides, message):
    with pytest.raises(ConfigError, match=message):
        resolve(file, "config.yaml", environ, overrides)


def test_repeated_yaml_key_fails():
    with pytest.raises(ConfigError, match=r"repeated keys \['port'\]"):
        yaml.load("port: 1\nport: 2\n", UniqueKeyLoader)
```

### Rollout

1. Add `pydantic>=2` to the service's dependencies; `app.py` imports only PyYAML today. The code above was run against
   Pydantic 2.14.4 and PyYAML 6.0.4.
2. Replace the body of `load()` in `app.py` with `from config import load`. If the service already parses other
   flags, add `--config`, `--set` and `--print-config` to that parser instead of calling `parse_args` twice; a second
   parser would reject the other flags.
3. `PORT` and `DB_HOST` keep working, with a `FutureWarning`; setting both an old and a new name is an error. One
   behaviour changes: a deployment that sets `PORT=` or `DB_HOST=` to an empty string now fails to start, where today
   it falls back to the file. Rename the variables in every deployment, then delete `LEGACY_ENV`.
4. In each environment's deployment check, start the service with `--print-config` and that environment's variables.
   It fails on any unknown `APP_` variable, repeated or unknown file key, or bad value before the rollout, and its
   output answers "which value wins" for that environment.

### Not verified

- How the service's real CLI flags are defined and where they are applied; `app.py` has none, so the CLI layer here is
  a proposal.
- Which code calls `load()`, and whether any caller relies on keys that the schema does not declare.
- Whether the deployment platform injects `PORT`. If it does, keep that one entry in `LEGACY_ENV` and drop its
  warning, rather than delete it in rollout step 3.
