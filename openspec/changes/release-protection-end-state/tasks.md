## 1. Declaration and record

- [x] 1.1 Add `[protected_refs] branches = ["main", "dev"]` to `.ethos/release.toml`.
- [x] 1.2 Add `records/2026-12-30-branch-end-state.md` with the three layers and the native publication.

## 2. Verify

- [x] 2.1 The release role policy reports no gap; `ethos publish --ref dev --ref main --probe-remote` derives one receipt.
