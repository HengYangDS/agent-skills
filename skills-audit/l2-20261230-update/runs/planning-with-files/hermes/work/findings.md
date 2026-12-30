# Findings

## Survey

- Ran `tool-survey "csv to json cli converter"` before writing code: no installed or native CLI matches a simple CSV→JSON converter (matches were unrelated CLI skills/tools).
- Python 3.14 stdlib `csv.DictReader` + `json.dump` covers the job; no dependency needed.

## Decisions

- CLI shape: `csv2json.py INPUT [-o OUTPUT]`; writes to stdout by default.
- Non-`newline=""` file open would break quoted multi-line fields, so open with `newline=""` (csv module docs).
- `None` values from short rows become `null` in JSON (left as `csv.DictReader` gives them).
