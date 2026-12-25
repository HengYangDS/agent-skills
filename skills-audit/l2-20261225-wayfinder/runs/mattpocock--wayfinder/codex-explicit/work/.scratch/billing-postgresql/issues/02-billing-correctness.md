# What must a payment retry preserve?

Type: grilling
Label: wayfinder:grilling
Status: open
Blocked by:
Parent: [Move billing from SQLite to PostgreSQL without downtime](../map.md)

## Question

A payment commits just before cutover, its response is lost and the client retries after cutover. What identifies the same payment, what may the next invoice read show, and which invoice totals and payment status transitions must remain consistent even if reconciliation overlaps?
