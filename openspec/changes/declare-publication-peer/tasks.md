# Tasks

## 1. Declare the peer

- [x] 1.1 Add `.ethos/release.toml` with the `github` publication peer on the
      `origin` remote.

## 2. Verify

- [x] 2.1 `ethos prove --readiness --execute` passes on this lane head.
- [x] 2.2 `ethos prove --full --execute` proves this lane head.
- [x] 2.3 After land, `ethos publish --ref refs/heads/dev --probe-remote` no
      longer reports `publication_peers_missing`.
