---
id: map
title: Replace the billing SQLite store with PostgreSQL without downtime
labels: [wayfinder:map]
state: open
---

## Destination

Decisions locked for replacing `var/billing.db` (SQLite) behind the billing API with PostgreSQL with no downtime: cutover topology, schema and value mapping, reconciliation behaviour, rollback boundary and acceptance. Reaching the end means the route is clear enough to write an implementation plan; the migration itself is executed after this map closes.

## Notes

- Domain: billing service — invoices, payments, nightly reconciliation job (`docs/billing.md`).
- Facts on the current system are thin: this checkout holds only `README.md` and `docs/billing.md`, not the `api/`, `store/` or `jobs/` code the README names. Every ticket that depends on the code starts from the inventory ticket.
- Planning only: tickets decide, they do not implement. No ticket here changes production.
- Every session consults `grilling` and `domain-modeling` as the skill directs, and refers to tickets by name.
- Standing preference: zero downtime is a constraint on the route, not a goal to trade against; any option that needs a write outage must say so explicitly.

## Decisions so far

_None yet._

## Not yet specified

- Backfill strategy: how historical rows move to PostgreSQL, batch size, throttling, and how long it takes on real volume (waits on store inventory and a measured load).
- Handling of in-flight requests and open connections at the flip moment (waits on cutover topology).
- Connection pooling, transaction settings and rollout across API instances (waits on target environment and cutover topology).
- Dual-write or replication failure handling, divergence alerts, and who is paged (waits on cutover topology).
- Decommissioning `var/billing.db`: final snapshot, backups, retention, and how long it is kept as recovery material (waits on rollback boundary).
- End-to-end rehearsal environment and test data for the migration (waits on target environment and parity target).

## Out of scope

- Reporting read replica and migrating report queries. `docs/billing.md` names the missing replica as a pain, but a replica is a separate outcome from replacing the store; it returns as its own effort once PostgreSQL is live.
- Schema redesign beyond parity with SQLite (new columns, normalisation, new features).
- Changing reconciliation business rules; only how the job runs against PostgreSQL is in scope.
