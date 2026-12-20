# Docs index

Documentation for the legacy reporting tool in `legacy/` (`report.py`, `run.sh`). It was rebuilt from the code as it stands; there is no version-control history in this directory, so nothing here rests on commit history.

How to read this: every statement was read from the code or reproduced by running a copy of it on 2026-12-19 (Measured). Nothing in this tree is Estimated.

| Document | What it covers |
| --- | --- |
| [overview.md](overview.md) | What the tool does, its entry points, the data flow end to end, and the quirks to know before relying on its output |
| [config-reference.md](config-reference.md) | Every input the code reads: the argument, `OUT_DIR`, the input CSV and its columns, and the output file |
| [findings.md](findings.md) | Suspected defects, one line each with location, left for the owner to judge |
| [coverage.md](coverage.md) | Inventory counts, the commands behind them, and per-document status |
| [unknowns.md](unknowns.md) | What was not determined and what was checked before stopping |
