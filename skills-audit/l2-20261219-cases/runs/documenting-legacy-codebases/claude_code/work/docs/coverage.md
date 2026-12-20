# Coverage ledger

Inventory, denominators, survey commands, measured probes, and per-document status for the documentation of the legacy reporting tool. Surveyed on 2026-12-19 against the working tree (no version-control commit exists; the working tree is the only state).

Status: drafted. Per-document review is pending; no entry is marked reviewed.

## Inventory and denominators

| Surface | Count | Command and result |
| --- | --- | --- |
| Source files under `legacy/` | 2 | `find legacy -type f \| wc -l` -> 2 (`report.py`, `run.sh`) |
| Python source lines | 16 | `grep -c "" legacy/report.py` -> 16 |
| Wrapper lines | 3 | `grep -c "" legacy/run.sh` -> 3 |
| Entry points | 2 | Both files above are directly invocable scripts (`sh run.sh`, `python3 report.py`) |
| Positional arguments read by the Python script | 1 | `grep -n 'argv' legacy/report.py` -> one match, the first argument |
| Environment variables read | 1 | `grep -n 'environ' legacy/report.py` -> one match, `OUT_DIR` |
| Standard-library modules imported | 3 | `grep -n '^import' legacy/report.py` -> `csv`, `sys`, `os` |
| Third-party dependencies | 0 | Same import check; no other import form exists |
| External integrations | 0 | Same import check; no network, socket, or client module is imported |
| Configuration files | 0 | `find . -maxdepth 3 -name '*.ini' -o -name '*.toml' -o -name '*.yaml' -o -name '*.yml' -o -name '*.json'` -> 0 |
| Input files expected | 1 | Default `orders.csv` at `legacy/report.py:4` and fixed `orders.csv` at `legacy/run.sh:3`; `find . -name 'orders.csv'` -> 0 present |
| Output files produced | 1 | `summary.txt` at `legacy/report.py:12-13` |
| Tests | 0 | `find . -iname '*test*'` -> 0 |
| Version-control metadata | 0 | `git rev-parse --show-toplevel` -> fatal: not a git repository |
| Pre-existing documents | 1 | Root `README.md`, 66 bytes, kept unchanged |

Documented counts: source files 2 of 2, entry points 2 of 2, arguments 1 of 1, environment variables 1 of 1, input formats 1 of 1, output formats 1 of 1, integrations 0 of 0, findings entries 10.

## Measured probes

All probes ran the Python script from a scratch copy or a scratch directory; the legacy files were not modified. Environment: Python 3.14.11, macOS.

- `order_id,amount` with `10.50` and `0.29` -> `total=1079`.
- `amount` with `0.29` -> `total=28`; `10.999` -> `total=1099`; `-10.999` -> `total=-1099`; `12345678901234567.89` -> `total=1234567890123456768`.
- `nan`, `inf`, `-inf` -> traceback, exit 1, output file truncated to 0 bytes.
- Missing `amount` column -> exit 0, `total=0`.
- Non-numeric row mixed with a valid row (`abc`, `5`) -> exit 0, `total=500`.
- Empty file, header-only file -> exit 0, `total=0`; a file whose first line is `amount` and second line is `5` (no separate header row) -> `total=500`, because the first line is always the header.
- UTF-8 BOM before a first-column `amount` header -> `total=0`; BOM before a non-amount first column -> normal total.
- Duplicate `amount` header (`1,7`) -> `total=700`.
- Short row with missing amount -> skipped.
- Scientific notation `1e2` -> `total=10000`; whitespace-padded ` 10 ` -> `total=1000`.
- Missing input file and `--help` as first argument -> traceback, exit 1.
- Empty `OUT_DIR` -> attempt to write `/summary.txt`, read-only filesystem error; missing `OUT_DIR` directory -> traceback; trailing slash -> normal output.
- Extra arguments ignored.
- Copy of `legacy/` with `orders.csv` beside the script: `sh run.sh` from another working directory wrote `summary.txt` beside the script (exit 0); `OUT_DIR=out sh run.sh` wrote under the wrapper's directory; `./run.sh` failed with permission denied (exit 126).
- Default input with no argument read `orders.csv` from the current directory.

## Per-document status

| Document | Status | Notes |
| --- | --- | --- |
| [README.md](README.md) | drafted | Index |
| [overview.md](overview.md) | drafted | Needs second-reader review |
| [report-pipeline.md](report-pipeline.md) | drafted | Needs second-reader review |
| [api-reference.md](api-reference.md) | drafted | Needs second-reader review |
| [config-reference.md](config-reference.md) | drafted | Needs second-reader review |
| [data-model.md](data-model.md) | drafted | Needs second-reader review |
| [processes.md](processes.md) | drafted | Needs second-reader review |
| [diagrams/README.md](diagrams/README.md) and `report-run.mmd` | drafted | Diagram source not rendered |
| [integrations.md](integrations.md) | drafted | Needs second-reader review |
| [history.md](history.md) | drafted | Needs second-reader review |
| [findings.md](findings.md) | drafted | Owner to classify each entry |
| [unknowns.md](unknowns.md) | drafted | Needs second-reader review |

## Interruption state

All planned documents are drafted and no work is in flight. Outstanding: second-reader review of every document and owner classification of the findings. No document is marked reviewed.
