# ADR-001: Use PostgreSQL over SQLite for the multi-tenant billing service

**Status**: Accepted
**Date**: 2026-12-19

## Context

The multi-tenant billing service stores tenant-scoped accounts, invoices and
ledger entries. Several request handlers and background jobs write at the same
time, every query must be confined to the calling tenant, and billing data must
be recoverable to a point in time.

## Decision

Use PostgreSQL as the service's database instead of SQLite.

## Decision Drivers

- Concurrent writers from multiple service instances
- Tenant isolation enforced by the database itself
- Point-in-time backups and restores

## Alternatives Considered

### SQLite

- Pros: embedded, no separate server, simple operations.
- Cons: a single writer at a time, so concurrent writers queue or fail with
  `SQLITE_BUSY`; no built-in row-level security; backup is a whole-file copy,
  with no point-in-time recovery while the service is writing.
- Rejected: it fails all three drivers.

### PostgreSQL (chosen)

- Pros: many concurrent writers via MVCC; row-level security (RLS) policies
  bind tenant isolation to the database session; continuous archiving and
  point-in-time recovery.
- Cons: needs a managed or operated server, connection pooling, and RLS
  policies plus roles to maintain.

## Consequences

- Every tenant table gets RLS enabled with a `tenant_id` policy, and the
  application connects under a non-owner role so the policy always applies.
- Backups use PostgreSQL base backups plus WAL archiving for point-in-time
  recovery; restore drills are required to prove it.
- Local development and tests need a PostgreSQL instance; SQLite is no longer
  a supported backend.

## References

- PostgreSQL row-level security: https://www.postgresql.org/docs/current/ddl-rowsecurity.html
- PostgreSQL continuous archiving and PITR: https://www.postgresql.org/docs/current/continuous-archiving.html
