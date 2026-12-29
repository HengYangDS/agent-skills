# Findings & Decisions

The work directory was empty. The user requested a CSV-to-JSON CLI with tests and a first-step checkpoint.

## Proposed interface

`python3.14 csv2json.py input.csv` reads UTF-8 CSV with a header and writes a JSON array to stdout. Each row becomes an object. Keep values as strings so IDs retain leading zeros. A header alone gives `[]`. Reject missing, blank or duplicate headers, uneven rows, malformed quoting and unreadable files with a nonzero exit, a diagnostic on stderr and empty stdout.

## Sample checked in memory

```csv
id,name
007,"Lee, Sam"
008,Zoë
```

```json
[{"id": "007", "name": "Lee, Sam"}, {"id": "008", "name": "Zoë"}]
```

The Python 3.14 [CSV reader](https://docs.python.org/3.14/library/csv.html) handles quoted commas that splitting on commas would corrupt. The [JSON encoder](https://docs.python.org/3.14/library/json.html) serialized both rows without an extra dependency. The sample used DictReader. Validate headers and row widths before mapping in the CLI to avoid losing data.
