# 2026-12-17 to 2026-12-21: program retrospective and plan

Written 2026-12-21 10:09 CST, after the owner asked for a full review of the
whole context and a plan. Every state below was read again at writing time
(ledger, Manager database, `intent.toml`, checks at 10:04–10:09); evidence is
cited by record.

## 1. The goal and where it stands

The goal set on 2026-12-17 is one declaration per capability (source,
harnesses, revision, why kept), materialised natively on each harness,
reconciled daily, and each deployed pair shown to work by a real task. The
work went through four days:

- 12-17, stage 1 (`records/2026-12-17-stage1.md`): the standard and the
  consistency check moved into this repository; `intent.toml` and the
  evaluator; the Manager's managed agents reduced to the managed harnesses.
- 12-18, stages 2–3 (`records/2026-12-18-stage2.md`,
  `records/2026-12-18-stage3.md`, `records/2026-12-18-retrospective.md`): 40
  tag pins, the evidence ledger bound to the content hash, the roster, the
  intent evaluator with `--check`; opencode withdrawn; Skills Manager kept
  as the executor after the acceptance gate.
- 12-19 (`records/2026-12-19-retrospective.md`): the scope backfill put the
  whole library under intent evaluation; the symmetric fill deployed the
  missing pairs; three L2 batches took the ledger from 504 pending rows to
  558 passed, 6 pending, 2 failed; two codex refusals were withdrawn; the
  24-hour release-age decision.
- 12-20 (`records/2026-12-20-retrospective.md`): updates and reruns at new
  content; every `skillssh` source re-pointed to its official git
  repository; `rust-anything` pinned to `v6.3.0` and the two HyperFrames
  skills to `v0.10.49`; evidence moved into `skills-audit/`; the two failed
  rows settled (`creative-ideation` passed; `slideshow` passed once hermes
  ran with a raised turn limit).
- 12-21 (`records/2026-12-21-style-sampling.md`,
  `records/2026-12-21-update-check.md`): the HeyGen sign-in succeeded, but
  the account is on Free and the template pull is a Pro feature, so
  `style-sampling` stays pending; the case now requires the pulled template.

State at 10:09 CST 2026-12-21:

- Intent: 206 packages evaluated, 206 conform, 0 missing, 0 unexpected, 0
  unmanaged; 30 dated exceptions and 40 tag pins in `intent.toml`.
- Ledger: 569 rows, 563 `passed`, 6 `pending`, 0 `failed`. 53 passed rows
  passed only once the skill was named.
- Library: 225 packages, 216 `git` and 9 `local`, none on `skillssh`; 223
  `up_to_date`, 2 `update_available` (`cua-driver`, `media-use`), both
  inside the 24-hour release age.
- Pending rows, all blocked by a host condition: `style-sampling` on three
  harnesses (Free plan refuses the Pro template; the owner chose not to
  upgrade for now), `constraint-driven-development` on hermes (the
  protected-instruction approval guard; the owner chose to keep it pending),
  `git-workflow-and-versioning` on codex (the workspace-write sandbox denies
  writes to `.git`), `screenshot` on codex (the sandbox blocks screen
  capture; the owner chose the standard protocol).
- Checks at 10:04: consistency 「新问题 0，已接受 8」; the 103 unit tests
  pass; `intent.py --evaluate --check` exits 0.
- Archive: `skills-audit/` holds 128 entries, 181 MB.

## 2. What worked

- Binding evidence to the content hash made every content change force a
  real-task rerun; the updates of 12-20 produced about 40 reruns, and the
  rows passed or revealed a block again at the new content.
- Deciding "skill loaded" from each harness's own record (the Claude
  transcript's `Skill` call, codex's `exec --json` events, hermes's session
  `skill_view`) kept the pass definition honest; named passes are recorded
  as such and never as natural selection.
- Source changes were dry-run and hash-compared (the 15 re-pointed packages
  kept their hashes); `skills update` was tested on an isolated copy before
  the real library was relied on.
- Each change closed with the same three checks (consistency, unit tests,
  intent `--check`) and Prettier; each L2 archive held its runner and cases.
- Case-check corrections were made with a reason in `judge_changes` (the
  `pdf` byte floor on 12-20; the pulled-template requirement on 12-21).

## 3. Failures and repeated work, by root cause

1. The Manager app updates the library on its own, outside the 24-hour
   release age. Seen on 12-18 (one package), 12-20 (twice, 21 rows
   invalidated) and 12-21 (the two new `update_available` findings).
   Cause: the desktop app is the library's executor and does not apply this
   session's rule. Status: an open owner decision since 12-18; the rule
   binds this session's CLI updates only.
2. "Official source" was misread on 12-20 for `cli-anything`: I offered
   per-harness installers (the Claude plugin marketplace, the upstream
   `install.sh` scripts) as "official channels"; the owner corrected that
   official means the official git repository, held once in the Manager
   library and deployed to each harness. The three installs were undone
   within about 20 minutes. Correction: a source proposal names the git
   repository URL and the library as the single holder.
3. A blocked row's diagnosis stopped at the first error. On 12-19
   `git-workflow-and-versioning` on codex was recorded as blocked by
   commit signing; the 12-20 rerun with a signing-free fixture exposed the
   sandbox's denial of `.git` writes. Correction: reproduce the blocking
   step inside the harness's own sandbox with the fixture as it will run.
4. Hermes's turn cap was missed three times. `slideshow` failed three runs
   at hermes's `agent.max_turns` 100 before the session message was read
   and the runner was moved to the `chat` subcommand with `--max-turns`
   (12-20). It passed in one run. Correction landed in the runner
   (`hermes-turns`).
5. Checks were literal or incomplete. 30 check corrections on 12-19; the
   `pdf` floor on 12-20; and on 12-21 the HTML-only check passed a hand-built
   scaffold that departed from the skill's Free-plan instruction. The case
   now requires the pulled template under `templates/collage-explainer/`.
   Rule: a check states what the request asks the deliverable to contain,
   and a correction is recorded for every harness.
6. The HeyGen device code expired (12-20 23:56 to 12-21 00:07). Cause: a
   device code lives about ten minutes and was issued before the owner was
   at the page, without stating its expiry. Correction: state the expiry
   and issue the code when the owner is ready.
7. Two codex attempts exited in 6–7 s with `429 Too Many Requests` on 12-20
   (`rust-anything`); the retry three minutes later passed. The runner
   counts that exit as failed. Not yet corrected.
8. Hermes does not select `hyperframes` or `pdf` on the plain request (seen
   on 12-19 and on the 12-20 and 12-21 contents); those rows pass only with
   the skill named. This is the unproved natural-triggering gap, kept in the
   row notes.

## 4. Decisions taken under delegation

- 12-18: the executor gate (Skills Manager stays); `elsewhere` exceptions;
  the symmetric fill's first 50 pairs.
- 12-19: the scope backfill judged on the installed library copy; 64 more
  pairs; withdrawing two codex refusals with `acceptance_failed` exceptions;
  the 24-hour release-age rule; `hermes-local-maintenance` fixed in its own
  package.
- 12-20: evidence moved under `skills-audit/` (the owner chose the
  repository); removal of the unmanaged codex `playwright` folder (owner's
  decision); re-pointing 17 `skillssh` packages to their official git
  repositories (owner's principle); pins `rust-anything` to `v6.3.0` and the
  HyperFrames skills to `v0.10.49` (owner's instructions); `cli-anything`
  restored to one library entry from the official repository with 19
  upstream files added.
- 12-21: the `style-sampling` case requires the pulled template; the owner
  chose not to upgrade to Pro for now.

## 5. Ranked risks

1. The Manager app's own updates bypass the 24-hour age and reopen passed
   rows at any launch. Owner: the owner (an executor decision is open).
2. Natural triggering is unproved for 53 passed rows; two HyperFrames skills
   and `pdf` are known cases on hermes. Owner: this session.
3. Checks are content patterns; a passing check does not prove the
   deliverable is right, and an incomplete check can pass a run that
   departed from the skill (the 12-21 hermes scaffold). Owner: this session.
4. Six pending rows wait on host conditions; three need a Pro subscription
   the owner has declined for now. Owner: this session, when a condition
   changes.
5. `media-use` and `cua-driver` reach the 24-hour age on 12-22 at 04:14 and
   08:57 CST; each update reopens three rows for a rerun. Owner: this
   session.
6. `hyperframes` and `hyperframes-cli` are pinned to `v0.10.49` to match the
   installed CLI; upstream `v0.10.56` passes the age from 12-21 14:39 CST.
   Moving them without a CLI upgrade would break the match. Owner: this
   session, with the toolchain session.
7. `cli-anything`'s added 19 files make the Manager hold back an update
   while upstream stays at `34f51953`; a future upstream change to the
   subpath is untested beyond the isolated copy. Owner: this session.
8. The repository archive `skills-audit/` is 181 MB across 128 entries; it
   will keep growing with every rerun. No retention rule exists yet. Owner:
   this session.

## 6. Open for the owner

- Whether the Manager app's own updates should follow the 24-hour age or an
  executor decision (open since 12-18).
- A Pro subscription would let `style-sampling` run (declined for now).

## 7. Unproved

- Natural triggering for the 53 named passes and quality beyond the one
  task each row ran.
- Whether a Pro account unlocks the template pull and the task passes; that
  a pull creates `templates/collage-explainer/`.
- Whether the Manager app repeats its unattended updates on its next launch.
- That codex's workspace-write sandbox has a supported setting for `.git`
  writes or screen capture; none was found.
- Whether held-back updates resolve when upstream changes the subpath.

## 8. Plan

1. This session, on 2026-12-22 after 04:14 and 08:57 CST: update `media-use`
   and `cua-driver` once each passes the 24-hour age, rebind their three
   rows each to the new content hash, and rerun the real task; record it.
2. This session, when the toolchain session upgrades the `hyperframes` CLI:
   pin `hyperframes` and `hyperframes-cli` to the matching tag and rerun
   their six rows.
3. This session: make the L2 runner retry once after a short wait when codex
   exits with 429, instead of recording a failed run.
4. This session, when any daily check reports a new finding or the app
   updates a package: handle it the same day (update within the age rule,
   rerun the affected rows, keep the checks at 0 new).
5. This session, when the owner changes a host condition (Pro, sandbox
   policy, hermes approval): rerun the affected pending row with the same
   case.
6. Later, if the owner wants it: look at skill descriptions for the rows
   Hermes does not select on the plain request; it touches upstream packages
   and is not started without that request.
7. Later: decide an archive retention rule for `skills-audit/` work folders
   (keep results and logs, review large work outputs), at the next
   retrospective.
