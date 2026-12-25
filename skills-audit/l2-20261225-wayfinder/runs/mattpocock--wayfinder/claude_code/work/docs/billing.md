# Billing architecture notes

All invoice and payment rows live in one SQLite file (`var/billing.db`). The API reads and writes it directly. The nightly reconciliation job scans the whole invoices table and updates payment status.

Known pains: the file lock blocks writes during reconciliation, and there is no read replica for reporting.
