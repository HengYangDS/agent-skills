# ADR-001: Choose PostgreSQL over SQLite for multi-tenant billing

## Status

Accepted

Decision maker: Project owner

## Date

2026-12-19

## Context

Issuing invoices for one tenant should not hold up payment recording for another. Each tenant must see and change only its own billing records, even if a query omits a tenant filter. If a billing job corrupts data, we need a way to recover valid transactions made since the last backup.

## Decision

Use PostgreSQL as the primary database for the multi-tenant billing service.

- **Concurrent writers:** Transactions can update independent rows in parallel. Conflicting updates to the same invoice may still wait.
- **Row-level security (RLS):** Enable RLS on every shared tenant table and define policies that restrict reads and writes to the authenticated tenant's rows. Run the service as a non-owner role without superuser or `BYPASSRLS` privileges.
- **Backups and recovery:** Combine base backups with continuous archiving of the write-ahead log (WAL). With a valid base backup and an unbroken WAL archive, point-in-time recovery can restore the whole cluster to just before a faulty billing job.

## Alternatives Considered

SQLite is simpler to deploy because it runs inside the application. Its WAL mode lets readers run alongside a writer, but each database still admits only one writer at a time. SQLite has no native RLS policies, so the application would have to enforce tenant isolation in shared tables. Its online backup API produces consistent snapshots, but recovering changes between snapshots would require additional tooling.

## Consequences

We trade an embedded database for a server we must operate or pay to have managed. The service must set the tenant context for each transaction and test isolation when connections are reused. Operators must monitor WAL archiving and rehearse restores. For a single tenant's recovery, restore to a separate cluster and reconcile that tenant's records so other tenants keep their later transactions.
