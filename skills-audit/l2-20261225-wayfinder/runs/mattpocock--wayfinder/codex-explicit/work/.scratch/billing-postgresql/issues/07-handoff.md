# How will write authority move to PostgreSQL?

Type: grilling
Label: wayfinder:grilling
Status: open
Blocked by: 01, 02, 03, 04, 05, 06
Parent: [Move billing from SQLite to PostgreSQL without downtime](../map.md)

## Question

How will a consistent initial copy and concurrent changes meet at a verifiable boundary while the API stays available? Which store serves reads and accepts each writer at each stage, and what prevents a late SQLite commit or a stale reconciliation update from escaping the handoff?
