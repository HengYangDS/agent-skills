Type: grilling
Status: open
Blocked by: 02, 03, 04, 05, 06

# Cutover procedure, observability and rollback triggers

## Question

Who flips the switch, how, what is watched while it is flipped, and at what point is the cutover rolled back?

Decide: the ordered cutover steps and the owner of each (pause dual-writes, final catch-up, switch reads, stop writes to SQLite, re-point the reconciliation job); the preconditions that must be green before starting; the signals observed during and after the switch (error rate, latency, replication or catch-up lag, reconciliation divergence) and their thresholds; the exact rollback trigger, who may declare it, and the rollback path back to SQLite including reconciling writes made to PostgreSQL in between. This ticket fixes the decisions; the step-by-step runbook is written downstream from them.

## Answer

<!-- appended when resolved -->
