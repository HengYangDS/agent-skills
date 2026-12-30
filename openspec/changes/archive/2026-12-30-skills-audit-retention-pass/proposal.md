## Why

On 2026-12-30 the owner said 「快进，然后清 skills-audit」. `evals/README.md`
holds the archive retention rule: a batch that a retrospective has reviewed
may have its `runs/<package>/<harness>/work` folders emptied, leaving
`cases.json`, `results/`, `logs/` and the per-run logs. The 2026-12-29
retrospective covered up to 12:00 CST; work continued that day and three
batches were created after it (`l2-20261229-update`,
`l2-20261229-archify-update`, `l2-20261229-ddwg-update`), with no
retrospective yet covering 2026-12-29 12:00 to 2026-12-30. Eight batches
still hold `work/` folders (255 tracked files, 79 folders, about 5 MB).

## What Changes

- Add `records/2026-12-30-retrospective.md`, the daily deep retrospective
  covering 2026-12-29 12:00 to 2026-12-30 10:00, which reviews the three
  2026-12-29 batches.
- Empty the `runs/<package>/<harness>/work` folders of the eight reviewed
  batches with `git rm`.
- Add `records/2026-12-30-skills-audit-cleanup.md` and note the second
  application in `evals/README.md`.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`skills-audit/l2-*/runs/**/work/` (deletions only), `evals/README.md`,
`records/2026-12-30-retrospective.md`,
`records/2026-12-30-skills-audit-cleanup.md`.
