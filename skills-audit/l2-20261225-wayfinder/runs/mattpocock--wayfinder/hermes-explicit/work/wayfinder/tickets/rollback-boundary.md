---
id: rollback-boundary
title: Rollback boundary
labels: [wayfinder:grilling]
state: open
assignee:
blocked_by: [cutover-topology]
---

## Question

What can be rolled back, how far, and at what point does rolling back stop being possible?

Decide, from the cutover topology:

- The reversal for each phase: before read flip, between read flip and write flip, after SQLite writes stop.
- Whether writes made only in PostgreSQL after the flip are replicated back to SQLite, or whether rollback is only possible before the write flip.
- Abort criteria and the checkpoint at which the old database is frozen as read-only recovery material.
- How long the final SQLite snapshot is kept, and who decides to delete it.

This sets the boundary that the decommissioning fog item waits on.
