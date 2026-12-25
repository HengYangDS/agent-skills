---
id: parity-target
title: Provision a measured PostgreSQL parity target
labels: [wayfinder:task]
state: open
assignee:
blocked_by: [target-environment]
---

## Question

Stand up a PostgreSQL database in the target environment with a production-like copy of `var/billing.db`, so later tickets can answer with measurements rather than estimates.

Done when:

- The instance exists and its connection details are recorded in the agreed secret store, with a non-secret pointer noted on this ticket.
- A production-like dataset (sanitised if real data is used) is loaded, and row counts for invoices and payments are recorded.
- A trial load time is measured, so backfill duration can be judged.

This is a task that unblocks decisions, not part of the migration itself. If credentials or production access are needed, hand the requester a precise checklist here.
