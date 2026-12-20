# Findings

Suspected defects and undecidable design questions found while documenting `legacy/report.py` and `legacy/run.sh`. Each entry gives the source location for the owner to classify; none was fixed, and no severity is assigned.

Status: drafted. All behaviors below were Measured on 2026-12-19; second-reader review is pending.

## Defects and suspicions

- `legacy/report.py:8-11` - The catch-all around conversion and lookup swallows missing-column, non-numeric, and short-row errors. A CSV with the wrong header exits 0 and writes `total=0`, which is indistinguishable from a real zero. Intent unknown.
- `legacy/report.py:9,13` - The total is held as a floating-point number scaled by 100 and formatted with integer truncation. One row of 0.29 yields 28; 10.999 yields 1099; -10.999 yields -1099; `12345678901234567.89` yields 1234567890123456768. Whether truncation is intended is unknown.
- `legacy/report.py:9,13` - `float()` accepts `nan`, `inf`, and `-inf`; integer formatting later raises `ValueError` or `OverflowError` and the run exits 1. The output file is opened before the format expression is evaluated, so the crash truncates an existing `summary.txt` to zero bytes.
- `legacy/report.py:5` - The input file is opened without an explicit newline argument and without a context manager, against the Python CSV module's recommendation; portability with embedded newlines on non-Unix platforms is unproven, and the handle is not closed explicitly.
- `legacy/report.py:5,9` - A UTF-8 byte-order mark before a first-column `amount` header makes the column lookup fail; the swallowed error then reports `total=0` with exit 0.
- `legacy/report.py:12` - An empty `OUT_DIR` produces the absolute path `/summary.txt`; a relative `OUT_DIR` resolves against the process working directory, and a missing directory is not created.
- `legacy/report.py:13` - The output is opened for writing before formatting and without an atomic replacement, so any crash or concurrent writer can leave an empty or mixed output file.
- `legacy/report.py:4` - No argument validation: `--help` is treated as a filename and fails with a traceback; extra arguments are ignored silently.
- `legacy/run.sh:1` - The file has a shebang but mode 0644 in this tree, so `./run.sh` fails with permission denied (exit 126) and the wrapper runs only through `sh legacy/run.sh`.
- `legacy/run.sh:3` - The wrapper relies on `python3` from `PATH` and hard-codes `orders.csv`; the repository contains no `orders.csv`, so the wrapper fails until a file is placed beside it.
