---
id: store-contract-inventory
title: Store contract inventory
labels: [wayfinder:research]
state: open
assignee:
blocked_by: []
---

## Question

What does the SQLite store actually expose, so later tickets decide on facts rather than guesses?

Inventory, from `api/`, `store/` and `jobs/reconcile.py` (named in `README.md`; not present in this checkout — start from `docs/billing.md` and record what is missing):

- Tables and columns, with the SQLite types actually stored per column.
- Every read and write path, including how the API opens the file, transaction scope, and `busy_timeout` or retry handling.
- What `jobs/reconcile.py` reads and updates, and its locking footprint.
- How invoices and payments identify rows (rowid, assigned keys, any external ids) and whether anything relies on SQLite-specific behaviour (dynamic typing, `INSERT OR REPLACE`, upsert syntax, `datetime('now')` defaults).
- Data volume: row counts and database file size, if recorded anywhere.
- Client assumptions: is there one API instance or several, and where does it run?

Record findings as a linked note or on this ticket. Mark every item you could not read as unknown rather than inferring it.
