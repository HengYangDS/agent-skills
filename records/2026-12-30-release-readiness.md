# 2026-12-30: release policy configuration completed

## What was missing

After `[release] mirror = "accepted_ff"` was declared (commit `d3c79b9`),
`ethos land --release` still refused with `release_tag_not_declared`, and
`release_policy_report` returned `verdict: fail` with five gaps:

- `release_file_missing:LICENSE`
- `release_version_manifest_invalid`
- `package_version_mismatch`
- `protected_tags_policy_missing`
- `attestation_formats_incomplete`

The owner said 「补齐」 and 「要求做得完整、干净、彻底」 at 14:20–14:21 CST.

## Changes

- `LICENSE`: MIT License, `Copyright (c) 2026 Yang HENG`, copied verbatim
  from `~/projects/web-ingest-gate/LICENSE`. `pyproject.toml` declares
  `license = "MIT"` and `license-files = ["LICENSE"]`; the README gains a
  License section.
- `pyproject.toml`: `version = "0.1.0"` is replaced by `dynamic = ["version"]`;
  `[build-system]` uses `hatchling`; `[tool.hatch.version]` reads `VERSION`
  with pattern `^(?P<version>\S+)$`. `[tool.uv] package = false` is kept.
  `uv lock` reran: the only change in `uv.lock` is the removal of the virtual
  package's `version = "0.1.0"` line.
- `.ethos/release.toml`: adds `tags = ["v*"]` to the `[protected_refs]` table
  that the `release-protection-end-state` Change declared on `dev` at 14:35
  CST (branches `main` and `dev`), and `[attestation] formats =
["spdx-2.3-json"]`.
- `CHANGELOG.md`: adds `## [0.1.0] - 2026-12-30` with `### Added` (license,
  release policy, single version source) and the three earlier Unreleased
  bullets under `### Changed`.

## Verification

- `release_policy_report` on the lane: `verdict: pass`, `gaps: []`, version
  `0.1.0`, tag `v0.1.0`, `all_package_versions_match: True`.
- Unit suite: 124 tests pass. `uv lock --check` passes.
