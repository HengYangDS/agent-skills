# 2026-12-31 deep retrospective and plan

Written 2026-12-31 08:10 CST, on the owner's request (07:54 「综合全上下文，针对本项目做完整深度复盘，并给出后续规划」).
It covers 2026-12-30 10:00 to 2026-12-31 08:00 CST, since the 2026-12-30
retrospective. The state below was read again at 07:55–08:10 CST (git refs,
ledger, consistency check, library records, `skills-audit/`); evidence is
cited by commit, record, ticket or handover entry.

## 1. The goal and where it stands

The goal stands: one declaration per capability, materialised natively on
each harness, reconciled daily, and each deployed package and harness
judged on the library's current content. In this period the owner also
asked for the branch end state (main follows dev, protection declared at
every layer) and for the cross-repository state to be brought to the same
standard (main sync, the recruitment repository's history).

State at 07:55–08:10 CST on 2026-12-31:

- `dev` = `main` = `candidate/dev` = `origin/dev` = `origin/main` = `f015ae6`;
  main checkout clean; no active Change; `ethos status` pass/ready; the only
  worktrees are the main checkout and `candidate-dev`.
- Ledger `evals/evidence.json`: 510 rows (504 passed, 6 pending, 0 failed);
  18 candidates, due 2027-01-17.
- Consistency check (`tools/skills-consistency.py --json --no-updates`):
  4 new, 14 accepted, 0 unseen. New: `pin_drift hengyangds--data-department-work
at v11.4.0 83dfcf850fe1, pinned v11.2.0 983a4a6950b6`, and three
  `evidence_expired` rows (claude_code, codex, hermes) recorded at
  669b2560867e, content now 849402cf0eb0.
- `skills-audit/` is 49 MB.

What happened in the span (this session unless marked):

- 12-30 10:00–10:25 「快进，然后清 skills-audit」: `origin/main` fast-forwarded
  3180889 → a6faf1a; retention pass `578340a` and archive `e764ea6`
  (`skills-audit/` 61 → 48 MB); `origin/dev` = `origin/main` = `e764ea6`.
- 12-30 12:13–14:10 「按照你的建议」: `.ethos/release.toml` declares
  `[release] mirror = "accepted_ff"` (`605e53b`, archive `d3c79b9`); local
  main follows dev at closeout; `origin/main` pushed `dev:main`.
- 12-30 14:20–15:00 「要求按照理想终态，上位本质地处理，全面干净彻底」:
  `[protected_refs] branches = ["main", "dev"]` (`de9c029`, archive
  `7963eb6`); `records/2026-12-30-branch-end-state.md`; one publish receipt
  for dev and main. Another session added `release-policy-config` (`e1edca6`,
  archive `f015ae6`) at 15:08–15:12: LICENSE, dynamic version from `VERSION`,
  `tags = ["v*"]`, attestation formats.
- 12-30 15:05–15:12 「notes 和 dmgr 的 main 也一起同步」: remote main of
  agentic-workstation-notes (`98c5d03`) and dmgr (`afb13135f`) caught up to
  dev with one receipt each.
- 12-30 16:00–16:25 「全仓检查 main 同步情况」: read-only survey of 24
  repositories; fixed 4 (guidelines `bada581`, `ethos-film` `2b82241`,
  toolchain-management `81dff55`, architecture-publisher `2944cb4`);
  identified the recruitment fork and 3 repositories with local main behind.
- 12-30 16:43–18:35 「按重建处理」「推进理想终态」「本地跟上远端」:
  architecture-publisher (`5fc7d35`, archive `5dc7749c`), toolchain-management
  (`6797d16`, archive `22d002f`) and local-models (`eeeabb0`, archive
  `2569912`) declared the mirror and protected refs; alphasim-dmgr-portfolio
  main fast-forwarded to `132b8f5`; the recruitment rebuild was refused by
  the ETHOS peer-identity guard (literals in the rebuilt history).
- 12-30 21:33–23:05 「脱敏重写 recruitment 的历史」「同意历史改写」「绕过并强推」:
  of 405 rebuilt commits, 345 were rewritten (11 blobs, 7 lines in 5
  commits), re-signed through `ethos lane repair-signature` (attestation
  `eb885cad…`), proven (ticket 27329, attestation `d597ed1f…`), and pushed
  to GitHub and GitLab dev and main at `1c2a25bc`, with the pre-push hook
  bypassed and the GitLab protection temporarily opened and restored.
- 12-30 23:05–23:57 「做现在能做的」: GitHub CI failed on `1c2a25bc` with
  `docs_metadata_invalid:docs/_meta/taxonomy.toml:retained_origin`; the
  retained origin was changed from `15a3906a` (pre-redaction) to the
  rewritten counterpart `439982a6` (same tree `acb353a7`, same ledger blob
  `40842f92`); Change `retained-origin-after-redaction`; tickets 77914
  (`ddae07c8`) and 38463 (`4d9223e9`, archive) pass/proven; published
  `4d9223e9`; lane retired. GitHub runs success; GitLab main `peer-identity`
  success.
- After this session stopped (23:57), the 数据部门招聘 session landed 4
  commits on `4d9223e9` (`8a1be665`, `5b3950ff`, `fdf9a347`, `907b1f6c`) and
  published: both remotes at `907b1f6c`, GitHub runs success, GitLab
  pipelines 27984 (dev) and 28005 (main) success.
- 12-30 23:38 the guidelines repository released v11.4.0 (`83dfcf85`); at
  12-31 00:57 the library copy of `hengyangds--data-department-work` was
  updated to v11.4.0 (`source_ref` …/tree/v11.4.0/…), while the pin in
  `governance/intent.toml` stays v11.2.0 (`983a4a69`).

## 2. What worked

- Declaring the release mirror and protected refs in `.ethos/release.toml`
  made the branch end state native: local main follows dev at closeout, one
  publish receipt carries dev and main, and the three layers (GitHub ruleset,
  ETHOS role policy plus declarations, publish receipt) are recorded in
  `records/2026-12-30-branch-end-state.md`.
- The no-new-commit closeout (expect-head = candidate-head = dev) aligned
  local main right after the declaration landed, verified on four
  repositories.
- The full-repository survey named the repositories with gaps instead of
  assuming; four were fixed in one pass and three were flagged for their own
  sessions.
- ETHOS `lane repair-signature` accepted a 345-commit corrections file,
  re-signed through its admitted plan, and moved the refs itself; the proof
  on the repaired head passed 10 gates.
- The CI failure had one cause and one fix: a retained-document origin is a
  commit hash in tracked metadata, and after a rewrite it must name the
  rewritten commit with the same tree and blob. Found from the CI gap code,
  confirmed by the format domain (3 checks, 0 failed).

## 3. Failures and repeated work, by root cause

| What went wrong                                                                                                                                                 | Root cause                                                                                                                                                        | Correction                                                                                 |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| ETHOS rebuild path refused the recruitment repository                                                                                                           | A rebuild record needs an id tie (`CI_PROJECT_ID=<digits>`) that the history does not contain; publish admits only a fast-forward or a signature-only replacement | One-time bypass for this repository on the owner's word; no general change                 |
| GitHub CI failed after the rewrite                                                                                                                              | `taxonomy.toml` retained origin pointed at a pre-redaction commit                                                                                                 | Pointed at the rewritten counterpart; landed as `4d9223e9`                                 |
| One extra proof ticket                                                                                                                                          | The content change was proved before `archive-change`, so the archive commit needed its own proof                                                                 | Archive first, then prove once                                                             |
| GitLab `peer-identity` failed twice on dev (pipelines 27964, 27976)                                                                                             | The runner downloads mise tools at about 20 kB/s and the job hits the 20-minute limit before the check runs                                                       | None in the repository; main's job passed (871.8 s) and later pipelines 27984/28005 passed |
| `ddwg` pin drift (new today)                                                                                                                                    | The library copy was updated to v11.4.0 at 00:57 without moving the pin or rerunning L2                                                                           | Move the pin to v11.4.0 and rerun 3 L2 rows (§8)                                           |
| Remote main behind dev in agentic-workstation-notes (4463002 vs 98c5d03, 7 commits), `ethos-film` (1ade9db vs 5132106, 3), local-models (509185d vs 2569912, 3) | Later landings published dev only; remote main follows only when a publish receipt names both refs                                                                | Their sessions publish both refs, or the survey reports it                                 |

## 4. Decisions taken under delegation

- 「按照你的建议」 was treated as approval of the `accepted_ff` mirror
  declaration.
- Dual-ref publish receipts for dev and main in agent-skills, notes, dmgr and
  the four repositories fixed in the survey.
- Recruitment: the replacement wording; a one-time bypass of the pre-push
  hook and temporary GitLab `allow_force_push`, restored after the push (read
  back false); the one changed line in each of two archived design documents.

## 5. Ranked risks

1. `ddwg` pin drift: 3 L2 rows are expired until the pin moves to v11.4.0
   and the rows are rerun; the daily check reports 4 new findings.
2. Remote main drift recurs in repositories whose landings publish dev only.
3. Pre-redaction objects remain on GitHub and GitLab (unreachable, not
   purged); the old literals still exist there.
4. In the recruitment repository two proven Changes wait unlanded
   (`validity-trial-q02-q06` `61de7065`, `validity-trial-agentic-paradigm`
   `4bc2438f`) and the branch `retained/one-repository-prelane` remains; they
   belong to that repository's session.
5. GitLab CI runner slowness makes GitLab pipelines unreliable.
6. 6 pending ledger rows (3 `style-sampling` need a HeyGen sign-in; 3 hit
   sandbox limits); 18 candidates due 2027-01-17.
7. `skills-audit/` grows again (49 MB) with each update round.

## 6. Open for the owner

- Whether to move the `ddwg` pin to v11.4.0 and rerun its 3 L2 rows now
  (recommended; the same change as the 12-29 v11.2.0 update).
- The recruitment trial-record decision belongs to that repository's session.

## 7. Unproved

- Whether the forges purge the old unreachable objects.
- Natural triggering for the skill-named rows (carried).
- Whether GitLab CI stays reliable.

## 8. Plan

1. `ddwg` pin v11.2.0 → v11.4.0 (`83dfcf85`) in `governance/intent.toml`,
   rerun its 3 L2 rows on content `849402cf0eb0`, and rebind them in
   `evals/evidence.json`.
2. Keep dual-ref publish (dev and main) for every landing in agent-skills;
   tell the notes, `ethos-film` and local-models sessions that their remote
   main is behind dev.
3. Recruitment: that session lands the two proven Changes after
   `refresh-base`, then decides the trial record.
4. Ongoing: after each external update round run the consistency check,
   rerun the L2 rows of changed packages under the 2026-12-29 rule and
   rebind them; after an ETHOS release move the pins; on 2027-01-17 review
   the 18 candidates.
