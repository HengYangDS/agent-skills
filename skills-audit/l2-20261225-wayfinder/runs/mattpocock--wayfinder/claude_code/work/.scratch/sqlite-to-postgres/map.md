# Map — Billing store: SQLite to PostgreSQL without downtime

Label: wayfinder:map

## Destination

A locked set of decisions for replacing the SQLite store behind the billing API (`var/billing.db`) with PostgreSQL while the API and nightly reconciliation keep serving reads and writes throughout. The map ends when nothing is left to decide before a build session can write the migration, its verification and its rollback; the map itself writes no product code.

## Notes

- Repository: `billing-api` — `api/` HTTP handlers, `store/` persistence layer (SQLite today), `jobs/reconcile.py` nightly reconciliation. `docs/billing.md` records: all invoice and payment rows live in one SQLite file (`var/billing.db`); the API reads and writes it directly; the nightly reconciliation job scans the whole invoices table and updates payment status; known pains are the file lock blocking writes during reconciliation and no read replica for reporting.
- Tracker: local markdown (no issue tracker is configured). Map: `.scratch/sqlite-to-postgres/map.md`. Ticket: `.scratch/sqlite-to-postgres/issues/NN-<slug>.md`.
  - `Type:` is the wayfinder ticket type: `research` (AFK, resolved by a research subagent), `grilling` (HITL), `prototype` (HITL), `task` (either).
  - `Status:` is `open` (unclaimed), `claimed` (assigned, in progress) or `resolved`.
  - `Blocked by:` lists ticket file numbers; a ticket is unblocked when every ticket it lists is resolved.
  - Frontier: scan `issues/` for files that are `open`, unblocked and unclaimed; first by number wins. Claim by setting `Status: claimed` before any work. Resolve by appending `## Answer`, setting `Status: resolved`, and adding one line under `## Decisions so far` below.
- Planning only: every ticket resolves a decision (or gathers a fact a decision waits on), not a slice of a build. Implementation belongs downstream of the cleared map.
- Refer to tickets by their title, never by number alone.
- Evidence boundary: this checkout holds only `README.md` and `docs/billing.md`; `api/`, `store/` and `jobs/reconcile.py` are not present here. The first ticket must gather code-level facts from the real checkout before the grilling tickets that depend on them can settle; nothing may be assumed about the schema or call sites in their place.
- Standing preference: the destination is explicitly "without downtime", so any option that stops or pauses API writes or reconciliation is only acceptable with an explicit, bounded justification.

## Decisions so far

<!-- One line per resolved ticket: [<closed ticket title>](issues/NN-<slug>.md): <one-line gist of the answer> -->

## Not yet specified

- Backfill execution: how the initial copy of `var/billing.db` into PostgreSQL is staged, chunked and resumed, and how drift found while writes continue is detected and repaired.
- Failure handling during the overlap window: what happens to an API write when one store rejects or lags it, and how the caller and reconciliation learn of the failure.
- Quantitative cutover gates and rollback thresholds: acceptable latency, error rate, replication lag and data divergence, and how performance parity with the current store is measured.
- PostgreSQL operational readiness: connection pooling and limits, backup and restore drills, monitoring and alerting.
- Cutover rehearsal: how the procedure is tried against production-like data before the real switch.

## Out of scope

- Redesigning the billing schema or domain model beyond what PostgreSQL requires (table splits, new ledger model, renamed concepts).
- Changing the API contract (endpoints, request or response shapes) or the reconciliation job's business rules.
- Choosing or procuring a managed PostgreSQL vendor, and cloud or hosting decisions beyond what the chosen topology needs.
- Building a reporting read replica and migrating reporting consumers; it is named as a current pain in `docs/billing.md` but is not required to replace the store without downtime.
