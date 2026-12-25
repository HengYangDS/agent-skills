---
id: schema-mapping
title: Schema and value mapping
labels: [wayfinder:grilling]
state: open
assignee:
blocked_by: [store-contract-inventory]
---

## Question

What is the PostgreSQL schema that mirrors the SQLite store, and how is each SQLite value translated without loss?

Decide, from the inventory:

- Column types for ids, money amounts, statuses and timestamps — in particular how money is stored today and the exact numeric type on the PostgreSQL side, and how text timestamps become `timestamptz`.
- Identifier strategy: keep existing invoice and payment ids, and whether new rows get ids from a sequence, UUIDs, or the same allocation code as today.
- Defaults and constraints: `NOT NULL`, checks, foreign keys, and whether any are added now or left to a later effort.
- SQLite-specific constructs (boolean integers, `INSERT OR REPLACE`, case-insensitive `LIKE`, dynamic typing) and their PostgreSQL equivalent.
- Whether the schema is created by a migration tool or plain SQL, since that tool then becomes the schema owner.

Keep this to parity: schema redesign is out of scope.
