# 2026-12-30: the branch end state of agent-skills

The owner asked on 2026-12-30 to finish the branch setup at its root cause,
toward the ideal end state (「要求按照理想终态，上位本质地处理，全面干净彻底」).
This record states that end state, the three layers that enforce it, and
what changed.

## The end state

- `main` is the release branch and the default branch; `dev` is the accepted
  branch. Both are protected. `candidate/dev` is the candidate, and each
  Change lands through a `work/*` lane.
- `main`, `dev` and `origin/main`, `origin/dev` all stand on the accepted
  head after a landing; no branch is left behind.
- No person or raw command moves a protected ref: the forge refuses deletion
  and non-fast-forward, ETHOS admits every ref move, and the publication
  carries a proof-bound receipt.

## The three layers

1. **Forge.** The GitHub ruleset `accepted and release branches`
   (`gh api repos/HengYangDS/agent-skills/rulesets`, id 30626777, active
   since 2026-12-27 20:00 CST) includes `refs/heads/dev` and
   `refs/heads/main`, applies `deletion` and `non_fast_forward`, and names
   no bypass actors. Classic branch protection is not available on this
   plan (HTTP 403); the ruleset is the forge layer.
2. **ETHOS role policy and declaration.** ETHOS names `main` the release
   branch and `dev` the accepted branch. `.ethos/release.toml` now declares
   `[protected_refs] branches = ["main", "dev"]`, the same set, as
   `symphron`, `agentic-workstation-notes` and `dmgr` do; a declaration
   that differs from the policy fails closed with
   `protected_branches_policy_missing`. `[release] mirror = "accepted_ff"`
   makes each accepted closeout fast-forward local `main` to the accepted
   head (proved by the closeout of commit `d3c79b9` on 2026-12-30).
3. **Publication.** `ethos publish --ref refs/heads/dev
--ref refs/heads/main --probe-remote` derives one receipt for both refs
   at the proved head; `--apply --authorize` pushes both. `origin/main`
   advances this way, not by a raw `git push origin dev:refs/heads/main`.

## What changed on 2026-12-30

- Commit `605e53b` added `[release] mirror = "accepted_ff"`.
- This Change adds `[protected_refs] branches = ["main", "dev"]`.
- `main`, `dev`, `candidate/dev`, `origin/main` and `origin/dev` all stood
  on `d3c79b9` before this Change landed; this Change's closeout moves them
  together again.
