## Context

The revert `revert-network-retry` (`be5f8c7`, archive `73d3a49`) undid
`362adf9` and its archive `6915d0f` because their full proofs had run outside
the host admission queue. The restore puts the same content back on `73d3a49`,
proved through a host admission ticket.

## Goals / Non-Goals

**Goals:**

- Restore `tools/skills-consistency.py` and `tools/test_skills_consistency.py`
  to their `94a2f04` content.
- Restore the archived documents of `skills-consistency-network-retry`.

**Non-Goals:**

- Changing the retry behaviour or its tests.
- Touching the `d868c83` probe or any other file.

## Decisions

- The files are checked out from `94a2f04`; apart from the revert change's own
  documents the tree equals `94a2f04`.
- The proof runs through the host admission queue via `queue-ticket.py`.

## Risks / Trade-offs

- None beyond the proof wait; the content matches `94a2f04` byte for byte.
