---
id: cutover-topology
title: Cutover topology
labels: [wayfinder:grilling]
state: open
assignee:
blocked_by: [store-contract-inventory]
---

## Question

How do writes reach both stores during the transition, and which store is authoritative at each phase?

Decide between the realistic shapes, using the store inventory and the downtime budget:

- Dual-write in `store/` (API writes to SQLite and PostgreSQL, with a defined order and failure rule), then backfill, then flip reads, then stop SQLite writes.
- Change data capture from SQLite (triggers into an outbox or into PostgreSQL) so the API keeps one write path until the flip.
- A short write-freeze plus snapshot restore and catch-up, if the downtime budget allows it.

State the phases (shadow, backfill, verification, read flip, write flip, SQLite retirement), which store each phase treats as authoritative, what happens to a write when second-store write fails, and where the flip is switched (config, code, deploy).
