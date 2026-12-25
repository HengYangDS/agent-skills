Type: grilling
Status: open
Blocked by: 01

# PostgreSQL schema, types and constraints that preserve the meaning of the data

## Question

Which PostgreSQL schema, column types and constraints carry the existing billing data without changing its meaning?

Decide the mapping for every construct the current-store research found: identifiers and autoincrement versus identity or sequences; monetary amounts (integer minor units versus `numeric`, with precision and rounding); timestamps and time zones; booleans; text, JSON and NULL handling; collation and comparison; and whether constraints and indexes are translated one-for-one or expressed with native PostgreSQL features. Also decide how the schema is created and versioned (migration tool or plain SQL files) and whether the schema must stay portable or may use PostgreSQL-only types. The result must be a schema a build session can apply without re-deciding any of these.

## Answer

<!-- appended when resolved -->
