# Status: CSV to JSON CLI

Phase 1 (Requirements & Discovery) is complete.

Planning files created in this directory:
- task_plan.md
- findings.md
- progress.md

What was decided:
- Python 3 stdlib only (csv, json, sys, unittest).
- CLI: `python3 csv2json.py INPUT.csv [OUTPUT.json]` — stdout when OUTPUT is omitted.
- Output: JSON array of objects keyed by the CSV header row, values as strings.

Next step:
- Phase 2: write csv2json.py and test_csv2json.py, then run the tests.

Tests: not yet written or run.
