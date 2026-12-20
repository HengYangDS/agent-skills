# Make configuration precedence observable

## What drifts today

`app.py:3–9` reads `config.yaml` relative to the working directory, then checks only `PORT` and `DB_HOST`. It neither parses flags nor validates the result. No CLI entry point is present in the supplied files. Changing the launch directory can select a different file, and a misspelled database override can silently point the service at `localhost`.

I called `load()` with the supplied YAML and isolated test inputs. With `--port 9090` on the argument list and `PORT=9000`, it returned `9000`, not `9090`. With `DB_HSOT=db.test` and an empty `PORT`, it returned `localhost` and `8080`. It also accepted `PORT=70000` and ignored `DB_POOL_SIZE=20`, leaving the pool at `5`. These are loader results, not observations of a deployed service.

## Proposed contract

Use one field table in the loader to define the schema, exact environment names, CLI options and diagnostic labels. The YAML values below come from `config.yaml:1–4`; they are not hidden defaults. The `APP_` names, flags and constraints are proposed.

| YAML path            | File value  | Environment        | Existing alias | CLI              | Required final value               |
| -------------------- | ----------- | ------------------ | -------------- | ---------------- | ---------------------------------- |
| `port`               | `8080`      | `APP_PORT`         | `PORT`         | `--port`         | Integer from 1 through 65535       |
| `database.host`      | `localhost` | `APP_DB_HOST`      | `DB_HOST`      | `--db-host`      | Nonempty string without whitespace |
| `database.pool_size` | `5`         | `APP_DB_POOL_SIZE` | None           | `--db-pool-size` | Integer of at least 1              |

**Highest priority first: explicit CLI flag > present environment variable > YAML leaf.** Resolve each path independently. Overriding `database.host` must preserve `database.pool_size`. An omitted flag contributes nothing; parser defaults must never override the environment. Only absence permits fallback. An empty string, null, false or zero is an explicit input and fails these field rules rather than disappearing.

## Implement once at startup

1. Have the entry point pass the resolved file path, environment and explicit arguments to `load`. Pin the file path in the launch configuration. Require a readable file and one safe YAML mapping. Reject duplicate keys during parsing, before a dictionary can overwrite them. Accept only `port` and `database` at the root and only `host` and `pool_size` inside the `database` mapping. Report unknown paths even if a higher layer supplies the correct field.
2. Reserve `APP_` for this service. Enumerate **every** name with that prefix before looking up values. Reject the difference from the field table; never filter to known names first. Also accept the two exact legacy aliases. Reject two names for the same path in one layer, even if their values match. Leave unrelated inherited names such as `PATH` alone.
3. Validate the entire service-specific environment block in deployment checks **before** mixing it with inherited variables. Use the same table, including aliases, so `DB_HSOT`, `PORRT` and a broken prefix fail there. Move deployments to the prefixed names one field at a time. In a mixed process environment alone, an unprefixed typo cannot reliably be distinguished from an unrelated variable.
4. Parse the full CLI with exact option names, no abbreviations, no ignored leftovers and no repeated settings. Validate each layer as a partial schema **before** merging, including values that will be overridden. For integer fields, require actual YAML integers (not booleans or quoted numbers); for environment and CLI text, require a full match of `[0-9]+`, convert in base 10, then check the range. Reject malformed values such as `9000x` without falling back.
5. Apply YAML, environment, then CLI in that order. For each supplied leaf, replace its typed value and record its source together. Require all three paths in the final schema, then pass that single validated configuration to every consumer. Do not reread the environment downstream.

On any error, write the source, offending name or path, and expected rule to stderr and exit with status `2` before opening a listener or database connection. Suggest a close known spelling when available, but never autocorrect. For example:

```text
env: unknown APP_DB_HSOT; did you mean APP_DB_HOST (database.host)?
config.yaml: unknown database.pool_szie; expected database.pool_size
CLI: --port (port) must be an integer in 1..65535
```

On success, log the resolved file path and one line per leaf at startup. Show only approved non-sensitive values and source names, never raw environment contents, credentials or a full configuration dump. For the sample file with `PORT=9000`, `APP_DB_HOST=db.test` and `--port 9090`:

```text
port=9090             source=CLI --port (overrode env PORT, config.yaml:port)
database.host=<redacted> source=env APP_DB_HOST (overrode config.yaml:database.host)
database.pool_size=5  source=config.yaml:database.pool_size
```

## Acceptance checks for the fix

Run the same startup resolver with isolated fixtures. Assert both the value and the winning source on success. For each invalid startup case, assert status `2`, the named source and field on stderr, and no listener or database activity.

| Input against the sample file                                        | Expected result                                            |
| -------------------------------------------------------------------- | ---------------------------------------------------------- |
| No overrides; then `PORT=9000`; then also `--port 9090`              | `8080` from YAML; `9000` from environment; `9090` from CLI |
| `DB_HOST=db.test` and inherited `PATH`                               | Host from `DB_HOST`; pool size `5` from YAML               |
| `APP_DB_HSOT`, YAML `database.pool_szie`, or `--por`, separately     | Reject each unknown name at its own source                 |
| Empty `PORT` with `--port 9090`, YAML `port: true`, or pool size `0` | Reject each bad value, including the shadowed one          |
| Both `PORT` and `APP_PORT`, or two YAML `port` keys                  | Reject the ambiguous layer                                 |
| Remove `database.host` without supplying an override                 | Report the missing required path after merging             |
| Declare `DB_HSOT` in the service environment block                   | Deployment check fails before launch                       |
