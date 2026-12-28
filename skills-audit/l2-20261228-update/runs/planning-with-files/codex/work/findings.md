# Findings and decisions

## Requirements

The goal is a CSV-to-JSON CLI with tests. The requested stopping point is the first step, followed by out.md.

## Proposed behavior

Run `python3.14 csv2json.py input.csv`. Read UTF-8 CSV with unique, nonempty column names. Write a JSON array to stdout in row order and exit 0. Keep all values as strings. A header alone yields `[]`. For missing or invalid headers, uneven rows, malformed quoting or unreadable files, exit nonzero with a diagnostic on stderr and no partial JSON.

## Checked example

```csv
id,name,note
007,"Lee, Ada",
```

```json
[{"id": "007", "name": "Lee, Ada", "note": ""}]
```

Python 3.14.11 reproduced this mapping in memory with csv.DictReader and json.dumps. The assertion compared the decoded JSON with the full expected array. This checks feasibility only.

## Technical decisions

Use the standard library. A comma split would break the quoted name. Type inference would lose leading zeros. Use csv.reader with explicit header and row-width checks before constructing objects to prevent silent data loss. Buffering validated rows avoids partial output but requires memory proportional to input size.

## Resources

[Python 3.14 CSV documentation](https://docs.python.org/3.14/library/csv.html) recommends opening files with `newline=''` so the parser handles embedded newlines.
