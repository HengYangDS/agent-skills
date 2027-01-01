## Why

The change `revert-network-retry` (`be5f8c7`, archive `73d3a49`) undid
`362adf9` and `6915d0f`, whose full proofs had not gone through the host
admission queue. The owner said 「回退吧，改回后重新走票跑证明」. This change
restores the retry content as a new change whose proof runs through the queue.

## What Changes

- Restore `tools/skills-consistency.py` and `tools/test_skills_consistency.py`
  to their `94a2f04` content: the network retry constants and functions, the
  retry pass and the collapsed `network` finding in `read_updates`, and the
  corresponding 84 test lines.
- Restore the archived documents of `skills-consistency-network-retry` under
  `openspec/changes/archive/2027-01-01-skills-consistency-network-retry/`.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`tools/skills-consistency.py`, `tools/test_skills_consistency.py`,
`openspec/changes/archive/2027-01-01-skills-consistency-network-retry/`.
