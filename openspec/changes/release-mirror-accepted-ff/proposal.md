## Why

On 2026-12-30 the owner handed this repository's local `main` branch to this
session. Local `main` sits at `3180889` while `dev`, `origin/dev` and
`origin/main` are at `2049a74` (55 commits ahead). A direct ref move is
refused by the ETHOS hook (`release_ref_move_no_ref_intent`), and
`ethos land --release` is refused with `release_tag_not_declared` because
this repository declares no release mirror. The other managed repositories
(`ethos`, `symphron`, `agentic-workstation-notes`, `dmgr`, `filmkit`) declare
`[release] mirror = "accepted_ff"` in `.ethos/release.toml`, and closeout
fast-forwards their local `main` with the accepted head.

## What Changes

- Add `[release] mirror = "accepted_ff"` to `.ethos/release.toml`.
- The closeout of this Change fast-forwards local `main` to the accepted
  head; no other ref changes.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`.ethos/release.toml`; local `main` branch (via closeout).
