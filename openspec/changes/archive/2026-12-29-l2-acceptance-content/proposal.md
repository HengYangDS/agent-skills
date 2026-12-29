## Why

The 2026-12-29 deep retrospective traced the diagram-design/codex L2 failure
to its acceptance check: the case's floor `min_bytes: 5000` stood above the
skill's own minimal template (`assets/template.html`, 4,197 bytes), and
codex wrote a 4,154-byte HTML file that the skill's own `self_check.py`
accepted. The owner decided on 2026-12-29 to keep that row failed and the
case unchanged (「diagram-design 的 codex 行先保持失败，不改用例。」) and asked
for the root cause to be fixed above the case (「如何根因上位修复？」,
「按建议实施」).

## What Changes

- `evals/README.md`: state that a case from 2026-12-29 asserts completeness
  by content, that `min_bytes` is only an anti-empty guard bounded by the
  smallest template the skill ships for the deliverable, and that a skill's
  own validator runs as the primary criterion through `runs`.
- `skills-audit/l2_runner.py`: add the `runs` acceptance criterion (run a
  command in the work or skill directory; exit 0 passes), and print the
  actual bytes and unmatched `contains` patterns when a check fails.
- `tools/test_l2_runner.py`: tests for `runs` and the failure detail, and a
  check over committed `cases.json` batches dated 2026-12-29 or later.

**BREAKING**: none. Earlier batches, the diagram-design case and its failed
ledger row stay as recorded.

## Capabilities

### New Capabilities

None. The change tightens the L2 case convention and its runner; no
spec-level capability changes, so `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

`evals/README.md`, `skills-audit/l2_runner.py`, `tools/test_l2_runner.py`.
