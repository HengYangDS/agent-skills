# CSV to JSON status

**Step 1 of 3 is complete.** The command reads a UTF-8 CSV file with a header and prints a JSON array. It preserves each field as text, including leading zeros.

Run `python3 csv_to_json.py input.csv` with your CSV file. To save the result, redirect standard output to a separate file.

## Verified example

```csv
id,name
007,"Doe, Jane"
```

<!-- prettier-ignore -->
```json
[{"id": "007", "name": "Doe, Jane"}]
```

Both command-line tests passed with `python3 -B -m unittest -v test_csv_to_json`. They check row order, Unicode, leading zeros, quoted commas and empty fields. See [progress.md](progress.md) for results and [findings.md](findings.md) for design choices.

## Remaining work

The converter holds all rows in memory. Header-only files, multiline fields, malformed input and missing files still need tests. The [plan](task_plan.md) leaves those checks and final verification for steps 2 and 3.
