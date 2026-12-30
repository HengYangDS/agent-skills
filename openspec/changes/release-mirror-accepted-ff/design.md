# Design: declare the accepted fast-forward release mirror

## Context

`agent-skills` was adopted into ETHOS on 2026-12-26 after its `main` had
stopped moving at `3180889`; `dev` became the published mainline and
`origin/main` was fast-forwarded to `dev` on 2026-12-30. The local `main`
branch in `~/projects/agent-skills` was left behind. ETHOS refuses a direct
ref move (`release_ref_move_no_ref_intent`) and `ethos land --release`
(`release_tag_not_declared`); the declared mechanism is the release mirror.

## Goals / Non-Goals

**Goals:**

- Declare `[release] mirror = "accepted_ff"` so closeout fast-forwards local
  `main` to the accepted head.

**Non-Goals:**

- Changing any branch protection, tag, remote or other repository setting.
- Adding `[protected_refs]` or other keys this repository does not use.

## Decisions

- Copy the single key used by `symphron`, `agentic-workstation-notes`,
  `dmgr` and `filmkit`: `[release]` with `mirror = "accepted_ff"`.
- Local `main` is fast-forwarded by the closeout of this Change; nothing
  else moves it.

## Risks / Trade-offs

- From now on every closeout also moves local `main`; this matches the
  owner's decision of 2026-12-30 that `main` follows `dev`.

## Verification

- After closeout, `git rev-parse main` equals the accepted head and
  `git branch -vv` shows `main` in sync with `origin/main`.
- `ethos prove --full --execute` proves the lane head.
