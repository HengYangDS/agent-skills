# Declare the GitHub publication peer so `ethos publish` can push the accepted branch

## Why

`ethos publish --ref refs/heads/dev --probe-remote` blocks with
`publication_peers_missing`: `.ethos/release.toml` is absent, so the repository
declares no publication peers, and the local accepted branch `dev` cannot be
published to `origin`.

## What Changes

- Add `.ethos/release.toml` with one `[[publication.peers]]` entry: id and
  provider `github`, role `public_distribution`, `git_remote = "origin"`, and
  capabilities `repository` and `publication`. The repository has no CI workflow
  file, so no `ci_cd` capability is declared.

## Capabilities

### New Capabilities

None. The declaration is release configuration with no spec-level behaviour
change, so the change sets `skip_specs: true` in `.openspec.yaml`.

### Modified Capabilities

None.

## Impact

`.ethos/release.toml`. `ethos publish` can then target `refs/heads/dev` on the
`origin` remote.
