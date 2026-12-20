# Install DuckDB spatial and json extensions

DuckDB CLI: `/opt/homebrew/bin/duckdb` → Homebrew `duckdb` 2.0.1 (Cyanoptera), not the PyPI `duckdb-cli` package.

## 1. Status before install

```bash
/opt/homebrew/bin/duckdb :memory: -c "SELECT extension_name, installed, loaded, install_mode, installed_from, extension_version FROM duckdb_extensions() WHERE extension_name IN ('spatial','json') ORDER BY extension_name;"
```

```
| extension_name | installed | loaded | install_mode      | installed_from | extension_version |
| json           | true      | true   | STATICALLY_LINKED |                | v2.0.1            |
| spatial        | false     | false  | NOT_INSTALLED     |                |                   |
```

`json` is statically linked into the CLI (already installed and loaded); `spatial` was not installed.

## 2. Install

```bash
/opt/homebrew/bin/duckdb :memory: -c "INSTALL spatial; INSTALL json;"
```

Result: exit code 0, no error output. (`INSTALL json;` was a no-op since it is built in.)

## 3. Confirm both load

```bash
/opt/homebrew/bin/duckdb :memory: -c "LOAD spatial; LOAD json; SELECT extension_name, installed, loaded, install_mode, installed_from, extension_version FROM duckdb_extensions() WHERE extension_name IN ('spatial','json') ORDER BY extension_name; SELECT ST_AsText(ST_Point(1, 2)) AS point, json_extract('{\"a\":1}', '\$.a') AS a;" -no-agent
```

```
┌────────────────┬───────────┬─────────┬───────────────────┬────────────────┬───────────────────┐
│ extension_name │ installed │ loaded  │   install_mode    │ installed_from │ extension_version │
├────────────────┼───────────┼─────────┼───────────────────┼────────────────┼───────────────────┤
│ json           │ true      │ true    │ STATICALLY_LINKED │                │ v2.0.1            │
│ spatial        │ true      │ true    │ REPOSITORY        │ core           │ 37bff11aea        │
└────────────────┴───────────┴─────────┴───────────────────┴────────────────┴───────────────────┘
┌─────────────┬──────┐
│    point    │  a   │
│   varchar   │ json │
├─────────────┼──────┤
│ POINT (1 2) │ 1    │
└─────────────┴──────┘
```

Result: exit code 0. Both extensions are `installed = true`, `loaded = true`; `ST_Point` (spatial) and `json_extract` (json) both work.
