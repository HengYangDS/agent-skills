## Why

On 2026-12-29 the owner asked to update the pin of `hengyangds--data-department-work`
(「改 pin」). The upstream `data-department-work-guidelines` repository's `v11.0.0` tag
was rebuilt after a history rewrite: the pinned commit `0ca7994313b7` is no longer on
the remote (`upload-pack: not our ref`), the Manager check reports `error`, and the
consistency check reports `pin_drift` (remote `362082c0f37c` != pinned `0ca7994313b7`).

## What Changes

- Update the `[[pin]]` block of `hengyangds--data-department-work` in
  `governance/intent.toml` to `v11.0.0` revision
  `362082c0f37cb957594ba6845b1010585fb8edb7`, `since` 2026-12-29.
- The Manager library copy was moved to the same commit with `skills update`; the
  skill directory is unchanged between the two commits, so its content hash and the
  ledger rows stay the same.

**BREAKING**: none. No standard requirement changes; `.openspec.yaml` sets
`skip_specs: true`.

Out of scope: the `failed` `diagram-design` / codex L2 row.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`governance/intent.toml`.
