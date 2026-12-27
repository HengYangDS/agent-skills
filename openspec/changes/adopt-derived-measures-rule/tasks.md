# Tasks

## 1. Add the rule

- [x] 1.1 Run `ethos lane repair-paradigm --apply` with this change covering
      `openspec/config.yaml`; done when `openspec/config.yaml` carries the
      planned design rule and the gap is gone. (2026-12-27: repair-paradigm
      applied edit 1, gap cleared.)

## 2. Verify

- [x] 2.1 `ethos prove --readiness --execute` passes on this lane head.
      (2026-12-27: pass, observed, 0 gaps.)
- [x] 2.2 `ethos prove --full --execute` proves this lane head. (2026-12-27:
      ticket 30176, 10 gates, attestation 5584e7f6.)
