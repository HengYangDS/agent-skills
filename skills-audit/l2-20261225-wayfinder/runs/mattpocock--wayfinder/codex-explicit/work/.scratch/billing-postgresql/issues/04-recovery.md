# How far must rollback remain possible?

Type: grilling
Label: wayfinder:grilling
Status: open
Blocked by:
Parent: [Move billing from SQLite to PostgreSQL without downtime](../map.md)

## Question

After PostgreSQL acknowledges its first payment, for how long must operators be able to return to SQLite versus recover on PostgreSQL? What recovery time and data loss limits apply to acknowledged writes?
