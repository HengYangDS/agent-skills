---
id: downtime-budget
title: Downtime budget
labels: [wayfinder:grilling]
state: open
assignee:
blocked_by: []
---

## Question

What does "without downtime" mean for this migration, precisely enough that options can be judged against it?

- No failed requests at all, including in-flight writes during any switch?
- A short write-freeze (milliseconds to a few seconds) is allowed if reads keep serving?
- A degraded mode is acceptable (e.g. writes rejected with retryable errors, reconciled later)?

State the acceptable error rate and duration, and whether the nightly reconciliation window counts as downtime.
