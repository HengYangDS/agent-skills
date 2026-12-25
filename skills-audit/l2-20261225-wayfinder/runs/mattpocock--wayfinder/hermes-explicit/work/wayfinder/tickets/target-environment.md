---
id: target-environment
title: Target PostgreSQL environment
labels: [wayfinder:grilling]
state: open
assignee:
blocked_by: []
---

## Question

What PostgreSQL does this move target, and what deployment shape must the migration work with?

Decide:

- Managed service or self-hosted, and the major version (version support policy is part of this).
- Where the API and the nightly job run relative to the database (same network, latency, TLS).
- How many API instances and job runners will connect, so connection pooling and failover expectations are fixed.
- Whether staging can be a second database on the same server or needs its own instance.

This is the target for decisions; provisioning it is ticketed separately.
