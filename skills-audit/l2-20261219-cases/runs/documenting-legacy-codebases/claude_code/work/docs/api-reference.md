# API reference

Reference for the command-line surface and the file formats of `legacy/run.sh` and `legacy/report.py`.

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

## Entry point: `sh legacy/run.sh`

| Property | Value |
| --- | --- |
| Interpreter | The file has a `/bin/sh` shebang but mode 0644, so invoke it as `sh legacy/run.sh`; direct execution fails with permission denied |
| Arguments | None accepted; caller arguments are ignored |
| Working directory | The wrapper changes to its own directory first |
| Input | `orders.csv` in the wrapper's directory, passed as the first argument to the Python script |
| Output | `summary.txt` in the wrapper's directory, or in `OUT_DIR` resolved from the wrapper's directory |
| Exit code | The Python script's exit code |

## Entry point: `python3 legacy/report.py [input.csv] [ignored...]`

| Position | Name | Required | Default | Behavior |
| --- | --- | --- | --- | --- |
| 0 | Script path | Yes | none | Run with a Python 3 interpreter |
| 1 | Input CSV path | No | `orders.csv` in the current directory | Opened for reading; any string is accepted, including option-like strings |
| 2 and later | Ignored | No | none | Never read |

The output path is `OUT_DIR` joined with `/summary.txt`. `OUT_DIR` defaults to `.`, the current directory. The directory must exist before the run.

Exit codes: `0` on success, `1` on an uncaught Python exception (missing input, missing output directory, unwritable output, non-finite total). A CSV schema mismatch or a skipped row still exits `0`.

## Input format: order CSV

| Property | Value |
| --- | --- |
| Format | CSV parsed by the Python standard library CSV reader |
| Header row | Required; the first line is always consumed as column names |
| Required column | `amount`, matched by exact header text, case-sensitive, with no byte-order-mark handling |
| Other columns | Ignored; may appear in any order and quantity |
| Duplicate `amount` columns | The last matching column in the header wins |
| Value parsing | Python float conversion; accepts decimals, signs, leading and trailing whitespace, scientific notation, `nan`, `inf`, `-inf`, and `infinity` |
| Rows with invalid or missing values | Skipped silently; contribute zero |
| Encoding | Platform default encoding, UTF-8 on this host; no byte-order mark handling |
| Empty file | Accepted; produces `total=0` |
| Header-only file | Accepted; produces `total=0` |
| Headerless file | The first line becomes the header and its values are not data; a file whose first line is `amount` and second line is `5` yields `total=500` |

Sample accepted input:

```csv
order_id,amount
1001,10.50
1002,0.29
```

With that input the output is `total=1079`.

## Output format: `summary.txt`

| Property | Value |
| --- | --- |
| Encoding | Platform default encoding, UTF-8 on this host |
| Lines | Exactly one line, terminated by a newline |
| Content | `total=<integer>` |
| Integer rule | The accumulated floating-point total converted with integer formatting; truncates toward zero, no thousands separators, no currency symbol |
| Write mode | Open for writing (create or truncate), then write; no atomic rename, no temporary file |
| Example | A single row of `10.999` yields `total=1099`; a single row of `0.29` yields `total=28` |
