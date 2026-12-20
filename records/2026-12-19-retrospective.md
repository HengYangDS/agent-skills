# 2026-12-19: daily deep retrospective

Covers 2026-12-19 04:3x (after `records/2026-12-18-retrospective.md`) to
2026-12-20 09:1x CST, when this was written. Every state below was read again
at writing time; evidence is cited by commit or record.

## Outcome against the owner's goal

The goal set on 2026-12-17 is one declaration per capability (source,
harnesses, revision, why kept), materialised natively on each harness,
reconciled daily, and each deployed pair shown to work by a real task. At
writing:

- Intent now covers the whole library: `tools/intent.py --evaluate` reads
  206 packages (97 at the last retrospective), all 206 conform, with 30 dated
  exceptions (`intent.toml`, 40 tag pins). The scope backfill wrote 66 lineage
  records and extended 43 (`personal-agent-skills` `8468d61d`); the symmetric
  fill deployed 50 pairs on 12-18 and 64 more on 12-19. Two gaps the 12-18
  retrospective named are closed. Read 09:12: evaluated 206, conform 206,
  missing 0, unexpected 0.
- The evidence ledger holds 566 rows: 558 `passed`, 6 `pending`, 2 `failed`
  (read 09:11). At the last retrospective all 504 rows were `pending`. Three
  L2 batches ran on 12-19, every row with a case:
  - 171 rows, 11:51–13:24 (`records/2026-12-19-l2-acceptance.md`): 167
    passed (3 with the skill named), 3 failed, 1 pending. Follow-ups the
    same day: `hermes-local-maintenance` was fixed in its own package and
    passed on re-run at the new content; the two codex refusals were retried
    once, failed again, and withdrawn from codex on the owner's delegation;
    `screenshot` on hermes passed with the skill named after the owner granted
    Screen Recording; `screenshot` on codex returned to `pending` by the
    owner's decision.
  - 139 rows, 19:17–21:04 (`records/2026-12-19-l2-backlog.md`): 136 passed
    (17 with the skill named), 1 failed, 2 pending.
  - 257 rows, 23:06–01:14 (`records/2026-12-19-l2-cases.md`): 253 passed
    (32 with the skill named), 3 blocked pending, 1 failed.
- Six rows are `pending` because host setup blocks them: `style-sampling` on
  three harnesses (the skill's first gate is a HeyGen sign-in),
  `constraint-driven-development` on hermes (the approval guard blocks writing
  `AGENTS.md`), `git-workflow-and-versioning` on codex (the sandbox cannot
  sign commits), `screenshot` on codex (the sandbox blocks screen capture).
  Two rows are `failed`: `creative-ideation` and `slideshow` on hermes, where
  the skill loaded but the run wrote no `out.md` in two attempts each.
- 53 of the 558 passed rows passed only once the skill was named; natural
  selection is unproved for them and is said so in each row's `note`.
- `chrome-devtools-mcp` 1.17.0 was installed from homebrew/core by the
  supply-chain session and registered on the three harnesses
  (`records/2026-12-19-chrome-devtools-mcp.md`); no tool call has run
  through it yet.
- Library updates: the 12-19 09:38 audit's ten `update_available` findings
  were checked; 3 were updated and 7 wait for the 24-hour release age
  (`decisions/2026-12-19-update-release-age.md`). Read 09:16 on 12-20: eight
  packages report an update; four are past the age (archify, archify-pr,
  diagram-design, pdf) and four still wait (hyperframes, hyperframes-cli,
  planning-with-files, cua-driver, whose newest change is 12-19 23:22Z).

## What worked

- Reading each harness's own record for skill selection (the Claude
  subagent transcript's `Skill` call, codex's `exec --json` events for a
  read of the package's `SKILL.md`, Hermes's session for a `skill_view`)
  kept the pass definition honest: a named re-run is recorded as passed with
  a note and never as natural selection.
- Each code change was reviewed by a fresh agent that ran the tests itself;
  the audit-wiring review found four real points and the update-check review
  three, all answered in the next commit.
- The scope backfill judged scope on the installed library copy, as
  `STANDARD.md` rules; seven Manager names that differ from their library
  folder were kept under the Manager name with `library_folder`.
- Deployments were dry-run first, then read back through each harness's own
  catalog (codex prompt input, hermes skills list, this Claude session's list).

## Failures and repeated work, traced to their cause

1. Acceptance checks too literal, three times in one day. 6 checks were
   corrected in the 171-row batch, 15 in the 139-row batch and 9 in the
   257-row batch (30 in all): the output met the request, but the check
   matched one English word or one literal spelling. Each was recorded in
   the case's `judge_changes` and judged again, so no wrong row stands, but
   the same cause was met and corrected by hand three times. Cause: a check
   was written from the skill's own wording rather than from what the
   request asks the deliverable to contain, and the case schema said nothing
   about the forms an answer may take. Correction: the `Case checks` section
   in `evals/README.md` now states that a check accepts the reasonable ways
   an answer may state the requested points (equivalent terms in the
   language the answer may use, common number and heading forms) and that a
   literal check is corrected for every harness with its reason in
   `judge_changes`.
2. A Hermes result bound to another worker's session. The first runner took
   the newest one-shot session when it found no session id; every Hermes
   result was rebound by its first user message and judged again, and a
   check confirmed each is bound to its own session (`records/2026-12-19-l2-acceptance.md`). Cause: selection evidence was joined by time instead of
   by identity. The runner now reads the session whose first user message is
   the prompt.
3. The Hermes partial clone fetched 1.35 GB of blobs during a `git log -S`
   run and then stalled for about 20 minutes. Cause: the checkout is a
   blob:none partial clone and `git log -S` asks for blobs. Correction is in
   the skill that taught the command: `personal-agent-skills` `a3330eaa`
   tells readers to use `GIT_NO_LAZY_FETCH=1` for read-only checks; the
   rerun on hermes passed.
4. Two subagents started Python from `/tmp`, where a foreign
   `/private/tmp/types.py` shadows the standard library; to avoid it the runner now starts each command in its own work directory
   (`records/2026-12-19-l2-acceptance.md`).
5. An unattended Manager update remains possible (not observed today); the
   daily check still reports it as `evidence_expired`. This repeats item 5
   of the 12-18 retrospective; it is an open tool risk.

## Decisions taken under delegation

- Withdrew `agentic-actions-auditor` and `promptfoo-redteam-setup` from codex
  after the Codex model declined the task on the plain request, on the named
  rerun, and on the owner's "retry these two" (`decisions/2026-12-19-withdraw-codex-refusals.md`);
  two `acceptance_failed` exceptions in `intent.toml`; the two codex rows
  left the ledger. Undo: deploy them again and remove the exceptions.
- The 24-hour release age for library updates, read from the host's
  `minimum_release_age`, and the ledger rule after an update: a judged row
  returns to pending until a real task passes at the new content
  (`decisions/2026-12-19-update-release-age.md`).
- `hermes-local-maintenance` fixed in its own repository rather than worked
  around on the host; three harnesses re-run at the new content.
- `style-sampling` left pending on all three harnesses (HeyGen sign-in);
  `slideshow` on hermes left failed; neither was retried further.

## Ranked risks

1. Natural triggering is unproved for 53 of the 558 passed rows; the rows
   pass with the skill named and say so. Owner: this session.
2. Checks are content patterns: they prove the deliverable exists and covers
   the requested points, not that it is right. A sample of outputs was read;
   the `Case checks` rule is the only guard against a too-narrow or too-loose
   check. Owner: this session.
3. 6 pending and 2 failed rows wait on host conditions (HeyGen sign-in,
   Hermes approval guard, codex sandbox for signed commits and screen
   capture) or on a model that wrote no `out.md`; a change of host setup can
   reopen them. Owner: this session, when a condition changes.
4. Upstream updates void passed rows (sync rule 5). Four packages are past
   the release age now and four more by 12-21 07:22; each changed package
   needs a real task again at its new content. Owner: this session.
5. 18 candidates stay open (`by` 2027-01-17); 40 tag pins carry daily
   `pin_drift`. Owner: this session.
6. `chrome-devtools-mcp` is registered but has run no tool call on any
   harness; a new session is needed for Claude Code and Codex to pick it up.

## Open for the owner

Nothing waits on the owner today. Later: a HeyGen sign-in would let
`style-sampling` run; an executor decision would reopen the Manager's
unattended writes.

## Unproved

- Natural triggering for the 53 named passes and task quality beyond the one
  task each row ran.
- Whether the Manager app repeats an unattended update on its next launch.
- Whether chrome-devtools tools work through the registered server on each
  harness.
- Whether `creative-ideation` and `slideshow` on hermes ever write `out.md`
  with a longer limit; two attempts each did not.

## Next strategy

1. Update the four packages past the release age, rebind their ledger rows,
   and run each affected row's real task again at the new content; update
   the remaining four when they pass the age (12-20 12:51 to 12-21 07:22).
2. Keep the `Case checks` rule for every new case; record each correction in
   `judge_changes`.
3. Touch the 6 pending and 2 failed rows only when a host condition changes.
