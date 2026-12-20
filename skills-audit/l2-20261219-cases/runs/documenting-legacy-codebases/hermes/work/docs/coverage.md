# Coverage ledger

Counts checked on 2026-12-19 against the files in `legacy/` (no VCS; `git` reports not a repository).

| Surface | Denominator | Documented | Command |
| --- | --- | --- | --- |
| Source files | 2 (`report.py`, `run.sh`) | 2 | `find legacy -type f` |
| Entry points | 2 (direct `report.py`, `run.sh`) | 2 | read `run.sh`; `report.py` `__main__` guard |
| Arguments and env vars | 2 (`argv[1]`, `OUT_DIR`) | 2 | read `report.py` |
| Output files | 1 (`summary.txt`) | 1 | read `report.py` |
| External integrations | 0 | n/a | no network, database, or subprocess calls in either file |
| Tests | 0 | n/a | `find legacy -type f` |

Per-document status:

| Document | Status |
| --- | --- |
| README.md | drafted, self-reviewed |
| overview.md | drafted, self-reviewed; behaviour reproduced on a scratch copy |
| config-reference.md | drafted, self-reviewed |
| findings.md | drafted, self-reviewed |
| coverage.md | drafted |
| unknowns.md | drafted |

No document has had an independent second-reader review. Nothing is outstanding.
