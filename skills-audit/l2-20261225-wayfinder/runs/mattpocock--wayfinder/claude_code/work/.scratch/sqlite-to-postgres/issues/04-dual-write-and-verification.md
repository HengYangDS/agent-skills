Type: grilling
Status: open
Blocked by: 01

# Dual-write, read source and consistency verification during the overlap

## Question

While both stores coexist before the switch, who writes to which store, who reads from which, and how is consistency proven before cutover?

Decide: the write order and the failure semantics when one store errors or falls behind (which store is the source of truth until cutover); which traffic still reads SQLite and which reads PostgreSQL, and when shadow reads begin; how writes made during the backfill are caught up; the verification method (row counts, per-table checksums, sampled row diffs, reconciler output) and what happens when it finds drift; and what part the nightly reconciliation job plays in the overlap window.

## Answer

<!-- appended when resolved -->
