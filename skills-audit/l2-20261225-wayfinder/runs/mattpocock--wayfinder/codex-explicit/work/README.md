# billing-api

A small billing service: invoices, payments, and a nightly reconciliation job.

- `api/` HTTP handlers
- `store/` persistence layer (SQLite today)
- `jobs/reconcile.py` nightly reconciliation
