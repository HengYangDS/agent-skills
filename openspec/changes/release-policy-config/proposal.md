## Why

`ethos land --release` refuses this repository with `release_tag_not_declared`
and five release-policy gaps: `release_file_missing:LICENSE`,
`release_version_manifest_invalid`, `package_version_mismatch`,
`protected_tags_policy_missing` and `attestation_formats_incomplete`. The
repository had no license, no build backend, declared its version twice (in
`VERSION` and `pyproject.toml`), and `.ethos/release.toml` declared neither
protected tags nor an attestation format. The owner asked for the gaps to be
filled so the first release can be tagged.

## What Changes

- Add `LICENSE` (MIT, Copyright (c) 2026 Yang HENG) and declare it in
  `pyproject.toml` (`license`, `license-files`) and in the README.
- Make `VERSION` the only version source: `pyproject.toml` uses
  `dynamic = ["version"]`, reads it through `hatchling` (`[build-system]` and
  `[tool.hatch.version]`), and `uv.lock` no longer pins the virtual package's
  version.
- Add `tags = ["v*"]` to the `[protected_refs]` table already declared on
  `dev` (branches `main` and `dev`) and add `[attestation] formats =
["spdx-2.3-json"]` to `.ethos/release.toml`.
- Add the `0.1.0` entry to `CHANGELOG.md`.

**BREAKING**: none. `.openspec.yaml` sets `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

`LICENSE`; `pyproject.toml`; `uv.lock`; `.ethos/release.toml`;
`CHANGELOG.md`; `README.md`.
