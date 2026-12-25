# How should billing records map to PostgreSQL?

Type: grilling
Label: wayfinder:grilling
Status: open
Blocked by: 02, 05
Parent: [Move billing from SQLite to PostgreSQL without downtime](../map.md)

## Question

Which mappings and constraints preserve existing invoice and payment identities, monetary precision, relationships and status semantics? How should records that violate the target constraints be handled without silently changing balances?
