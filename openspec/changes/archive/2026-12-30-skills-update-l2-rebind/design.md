# Design: L2 rerun of the five packages refreshed on 2026-12-30

## Context

The audit session refreshed 6 library packages on 2026-12-30 10:05–10:15 CST.
Each is deployed as a symlink to the library copy, so the harnesses read the
new content at once. `heygen-com--media-use` has no ledger rows and is not
deployed; the other five have 14 rows (hermes-agent 2, the other four 3 each).

## Goals / Non-Goals

**Goals:**

- Judge the 14 L2 rows at the new content hashes and rebind them.

**Non-Goals:**

- The 3 `source_gone` packages (`emilkowalski--animate`,
  `find-animation-opportunities`, `review-animations`): upstream merged them
  into `emil-design-eng` and `improve-animations` on 2026-12-25; the owner said
  「都先保留」 on 2026-12-28 and they stay unchanged.
- Changing any skill package or the case assertions.

## Decisions

- Copy each case unchanged from the newest batch that ran it; all five pass
  `rule_violations` and `template_violations` of the 2026-12-29 acceptance rule.
- Run the harnesses the ledger rows name: claude_code by a general-purpose
  subagent judged with `claude_skill`, codex and hermes through `l2_runner.py`.
- Rebind each row to the new content hash, `since` 2026-12-30, with the new
  batch result path appended to `evidence`.
- Record the three `source_gone` packages as accepted findings
  (`update:emilkowalski--<name>@*`) with the owner's 2026-12-28 word
  「都先保留」 and the upstream merge as the reason, so the daily check stops
  reporting them while the packages stay in the library.

## Risks / Trade-offs

- A row may fail or not select the skill; it is recorded as it comes and
  handled by the usual named rerun.

## Verification

- The unit suite passes, including the committed-cases check over the new
  batch.
- The consistency check reports no new finding after the rebind.
- `ethos prove --full` on the lane head proves the change.
