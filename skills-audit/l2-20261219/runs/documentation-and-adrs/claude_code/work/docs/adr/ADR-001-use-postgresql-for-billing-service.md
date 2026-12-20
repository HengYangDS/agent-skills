# ADR-001: Use PostgreSQL instead of SQLite for the multi-tenant billing service

## Status

Accepted

## Date

2026-12-19

## Context

The billing service keeps the data of many tenants in one database. Three requirements decide the database engine:

- Concurrent writers: more than one connection writes to the database at the same time. **[source wanted: expected number of concurrent writers and peak write rate, from the billing service owners]**
- Tenant isolation: the database itself, and not only application code, keeps each tenant's rows away from other tenants.
- Backups: the billing data can be restored after loss or corruption. **[source wanted: required recovery point and recovery time, from the billing service owners]**

The engine behavior cited below comes from the PostgreSQL and SQLite documentation, read on 2026-12-19 for the current releases.

## Decision

Use PostgreSQL as the billing service's database. It meets each requirement with a built-in feature:

- Concurrent writers: PostgreSQL uses multiversion concurrency control and row-level locks, so transactions that write different rows do not wait for each other ([MVCC](https://www.postgresql.org/docs/current/mvcc-intro.html), [row-level locks](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-ROWS)).
- Tenant isolation: `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` and `CREATE POLICY` limit which rows a role's queries can read and change ([row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)).
- Backups: `pg_dump` takes logical backups, and a base backup with continuous WAL archiving allows point-in-time recovery ([continuous archiving](https://www.postgresql.org/docs/current/continuous-archiving.html)).

## Alternatives considered

### SQLite

- Pros: no database server to run; the database is one file opened inside the service's process.
- Cons:
  - SQLite allows one writer at any instant, and other writers queue ([when to use SQLite](https://www.sqlite.org/whentouse.html)). WAL mode lets readers run alongside the writer but still allows only one writer at a time ([WAL](https://www.sqlite.org/wal.html)).
  - SQLite has no roles and no row-level security, so tenant isolation would depend on every query in the application adding the tenant condition.
  - SQLite's online backup API and `VACUUM INTO` copy a consistent snapshot of the file ([backup API](https://www.sqlite.org/backup.html)). It has no built-in continuous archiving, so a restore can only return to the moment of a snapshot.
- Rejected: write serialization and the lack of database-enforced tenant isolation conflict with the first two requirements, and for backups it offers snapshots only.

## Consequences

- The team operates a PostgreSQL server, or uses a managed one, with connection limits, version upgrades and monitoring that an embedded SQLite file does not need. The hosting choice is outside this ADR.
- Superusers and roles with `BYPASSRLS` always bypass row-level security, and a table's owner bypasses it unless the table sets `FORCE ROW LEVEL SECURITY` ([row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)). For the policies to apply, the service connects as a role that is not a superuser and lacks `BYPASSRLS`, and that either owns no tenant tables or meets tables that force row-level security.
- `pg_dump` sets `row_security` to off and fails for a role that row-level security would restrict; superusers, table owners and roles with `BYPASSRLS` dump every row ([CREATE ROLE](https://www.postgresql.org/docs/current/sql-createrole.html)). The backup job therefore runs as a more privileged role than the service, and its credentials need tighter handling.
- Tests of tenant isolation need a real PostgreSQL instance, because an SQLite test double does not enforce row-level security.
- How tenants map to tables (shared tables with a tenant column, or a schema per tenant) is not decided here. Row-level security matters for the tables that hold more than one tenant's rows.
