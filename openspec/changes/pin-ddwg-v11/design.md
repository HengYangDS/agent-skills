# Design: update the ddwg pin to the rebuilt v11.0.0

## Context

`governance/intent.toml` pins `hengyangds--data-department-work` at branch `v11.0.0`
revision `0ca7994313b7` since 2026-12-12. The upstream history was rewritten and the
tag rebuilt; the remote `v11.0.0` now peels to `362082c0f37cb957594ba6845b1010585fb8edb7`.
The old commit is gone from the remote, so the Manager cannot check the pinned
revision.

## Goals / Non-Goals

**Goals:**

- The pin names the current `v11.0.0` commit, and the consistency check reports no
  `pin_drift` for the package.

**Non-Goals:**

- Changing the pinned branch or any other pin.
- Re-reviewing the package's L2 rows: the skill directory content is identical
  between the two commits (checked with `git diff` in the local clone).

## Decisions

- Update the Manager library copy first (`skills-manager-cli --json skills update
hengyangds--data-department-work`): `source_revision` moved to `362082c0f37c`,
  `content_hash` stayed `5a2e98e4…`.
- Then set the pin revision and `since` date in `governance/intent.toml`.

## Risks / Trade-offs

- The upstream history may be rewritten again; the pin would then drift the same
  way and be updated the same way.

## Verification

- `skills-consistency.py --no-updates --json` reports `new: 0`.
