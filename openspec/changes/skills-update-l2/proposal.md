## Why

On 2027-01-01 the daily consistency check of the Hindsight daily audit reported
27 new findings: `pin_drift` for `hengyangds--data-department-work` (library at
v11.5.0 `bd2b9588`, pinned v11.4.0 `83dfcf85`), 25 `evidence_expired` rows for
nine deployed packages whose library contents changed after 2026-12-30, and one
`read_error`: `skills check --all` timed out after 2320 s because `github.com`
stopped answering while `api.github.com` answered. The owner said
「做完全的修复优化」 in that session.

## What Changes

- Move the `hengyangds--data-department-work` pin in `governance/intent.toml`
  to branch `v11.5.0`, revision `bd2b9588c3667c83b0e38975032c26a3bbe1730d`,
  `since` 2027-01-01. The library content hash stays `849402cf0eb0`, so its
  three L2 rows stay bound to v11.4.0's content.
- In `tools/skills-consistency.py`, probe `github.com` over HTTPS with a 5 s
  timeout before running `skills check --all`; when it is unreachable, raise
  one `read_error` at once instead of letting the check hang for 38 minutes.
- Add the L2 rerun batch `skills-audit/l2-20270101-update/` with the newest
  case for each of the nine packages, and rebind their 25 L2 rows in
  `evals/evidence.json` to the current content hashes, `since` 2027-01-01.
- Add `records/2027-01-01-update.md`.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`governance/intent.toml`, `tools/skills-consistency.py`,
`tools/test_skills_consistency_drift.py`, `evals/evidence.json`,
`skills-audit/l2-20270101-update/`, `records/2027-01-01-update.md`.
