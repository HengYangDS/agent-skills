# System overview

The reporting tool is a two-file script in `legacy/` that reads an order CSV and writes one total to a text file. It has no packages, services, database, or network use; its only dependencies are three Python standard-library modules.

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

## Boundary and dependency map

- `legacy/report.py` is the whole implementation: 16 lines, using only the Python standard library modules for CSV parsing, process arguments, and environment lookup.
- `legacy/run.sh` is a three-line wrapper that changes to the script directory and invokes the Python script on a fixed input file.
- External dependencies: none. Third-party packages: none. Configuration files: none.
- External systems: none. The tool reads one local file and writes one local file.

## Entry points

| Entry point | Invocation | Input | Output |
| --- | --- | --- | --- |
| Wrapper script | `sh legacy/run.sh` (the file lacks its executable bit; see [findings.md](findings.md)) | `legacy/orders.csv`, beside the script | `legacy/summary.txt`, or `summary.txt` under `OUT_DIR` relative to `legacy/` |
| Python script | `python3 legacy/report.py [csv-path]` | The path in the first argument, or `orders.csv` in the current directory | `summary.txt` in the current directory, or under `OUT_DIR` |

Both forms write the same single-line output. Argument and environment handling are specified in [api-reference.md](api-reference.md) and [config-reference.md](config-reference.md).

## Data flow

1. The input is a CSV file with a header row. The tool reads every row as a mapping from column name to string value.
2. For each row, the tool reads the value in the `amount` column, converts it to a floating-point number, multiplies by 100, and adds it to a running total. A row whose conversion or lookup raises an exception is skipped without a message.
3. The tool formats the total as one line, `total=<integer>`, and overwrites the output file.

The tool sums the `amount` column across all rows; every other column is ignored. A diagram of the run is in [processes.md](processes.md).

## What to watch out for

The behaviors most likely to surprise a caller are detailed in [report-pipeline.md](report-pipeline.md) and listed with source locations in [findings.md](findings.md). The short list: malformed or unsupported amounts are dropped silently, fractional cents are truncated rather than rounded, a missing `amount` column exits successfully with `total=0`, a non-finite amount crashes after truncating the output file, and the output directory must already exist.
