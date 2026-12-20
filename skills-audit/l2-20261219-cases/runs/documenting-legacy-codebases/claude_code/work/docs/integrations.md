# Integrations

The tool in `legacy/report.py` and `legacy/run.sh` touches no external system.

Status: drafted. Claims are Measured against the code in this working tree on 2026-12-19; second-reader review is pending.

- Network calls: none. The Python script imports only the standard-library CSV, process-argument, and environment modules.
- Remote stores, queues, and APIs: none.
- Local interfaces: one input file read (order CSV), one output file write (`summary.txt`), the process environment read for `OUT_DIR`, and the interpreter and shell resolved from `PATH`.
- Failure behavior toward external systems: not applicable; no call leaves the host.
