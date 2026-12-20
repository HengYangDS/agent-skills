# Report pipeline

This document describes the processing mechanism in `legacy/report.py` and its wrapper `legacy/run.sh`. Line references for the listed behaviors are in [findings.md](findings.md).

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

## Processing steps

The Python script performs four steps in order: choose the input path, read all rows, accumulate a total, and write one output line.

1. **Choose the input path.** The first command-line argument is the input path; when no argument is given, the script uses `orders.csv` relative to the current directory. Extra arguments are ignored, and no option parsing exists.
2. **Read the input.** The script parses the whole file as a CSV mapping before computing anything. The first line is always treated as the header and its values never count as data; a file whose first line is `amount` and whose second line is `5` yields `total=500`. A missing or unreadable input file stops the script with a Python traceback and exit code 1.
3. **Accumulate the total.** For each row, the script takes the `amount` value, converts it to a floating-point number, multiplies by 100, and adds it to the total. The guarded block covers only the conversion and addition. Any exception in that block, such as a non-numeric value, a missing `amount` column, or a short row with no value for the column, is caught and ignored, so the row contributes nothing. When the header repeats `amount`, the last matching column wins.
4. **Write the output.** The script opens the output file for writing, which creates or truncates it, then formats the accumulated number with integer formatting and writes `total=<integer>` followed by a newline. The output path is `summary.txt` in `OUT_DIR`, whose default is the current directory. Fractional values are truncated toward zero, not rounded. The parent directory is not created, and the write is not atomic.

## Accumulation quirks

The script scales by 100 to express the total in cents, but it holds the running total as a floating-point number, so the scale factor does not remove binary rounding error.

- Integer formatting truncates. One row with `amount` 0.29 produces `total=28`, because 0.29 times 100 is 28.999999999999996 in floating point.
- Truncation applies to the summed total, not to each row before summing. One row of 10.999 produces `total=1099`; one row of -10.999 produces `total=-1099`.
- Two rows of 0.29 produce `total=57`, since their sum is 57.99999999999999.
- Large values lose precision before formatting: one row of `12345678901234567.89` produces `total=1234567890123456768`.
- The conversion accepts `nan`, `inf`, `-inf`, and `infinity`. These reach the final integer formatting, which raises `ValueError` for NaN or `OverflowError` for infinity after all rows are processed. The output file was already opened and truncated at that point, so a previous `summary.txt` is replaced by an empty file and the process exits 1.
- Numbers in scientific notation such as `1e2` are accepted and convert to 100. Leading and trailing whitespace around a number is accepted.

## Input quirks

The `amount` column is located by exact header text, case-sensitive and without byte-order-mark handling.

- A UTF-8 byte-order mark at the start of the file makes the first header name differ from `amount` when `amount` is the first column. Every row then fails the column lookup, is caught, and the script reports `total=0` with exit code 0.
- A file with a header and no data rows produces `total=0`.
- A file with no header at all is consumed as one header line with no data rows and produces `total=0`.
- A short row with no value for the `amount` column is skipped silently.
- Encoding is the platform default; the script declares no encoding. On this host the default is UTF-8.
- The CSV file is opened in text mode without disabling newline translation, against the Python CSV module's recommendation to open with an empty newline argument. On this host Unix line endings and quoted multiline fields parse normally; a platform that translates newlines could alter field contents.

## Wrapper behavior

The shell wrapper changes to its own directory before running the Python script with `orders.csv` as the explicit argument. It therefore always reads the file beside it and resolves a relative `OUT_DIR` against its own directory, regardless of the caller's working directory. It passes no caller arguments through and does not clear the environment. The wrapper has no executable permission bit in this tree, so `./run.sh` fails with permission denied and the script must be invoked through `sh`.

## Error behavior

| Condition | Result |
| --- | --- |
| Input file missing | Python traceback, exit 1, output file untouched |
| First argument is an option such as `--help` | Treated as a filename; traceback because no such file exists |
| `OUT_DIR` names a missing directory | Traceback when opening the output file, exit 1 |
| `OUT_DIR` is set but empty | Output path becomes `/summary.txt`; on this host it fails with a read-only filesystem error |
| CSV lacks the `amount` column | Exit 0, `total=0` written |
| A row has a non-numeric amount | Row skipped, exit 0 |
| A row has `nan` or an infinite value | Traceback at formatting, exit 1, output file truncated to zero bytes |
| Output file already exists | Truncated and replaced |
