## 1. Release configuration

- [x] 1.1 Add `LICENSE` (MIT) and declare it in `pyproject.toml` and the README.
- [x] 1.2 Make `VERSION` the only version source (`dynamic = ["version"]`, hatchling) and rerun `uv lock`.
- [x] 1.3 Declare protected branches and tags and the attestation format in `.ethos/release.toml`.
- [x] 1.4 Add the `[0.1.0] - 2026-12-30` section to `CHANGELOG.md`.

## 2. Verify

- [x] 2.1 `release_policy_report` passes with no gaps; the unit suite and `uv lock --check` pass.
- [x] 2.2 The full proof passes and the lane lands.
