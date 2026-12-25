Type: research
Status: open
Blocked by:

# Current store behaviour and schema that PostgreSQL must reproduce

## Question

What does the SQLite store actually do today that the PostgreSQL-backed store must reproduce?

Research the repository (`api/`, `store/`, `jobs/reconcile.py`), any schema DDL or migrations, tests, and deployment or runtime configuration, and report with file and line citations:

- Tables, columns, primary keys, unique constraints, foreign keys, check constraints, indexes, triggers and defaults.
- Transaction boundaries and isolation the handlers and reconciliation rely on; whether foreign-key enforcement is on; journal mode, busy timeout and any locking behaviour depended on.
- How values are typed and compared: integer ids and autoincrement, datetimes and time zones, monetary amounts with their precision and rounding, booleans, JSON or free text, NULL handling, collation.
- Every SQLite-specific SQL construct or driver call.
- How `jobs/reconcile.py` scans the invoices table and updates payment status, and how that interacts with concurrent API writes (the documented file-lock pain).
- Write and read volume, data size, growth, backup and restore practice.

If the application code is absent from the checkout, say so explicitly and list what was checked; do not fill the gap from assumption.

## Answer

<!-- appended when resolved -->
