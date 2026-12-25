# Which production facts constrain the migration?

Type: task
Label: wayfinder:task
Status: open
Blocked by:
Parent: [Move billing from SQLite to PostgreSQL without downtime](../map.md)

## Question

Which revision and deployment describe the actual billing service? Obtain references to the matching schema, transaction and retry paths, all writers including the scheduler, and deployment controls. Record sanitized measurements of data size, peak write rate, request timeouts and reconciliation lock duration so the team can assess a live transfer. Keep credentials and customer rows out of the ticket.
