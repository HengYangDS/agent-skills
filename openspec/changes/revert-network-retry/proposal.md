## Why

On 2026-12-31 the audit session landed two commits (`362adf9` and its archive
`6915d0f`) whose full proofs ran outside the host admission queue: ticket 10489
was queued at 23:08 and never admitted, and two full proofs were run directly.
The owner said 「回退吧，改回后重新走票跑证明」. This change reverts those two
commits; a following change restores their content with proofs through the
queue.

## What Changes

- Revert `6915d0f` (archive of `skills-consistency-network-retry`) and
  `362adf9` (`tools/skills-consistency.py` network retry constants and
  functions, its 84 lines of tests, and the change documents).
- The later `d868c83` probe of `github.com` and its import stay.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`tools/skills-consistency.py`, `tools/test_skills_consistency.py`,
`openspec/changes/archive/2027-01-01-skills-consistency-network-retry/`.
