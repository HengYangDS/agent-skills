# Read and write architecture

## Decisions

- **Write model:** Use Postgres.
- **Reads:** Use an event log.

## Open question

Should we keep events for **30 days** or **90 days**?
