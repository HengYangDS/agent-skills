# Design: declare the protected branches and publish main with dev

## Context

Verified on 2026-12-30:

- `gh api repos/HengYangDS/agent-skills/rulesets` lists ruleset 30626777
  `accepted and release branches`, enforcement `active`, including
  `refs/heads/dev` and `refs/heads/main`, with rules `deletion` and
  `non_fast_forward` and no bypass actors. Classic branch protection is not
  available on this plan (HTTP 403), so the ruleset is the forge layer.
- ETHOS's role policy names `main` the release branch and `dev` the accepted
  branch; `release_role_policy_gaps` reports `protected_branches_policy_missing`
  when a declared `[protected_refs] branches` differs from that set.
- `.[release] mirror = "accepted_ff"` (commit 605e53b) made the 2026-12-30
  archive closeout fast-forward local `main` to the accepted head.
- `ethos publish --ref refs/heads/dev --ref refs/heads/main --probe-remote`
  derives one receipt for both refs, so `origin/main` can advance through
  publication admission and a proof binding instead of a raw push.

## Goals / Non-Goals

**Goals:**

- Declare `[protected_refs] branches = ["main", "dev"]`, matching the policy.
- State in one record how the three layers fit and how `main` advances.

**Non-Goals:**

- Changing the ruleset, adding tags, or touching any other repository.
- Declaring release tags this repository does not use.

## Decisions

- The declaration follows the sibling repositories' shape; no `tags` key is
  added because this repository publishes no release tags.
- `origin/main` advances in the same publication as `dev`
  (`--ref refs/heads/dev --ref refs/heads/main`), replacing the raw push.

## Risks / Trade-offs

- A future mismatch between the declaration and the role policy now fails
  closed with `protected_branches_policy_missing`; that is the intended
  guard, not a defect.

## Verification

- `ethos status` and the release role policy report no gap.
- `ethos publish --ref refs/heads/dev --ref refs/heads/main --probe-remote`
  derives one receipt after the closeout.
- `ethos prove --full --execute` proves the lane head.
