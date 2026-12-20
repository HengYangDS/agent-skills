# 2026-12-20: daily deep retrospective

Covers 2026-12-20 09:1x (after `records/2026-12-19-retrospective.md`) to
2026-12-21 00:2x CST, when this was written. Every state below was read again
at writing time; evidence is cited by commit or record.

## Outcome against the owner's goal

The goal set on 2026-12-17 is one declaration per capability (source,
harnesses, revision, why kept), materialised natively on each harness,
reconciled daily, and each deployed pair shown to work by a real task. At
writing (read 00:15):

- Intent covers 206 packages, all 206 conform, with 30 dated exceptions and
  40 tag pins; missing, unexpected and unmanaged pairs are 0
  (`tools/intent.py --evaluate --check`).
- The evidence ledger holds 569 rows: 563 `passed`, 6 `pending`, 0 `failed`
  (read 00:15). The two `failed` rows of the last retrospective were both
  retried on hermes: `creative-ideation` passed at 14:27–14:53
  (`records/2026-12-20-hermes-retry.md`), and `slideshow` failed there and
  then passed at 23:08–23:47 once hermes ran with `--max-turns 200`
  (`records/2026-12-20-backlog-closeout.md`).
- The six `pending` rows each name the host condition that blocks them:
  `style-sampling` on three harnesses (a HeyGen sign-in; a device code
  issued on 12-20 at the owner's request expired at 00:07:59 on 12-21),
  `constraint-driven-development` on hermes (its approval guard, kept
  pending by the owner), `git-workflow-and-versioning` on codex (the
  workspace-write sandbox denies writes to `.git`) and `screenshot` on codex
  (the sandbox blocks screen capture; kept pending by the owner).
- 53 of the 563 passed rows passed only once the skill was named, as on
  12-19; `hyperframes` and `pdf` on hermes still do not select the skill on
  the plain request.
- The library now holds one source per package, all from git or local:
  216 `git` and 9 `local`, none on `skillssh` (recorded at 17:32 in
  `records/2026-12-20-rust-anything.md`, not re-read at writing time).
  `rust-anything` and the two HyperFrames skills are pinned to tags that
  match their installed CLI (`v6.3.0`, `v0.10.49`); `cli-anything` is back
  to one Manager entry from the official repository, with 19 reference files
  added from upstream.
- About 40 real-task runs were made today across the updates and retries,
  each recorded in its dated record; the evidence is under `skills-audit/`
  in the repository, moved there at the owner's choice (`36ea2a0`).

## What worked

- The `Case checks` rule from 12-19 was applied the first time it was
  needed: the `pdf` plain run's 800-byte floor rejected a valid 772-byte
  invoice, the floor was lowered to 400 bytes for the case with its reason
  in `judge_changes`, the run rejudged, and the named rerun passed.
- The turn-cap diagnosis came from hermes's own session message ("maximum
  number of tool-calling iterations allowed") and its `agent.max_turns`
  setting, not from guesses about the provider. One run with the raised
  limit passed.
- The `skills update` behaviour for `cli-anything`'s 19 added files was
  tested on an isolated copy of the library and database under a temporary
  `HOME`; the real library was not touched.
- Every source change (17 `skillssh` packages, two pins) was dry-run first,
  and content hashes were compared before and after; the 15 re-pointed
  packages kept their hashes.
- Each L2 archive took the runner, cases, results, logs and work folders as
  they were, with `node_modules/` and nested `.git` folders left out as
  `evals/README.md` requires.

## Failures and repeated work, traced to their cause

1. `slideshow` on hermes failed three runs before the cause was seen. The
   runs ended with exit 2 and no `out.md`; the 14:27 retry record named the
   turn cap, and the 22:5x run passed by raising it. Cause: the runner used
   hermes's top-level `-z` form, which has no turn option, and the earlier
   notes treated the exit as a provider or timeout problem. Correction: the
   runner's `hermes-turns` subcommand runs the `chat` form with
   `--max-turns 200`; the archive holds it.
2. `git-workflow-and-versioning` on codex was reported blocked by signing on
   12-19; the 12-20 rerun with a signing-free fixture showed a second block:
   the workspace-write sandbox denies writes to the workspace `.git`
   directory. The first block hid the second because the pending note was
   written from the first error only. Correction: the fixture now sets
   repo-local `user.name`, `user.email` and `commit.gpgsign false`, and the
   row's note names both blocks. Before a row is closed as host-blocked,
   the blocking step should be reproduced inside the harness's own sandbox
   with the fixture as it will run.
3. "Official source" was misread for `cli-anything`. I offered the Claude
   Code plugin marketplace and the upstream per-harness installers as
   "official channels"; the owner corrected that official means the
   official git repository, held once in the Manager library and deployed
   to each agent. The three installs were undone at about 19:30 and the
   library entry restored. Cause: the wording conflated a publisher's
   install channel with a source. Correction: a source proposal names the
   git repository URL and says the Manager library is the single holder.
4. The Skills Manager app updated packages without the 24-hour age, twice
   today (10:34 and 13:00; 17:00), invalidating 21 ledger rows that then
   ran again. This repeats item 5 of the 12-18 and 12-19 retrospectives; the
   age binds this session's updates only. It stays an open risk for the
   owner.
5. Hermes still does not select `hyperframes` or `pdf` on the plain request
   (plain failed, named passed, on each content). Each row records it in
   its note; this is the same finding as 12-19, not a new cause.
6. The HeyGen device code expired unused at 00:07:59. Cause: a device code
   lives about ten minutes and was issued before the owner was at the
   sign-in page; the message did not say when it would expire. Correction:
   state the expiry in the message, issue the code only when the owner is
   ready, or let the owner run `npx hyperframes auth login` in their own
   terminal.
7. Two codex attempts for `rust-anything` exited in 6–7 s with `429 Too
Many Requests`; the third attempt after three minutes passed. The runner
   counts a provider 429 as a failed run. Not yet corrected: wait and retry
   once on 429 before judging.

## Decisions taken under delegation

- Moved the L2 evidence into `skills-audit/` in the repository (owner's
  choice); left out `node_modules/`, backups and rollback archives, and
  nested `.git` folders, as `records/2026-12-20-evidence-in-repo.md` lists.
- Removed the unmanaged `~/.codex/skills/playwright` folder on the owner's
  decision; who wrote it at 15:50:31 is unknown.
- Re-pointed `rust-anything` and 15 other `skillssh` packages to their
  official git repositories; `hyperframes-cli` stayed on `skillssh` until
  it was updated, then was re-pointed.
- Pinned `rust-anything` to `v6.3.0` and `hyperframes`, `hyperframes-cli`
  to `v0.10.49` with `set-source --force`, at the owner's instruction.
- Restored `cli-anything` to one Manager entry from the official repository
  and had its 19 missing reference files added byte-identical from upstream.

## Ranked risks

1. The Manager app's own updates bypass the 24-hour age and can reopen
   passed rows at any launch; 21 rows were rerun today because of it.
   Owner: the owner (an executor decision is open since 12-18).
2. Natural triggering is unproved for 53 passed rows; the rows pass with the
   skill named and say so. Owner: this session.
3. Checks are content patterns: they prove the deliverable exists and covers
   the requested points, not that it is right. Owner: this session.
4. 6 pending rows wait on host conditions (HeyGen sign-in, Hermes approval
   guard, codex sandbox for `.git` writes and screen capture). Owner: this
   session, when a condition changes.
5. `hyperframes` and `hyperframes-cli` are pinned to `v0.10.49` to match the
   installed CLI; upstream `v0.10.56` is past the release age from 12-21
   14:39 CST, so a check may report them again, and moving them would break
   the CLI match until the toolchain session upgrades the CLI. Owner: this
   session.
6. 18 candidates stay open (`by` 2027-01-17); 40 tag pins report daily
   `pin_drift`. Owner: this session.

## Open for the owner

- A HeyGen sign-in (`npx hyperframes auth login`) would let `style-sampling`
  run on the three harnesses.
- Whether the Manager app's updates should follow the 24-hour age or an
  executor decision (open since 12-18).

## Unproved

- That `hyperframes check` passes on the `slideshow` `index.html`; only the
  accept check ran.
- That a HeyGen sign-in would let `style-sampling` pass on the three
  harnesses.
- That codex's workspace-write sandbox has a supported setting for `.git`
  writes or screen capture; none was found.
- Whether the held-back update for `cli-anything` resolves once upstream
  changes the subpath; only an isolated copy was tested.
- Who wrote the unmanaged codex `playwright` folder.

## Next strategy

1. When the owner has signed in to HeyGen, rerun `style-sampling` on the
   three harnesses with the same case.
2. When the toolchain session upgrades the `hyperframes` CLI, move the two
   pinned skills to the matching tag and rerun their six rows; until then
   keep them on `v0.10.49`.
3. Rerun any row the app's next update reopens; treat a codex 429 exit as a
   retry after a short wait, not a failure.
4. Touch the other pending rows only when a host condition changes.
