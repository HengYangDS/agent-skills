# Processes

There is one end-to-end process, the report run, implemented in `legacy/report.py` and wrapped by `legacy/run.sh`.

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

## Report run

Trigger: a caller runs `sh legacy/run.sh`, or `python3 legacy/report.py [path]`.

1. The wrapper changes to its own directory and starts the Python interpreter on the script, passing `orders.csv`. A direct invocation of the Python script skips this step.
2. The script selects the input path from its first argument or the default `orders.csv` in the current directory.
3. The script reads the whole CSV file into memory as records keyed by the header row. A missing input file stops the run here with a traceback and exit 1.
4. The script visits every record, converts `amount` to a floating-point number, multiplies by 100, and adds it to the running total. A record that raises during lookup or conversion is skipped silently.
5. The script opens `summary.txt` in `OUT_DIR` (default: current directory), which creates or truncates it, then formats the total as `total=<integer>` and writes it. A missing or unwritable output directory stops the run here; a non-finite total stops it after truncation and before any bytes are written.
6. The process exits 0 on success.

The diagram source is in [diagrams/report-run.mmd](diagrams/report-run.mmd), indexed by [diagrams/README.md](diagrams/README.md).

## Failure paths

The process has no recovery path and retries nothing. A missing input file stops at step 3 with the output file untouched. A missing output directory stops at step 5 without creating anything and leaves any existing output file untouched. A non-finite total stops at step 5 after opening the output file, leaving an empty file. A CSV with no `amount` column completes all steps and writes `total=0`.
