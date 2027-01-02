# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- Lock ETHOS `0.3.0-beta.4` instead of `0.3.0-beta.3` and rebind the hook runtime to it. No
  specification requirement changes (`skip_specs`).

## [0.1.0] - 2026-12-30

### Added

- License the repository under MIT (`LICENSE`, declared in `pyproject.toml` and linked from the README).
- Declare the release policy in `.ethos/release.toml`: protected branches `main` and `dev`, protected tags `v*`, and the `spdx-2.3-json` attestation format.
- Declare the version once in `VERSION`; `pyproject.toml` reads it dynamically.

### Changed

- Lock ETHOS `0.3.0-beta.3` instead of `0.3.0-beta.2` and rebind the hook runtime to it. No
  specification requirement changes (`skip_specs`).
- Lock ETHOS `0.3.0-beta.2` instead of `0.2.0` and rebind the hook runtime to it. No
  specification requirement changes (`skip_specs`).
- Read `intent.toml` in `tools/skills-consistency.py` and `tools/intent.py` with `tomllib`,
  dropping the Python 3.9 line reader and fallback now that the daily audit runs Python 3.14.
