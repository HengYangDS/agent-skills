# Configuration and interface reference

Every input the tool reads and every output it writes. Source: `legacy/report.py`, `legacy/run.sh`.

## Inputs

| Input | Where it comes from | Default | Effect |
| --- | --- | --- | --- |
| Positional argument | `sys.argv[1]` of `report.py` | `orders.csv` | Path to the input CSV. Ignored when started through `run.sh`, which always passes `orders.csv` relative to the `legacy/` folder. |
| `OUT_DIR` | Environment variable | `.` (the current directory, which `run.sh` sets to `legacy/`) | Directory where `summary.txt` is written. Must already exist. |
| Input CSV header | First row of the input file | none | Must contain a column named `amount` exactly (lower case). Other columns are ignored. Rows are comma-separated, read with the default CSV dialect and the platform default encoding. |
| `amount` value per row | Each data row | none | Parsed with Python `float`. Anything that does not parse is skipped silently. |

No other environment variables, flags, or configuration files are read.

## Outputs

| Output | Where | Format |
| --- | --- | --- |
| Summary file | `<OUT_DIR>/summary.txt`, overwritten each run | One line: `total=<integer>` followed by a newline. The integer is the float sum of `amount * 100` truncated toward zero. |

## Exit status and errors

- Success, including runs where every row was skipped, exits 0 with no console output.
- A missing input file, a missing `OUT_DIR`, or an `amount` of `NaN`/`inf` ends with an uncaught Python traceback and a non-zero exit status.
