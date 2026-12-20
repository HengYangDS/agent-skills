# Decision Record: Write Model and Read Model Storage

Status: Draft (not yet published to Notion)

## Context

Decisions from the current thread on how the system stores and serves its data.

## Decisions

- **Write model — Postgres.** The write model is stored in Postgres.
- **Read model — event log.** Reads are served from an event log.

## Open question

- **Event retention:** how long to keep events — 30 days or 90 days. Not yet decided.

## Next step

- Resolve the event retention period (30 vs 90 days) and update this record.
