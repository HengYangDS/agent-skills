# Data model

The tool owns two data shapes, both local files, as implemented in `legacy/report.py`. It keeps no database, no state between runs, and no index.

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

## Input record

Each data row of the input CSV becomes one order record: a mapping from header name to string value. The only field the tool reads is `amount`; every other column is parsed and then discarded. A short row has no value for columns beyond its last supplied field, and the row is skipped when `amount` is the missing one. When the header repeats `amount`, the later column supplies the value.

## Output value

The output is one derived value: the sum of accepted `amount` values multiplied by 100, stored as one line in `summary.txt`. The tool derives it on every run from the input file and never reads a previous output.

## Lifecycle and ownership

- The tool reads the input file once per run and never modifies it.
- Each run opens `summary.txt` for writing, which truncates any earlier output before the new line is written. There is no backup, versioning, lock, or temporary file.
- The tool does not create the output directory; it must exist and be writable before the run.
- No other file is created, read, or modified.
