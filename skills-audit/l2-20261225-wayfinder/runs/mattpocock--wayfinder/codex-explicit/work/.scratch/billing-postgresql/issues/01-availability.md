# What counts as uninterrupted billing service?

Type: grilling
Label: wayfinder:grilling
Status: open
Blocked by:
Parent: [Move billing from SQLite to PostgreSQL without downtime](../map.md)

## Question

During copying, cutover and recovery, which invoice and payment reads and writes must succeed within what latency and error limits? If a payment waits behind the existing reconciliation lock until the client times out, how should that count against the baseline and the migration?
