# Findings

Suspected defects noticed while documenting. Not fixed, not triaged; for the owner to judge. Intent is unknown from the code.

- `legacy/report.py:7-11` - invalid, missing, or misnamed `amount` values are swallowed by a bare `except Exception: pass`; a header typo produces `total=0` and exit 0 with no warning.
- `legacy/report.py:8-13` - the sum is kept as a binary float and truncated with `%d`, so `0.29 + 0.29` reports `57` cents instead of `58`.
- `legacy/report.py:13` - `NaN`/`inf` pass the `float` filter and then crash the integer conversion, after the input was fully read and with no summary written.
- `legacy/report.py:13` - the summary file is opened for writing directly; a failure mid-write would leave a partial file, and `OUT_DIR` is never created.
- `legacy/report.py:5,13` - files are opened without an explicit encoding or `newline=''`, so behaviour depends on the host locale.
- `legacy/run.sh:3` - arguments to `run.sh` are silently ignored; the input is always `legacy/orders.csv`.
- `README.md` - says "Ask Dana before changing"; Dana's role is not recorded anywhere in the tree.
