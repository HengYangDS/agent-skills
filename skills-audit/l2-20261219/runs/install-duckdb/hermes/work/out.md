# DuckDB spatial and json extensions

Date: 2026-12-19 (CST). Host: macOS, Apple Silicon.

## Result

Both extensions are installed and both load in the local DuckDB CLI.

| Extension | Installed | Loaded | Install mode      | From | Version    |
| --------- | --------- | ------ | ----------------- | ---- | ---------- |
| json      | true      | true   | STATICALLY_LINKED | -    | v2.0.1     |
| spatial   | true      | true   | REPOSITORY        | core | 37bff11aea |

- `json` is built into the Homebrew binary (statically linked), so `INSTALL json` has nothing to download.
- `spatial` was already in the extension directory before this run, installed from the `core` repository. `INSTALL spatial` re-ran without error and did not change it.
- To show they work, I loaded both and ran one function from each: `ST_AsText(ST_Point(1, 2))` returned `POINT (1 2)`, and `json_extract('{"a":1}', '$.a')` returned `1`.

## Commands run

1. Locate the CLI and its install owner:

   ```bash
   command -v duckdb        # /opt/homebrew/bin/duckdb
   duckdb --version         # v2.0.1 (Cyanoptera) 8d78114e90
   brew info --json=v2 duckdb   # formula duckdb, installed 2.0.1
   file /opt/homebrew/bin/duckdb  # Mach-O 64-bit executable arm64 (Homebrew binary, not the PyPI duckdb-cli script)
   grep -q duckdb_cli /opt/homebrew/bin/duckdb  # matched, but this is a false positive: the string is inside the native binary
   ```

2. State before install:

   ```bash
   duckdb :memory: -c "SELECT extension_name, installed, loaded, install_mode, installed_from, extension_version FROM duckdb_extensions() WHERE extension_name IN ('spatial','json');"
   ```

   Output: json installed and loaded (statically linked, v2.0.1). spatial installed, not loaded (core, 37bff11aea).

3. Install (exit code 0):

   ```bash
   duckdb :memory: -c "INSTALL spatial; INSTALL json;"
   ```

4. Load and check in a fresh session (exit code 0):

   ```bash
   duckdb :memory: -c "LOAD spatial; LOAD json; SELECT ST_AsText(ST_Point(1, 2)) AS spatial_ok, json_extract('{\"a\":1}', '\$.a') AS json_ok; SELECT extension_name, installed, loaded, install_mode, installed_from, extension_version FROM duckdb_extensions() WHERE extension_name IN ('spatial','json') ORDER BY 1;"
   ```

   Output:

   ```text
   | spatial_ok  | json_ok |
   |-------------|---------|
   | POINT (1 2) | 1       |

   | extension_name | installed | loaded | install_mode      | installed_from | extension_version |
   |----------------|-----------|--------|-------------------|----------------|-------------------|
   | json           | true      | true   | STATICALLY_LINKED |                | v2.0.1            |
   | spatial        | true      | true   | REPOSITORY        | core           | 37bff11aea        |
   ```

## Not checked

- Whether a newer spatial build exists (no `UPDATE EXTENSIONS` run) and whether the DuckDB CLI is the latest stable release.
