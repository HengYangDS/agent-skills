Type: grilling
Status: open
Blocked by: 01

# Where the persistence boundary sits behind the API and reconciliation

## Question

Where should the persistence boundary sit so the store can be swapped, dual-written and rolled back from one place instead of from every handler and job?

Today `api/` handlers and the nightly reconciliation job read and write SQLite directly. Decide: the seam between the API and reconciliation logic and persistence (a store module with a small surface, connection and transaction ownership, whether raw SQL stays or moves with it); how the active store is chosen at runtime (configuration, feature flag, or a separate deploy switched by traffic); and what stays explicitly engine-specific versus portable. Every later dual-write, verification and rollback decision changes this one seam, so the answer should say where an extension would join, not build it.

## Answer

<!-- appended when resolved -->
