# Overview

Describes `legacy/report.py` and `legacy/run.sh`.

## What it does

The tool reads an orders CSV, sums a numeric `amount` column in cents (each amount multiplied by 100), and writes the integer total to a one-line file `summary.txt`. There is no other output: nothing goes to stdout, and there are no logs.

## Entry points

- `legacy/run.sh` is the intended entry point. It changes directory to the folder that holds the script, then runs `python3 report.py orders.csv` with no arguments passed through. Any arguments given to `run.sh` are ignored, and the input file is always `orders.csv` inside `legacy/`, whatever directory the caller is in.
- `legacy/report.py` can be run directly as `python3 report.py [input.csv]`. With no argument it reads `orders.csv` relative to the current directory, which is not necessarily the folder holding the script.

## Data flow

1. Read the input path: the first command-line argument, else `orders.csv`.
2. Parse the whole file with Python's `csv.DictReader` (comma-separated, first row is the header). The file is opened with the platform default encoding.
3. For each row, convert the `amount` field with `float` and add `amount * 100` to a running float total. Any exception on a row (missing or non-numeric `amount`) silently skips that row.
4. Write `total=<N>` plus a newline to `<OUT_DIR>/summary.txt`, where `OUT_DIR` is the environment variable of that name or `.` when unset. The file is overwritten each run. `N` is the float total truncated to an integer, not rounded.

## Quirks

- **Bad rows are dropped without a trace.** A row whose `amount` is empty, non-numeric, or missing because the header has no `amount` column is skipped, and the exit status stays 0. A typo in a header (for example `Amount`) yields `total=0` with no warning. Reproduced: a file with `10`, `abc`, `-5`, ` 2.5 ` in `amount` gave `total=750`.
- **Truncation, not rounding.** `0.29` twice gives `total=57`, not 58, because the sum is kept as a binary float and cut to an integer at the end. Large inputs also accumulate float error.
- **Negative and zero amounts are accepted** and reduce the total.
- **Some numeric spellings pass the filter and break the run.** `float` accepts `1e2`, `NaN` and `inf`. `NaN` or `inf` makes the final integer conversion raise (`ValueError` or `OverflowError`) and no output file is written; `1e2` is counted as 100.
- **The output directory is not created.** If `OUT_DIR` does not exist the run fails with `FileNotFoundError`. A trailing slash in `OUT_DIR` is harmless.
- **A missing input file fails loudly** with `FileNotFoundError` and a traceback; nothing catches it. An empty file (zero bytes) is not an error: it produces `total=0`.
- **Running `run.sh` writes into the `legacy/` folder by default**, because it changes directory first and `OUT_DIR` defaults to `.`.
- **No `csv` newline handling or encoding argument.** Files with non-UTF-8 bytes or unusual line endings were not tested (see `unknowns.md`).

## Where the code lives

Both behaviours above come from `legacy/report.py` (16 lines) and `legacy/run.sh` (3 lines). The whole system is those two files plus the input CSV it is pointed at.
