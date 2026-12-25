# How will recovery preserve accepted payments?

Type: grilling
Label: wayfinder:grilling
Status: open
Blocked by: 07
Parent: [Move billing from SQLite to PostgreSQL without downtime](../map.md)

## Question

If verification fails immediately before or after the first PostgreSQL commit, which store is authoritative, how are in-flight requests and any newer writes accounted for, and what makes it safe to resume normal routing?
