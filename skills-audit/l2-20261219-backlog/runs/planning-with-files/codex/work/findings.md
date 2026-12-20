# Findings & Decisions

## Requirements

The user requested a tested CSV-to-JSON CLI, a plan in the working directory before implementation, and a status note after the first step.

## Research Findings

The workspace started empty. `tool-survey 'CSV JSON converter'` returned no matching local converter. The `csvkit` command `csvjson` covers conversion but is not on PATH. Python 3.15.3 is available; its standard library covers CSV quoting, JSON encoding and subprocess tests without an installation.

## Technical Decisions

Local defaults chosen for this task:

- `python3 csv2json.py input.csv` reads UTF-8 with an optional BOM. The first record supplies unique, nonblank keys. Ignore empty lines between records.
- Print one JSON array in row order. Keep all fields as strings so `007` and empty cells survive. A header alone yields `[]`.
- Validate before writing stdout. Missing or invalid headers, inconsistent row widths, CSV parsing errors and unreadable input should produce a nonzero exit and a diagnostic on stderr, with empty stdout. Buffering records limits this version to files that fit in memory.

## Issues Encountered

See `progress.md` for the local survey limitation.

## Resources

- Python library reference: `csv.reader`, `json.dump`, `unittest`.
- csvkit reference: `csvjson`.
