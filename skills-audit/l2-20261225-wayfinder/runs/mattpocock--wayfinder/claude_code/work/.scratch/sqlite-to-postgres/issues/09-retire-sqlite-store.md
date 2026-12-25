Type: grilling
Status: open
Blocked by: 07, 08

# When and how the SQLite store and its code path are retired

## Question

Once PostgreSQL has served production traffic for a settled period, when and how are `var/billing.db` and the SQLite code path retired?

Decide: how long PostgreSQL must run before retirement (the observation period and what evidence ends it); whether dual-write to SQLite stops at once or after the period; the final export, backup and archive of the file, where it is kept and for how long, using the inventory and retention rules from the inventory task; and what is removed from the codebase and configuration (store selection flag, SQLite driver dependency, migration scripts, the file itself) and by whom.

## Answer

<!-- appended when resolved -->
