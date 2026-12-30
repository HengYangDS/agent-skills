# Design: complete the release policy configuration

## Context

`ethos.repository.release.configuration.release_policy_report` reported
`verdict: fail` with the five gaps above. The release flow (`ethos land
--release`) needs a protected tag pattern, a valid version manifest whose
package version matches `VERSION`, a license file, and an attestation format.
Sibling repositories (ddwg, filmkit, ETHOS) use the same shapes.

## Goals / Non-Goals

**Goals:**

- Close every gap so `release_policy_report` passes and `v0.1.0` can be tagged.

**Non-Goals:**

- No new code, tests, or checks; no change to the publication peer or the
  `[release] mirror = "accepted_ff"` setting.
- No `0.1.1`/`0.2.0` bump; `VERSION` stays `0.1.0`.

## Decisions

- **License MIT** copied verbatim from the owner's sibling repository
  `web-ingest-gate/LICENSE` (`Copyright (c) 2026 Yang HENG`). The repository
  is the owner's and no other license was stated.
- **Version manifest**: ETHOS requires `project.version` absent with
  `dynamic = ["version"]`; `VERSION` already holds `0.1.0`. `hatchling` reads
  it with pattern `^(?P<version>\S+)$`. `[tool.uv] package = false` stays, so
  the virtual package has no pinned version in `uv.lock`.
- **Protected refs**: `branches = ["main", "dev"]` was declared on `dev` by
  the `release-protection-end-state` Change; this Change adds `tags = ["v*"]`
  beside it, matching the release tag name `v{VERSION}`.
- **Attestation format**: `spdx-2.3-json`, the format the other managed
  repositories declare.
- **CHANGELOG**: a `## [0.1.0] - 2026-12-30` section; the three existing
  Unreleased bullets move under `### Changed`, the new configuration under
  `### Added`.

## Risks / Trade-offs

- The MIT license text names Yang HENG as copyright holder; changing the
  holder or license later is a one-line edit in `LICENSE` and `pyproject.toml`.
- `uv lock` must be rerun whenever `pyproject.toml` changes; it was rerun and
  only the virtual package's `version` line disappeared.

## Verification

- `release_policy_report` returns `verdict: pass` with no gaps.
- The unit suite passes; `uv lock --check` passes; `ethos lane format --check`
  passes.
- After the release, `git ls-remote` shows tag `v0.1.0` at the accepted head.
