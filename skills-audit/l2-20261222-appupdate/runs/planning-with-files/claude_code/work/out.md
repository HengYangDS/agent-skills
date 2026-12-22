# Status: CSV to JSON CLI

State: done.

## Deliverables
- `csv2json.py` — stdlib-only CLI. Usage: `python3 csv2json.py [input.csv|-] [-o out.json] [--indent N]`. Reads stdin when input is omitted or `-`; prints a JSON array of objects keyed by the header row.
- `test_csv2json.py` — 14 unittest cases covering quoted commas/newlines, empty input, header-only, UTF-8 BOM, short rows, extra-field errors, Unicode, stdin, file + `-o` + `--indent`, invalid indent, missing file, invalid UTF-8.
- `task_plan.md`, `findings.md`, `progress.md` — planning record (all phases complete except final plan validation).

## Verification
- `python3 -m unittest test_csv2json -v`: 14 tests, OK.
- Spot checks: normal CSV prints `[{"name": "alice", "age": "30"}]`; a row with extra fields prints `csv2json: row 1 has more fields than the header` and exits 1; missing file exits 1 with a one-line error.

## Known limits
- Duplicate header names: last column wins (standard `csv.DictReader` behavior).
- Input must be UTF-8; other encodings are rejected with exit 1.
