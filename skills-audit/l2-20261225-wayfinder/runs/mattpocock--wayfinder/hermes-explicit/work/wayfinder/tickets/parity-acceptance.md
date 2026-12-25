---
id: parity-acceptance
title: Parity verification and acceptance
labels: [wayfinder:grilling]
state: open
assignee:
blocked_by: [cutover-topology, schema-mapping]
---

## Question

What evidence proves the PostgreSQL copy is good enough to flip to, and that the migration succeeded after the flip?

Decide:

- What is compared during the shadow period (row counts, per-row hashes over defined columns, invoice totals, payment status counts), and at what cadence.
- What divergence is tolerated (exact equality or a stated bound), and where the comparison runs from.
- What the pass condition for the read flip and the write flip is, and how long the shadow window must last before a flip is allowed.
- What post-flip checks confirm the API and reconciliation work, and what gets rolled back if they fail.

Acceptance checks should name their inputs and the exact expected values.
