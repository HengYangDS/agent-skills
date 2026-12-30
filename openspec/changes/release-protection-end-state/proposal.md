## Why

On 2026-12-30 the owner asked for the branch setup to be finished at its
root cause, the ideal end state, clean and complete (「要求按照理想终态，上位本质地处理，全面干净彻底」).
The three layers that protect `main` and `dev` disagree in wording and in
one case in practice: the GitHub ruleset `accepted and release branches`
(active since 2026-12-27, no bypass actors) blocks deletion and non-fast-forward
on `refs/heads/main` and `refs/heads/dev`; the ETHOS branch role policy
name `main` the release branch and `dev` the accepted branch, and
`[release] mirror = "accepted_ff"` now aligns local `main` at closeout; but
`.ethos/release.toml` never declares the protected branches, while
`symphron`, `agentic-workstation-notes` and `dmgr` declare
`[protected_refs] branches = ["main", "dev"]`, and `origin/main` advances
only by a raw `git push origin dev:refs/heads/main` outside `ethos publish`.

## What Changes

- Add `[protected_refs] branches = ["main", "dev"]` to `.ethos/release.toml`;
  the keys must equal the branch role policy's protected branches.
- Add `records/2026-12-30-branch-end-state.md` stating the end state, the
  three layers, and the native publication of `dev` and `main` in one
  receipt.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`.ethos/release.toml`, `records/2026-12-30-branch-end-state.md`.
