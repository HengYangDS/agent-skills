---
id: reconciliation-on-postgres
title: Reconciliation on PostgreSQL
labels: [wayfinder:grilling]
state: open
assignee:
blocked_by: [store-contract-inventory]
---

## Question

How does the nightly reconciliation job run against PostgreSQL without the whole-table lock that blocks API writes today, and what happens to it during the transition?

Decide:

- Whether reconciliation becomes set-based batches with a keyset cursor and short transactions, or stays a single transaction, weighed against the downtime and parity goals.
- How it avoids double-applying or missing a payment status when the API writes concurrently, and whether it runs against one store or both during the transition.
- What changes, if any, to scheduling and job ownership when the job points at PostgreSQL.
- Whether reconciliation has to be paused during backfill and verification.

Business rules stay as they are.
