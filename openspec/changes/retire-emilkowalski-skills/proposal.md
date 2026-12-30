## Why

The three library packages `emilkowalski--animate`,
`emilkowalski--find-animation-opportunities` and
`emilkowalski--review-animations` have been `source_gone` since upstream
emilkowalski/skills merged them on 2026-12-25 (commit `4d18fa4f08`, PR #78):
`animate` into `emil-design-eng`, the other two into `improve-animations`
(`review` and `find` ways). The two successors are in the library and passed
L2 on 2026-12-28. On 2026-12-30 12:16 CST the owner, after this was researched,
said 「那就把这三个退役吧」.

## What Changes

- The three packages were removed from the Skills Manager library at 12:17 CST
  with `skills-manager-cli --json skills remove emilkowalski--animate
emilkowalski--find-animation-opportunities emilkowalski--review-animations --yes`
  (`deleted: 3`): library copies, the claude_code/codex/hermes links and the
  database rows are gone.
- Remove their 9 L2 rows from `evals/evidence.json` and the 3 accepted entries
  added earlier on 2026-12-30 from `tools/skills-consistency.json`.
- Add `records/2026-12-30-retire-emilkowalski.md`.

**BREAKING**: none. No standard or intent requirement changes; `.openspec.yaml`
sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`evals/evidence.json`, `tools/skills-consistency.json`,
`records/2026-12-30-retire-emilkowalski.md`.
