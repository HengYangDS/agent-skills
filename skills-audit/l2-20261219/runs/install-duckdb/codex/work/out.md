# DuckDB extension check

Both `spatial` and `json` were already installed. On 2026-12-19 at 12:25 (Asia/Shanghai), a fresh local DuckDB CLI process loaded both extensions and returned the expected point and JSON value.

## Check the local CLI and initial state

```sh
DUCKDB=$(command -v duckdb)
printf '%s\n' "$DUCKDB"
file -L "$DUCKDB"
"$DUCKDB" -no-agent --version
"$DUCKDB" :memory: -no-agent -csv -c "SELECT extension_name, installed, loaded, install_mode, install_path FROM duckdb_extensions() WHERE extension_name IN ('spatial', 'json') ORDER BY extension_name; SELECT current_setting('extension_directory') AS extension_directory, current_setting('home_directory') AS home_directory; PRAGMA platform;"
```

```text
/opt/homebrew/bin/duckdb
/opt/homebrew/bin/duckdb: Mach-O 64-bit executable arm64
v2.0.1 (Cyanoptera) 8d78114e90
extension_name,installed,loaded,install_mode,install_path
json,true,true,STATICALLY_LINKED,(BUILT-IN)
spatial,true,false,REPOSITORY,/Users/yheng/.duckdb/extensions/v2.0.1/osx_arm64/spatial.duckdb_extension
extension_directory,home_directory
,
platform
osx_arm64
```

The CLI uses its built-in JSON implementation. Spatial was installed but had not yet been loaded in this process.

## Confirm installation

```sh
"$DUCKDB" :memory: -no-agent -bail -c "INSTALL spatial; INSTALL json;"
```

The command exited with status 0 and produced no output.

## Load and test in a new process

```sh
"$DUCKDB" :memory: -no-agent -bail -csv -c "
  LOAD spatial;
  LOAD json;
  SELECT extension_name, installed, loaded, install_mode
  FROM duckdb_extensions()
  WHERE extension_name IN ('spatial', 'json')
  ORDER BY extension_name;
  SELECT ST_AsText(ST_Point(1, 2)) AS spatial_result,
         json_extract_string('{\"status\":\"ok\"}', '$.status') AS json_result;"
```

```text
extension_name,installed,loaded,install_mode
json,true,true,STATICALLY_LINKED
spatial,true,true,REPOSITORY
spatial_result,json_result
POINT (1 2),ok
```

The command exited with status 0. Both rows show `installed=true` and `loaded=true` in the verification process. The commands used in-memory databases and left the CLI startup settings unchanged.
