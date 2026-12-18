# 2026-12-18: daily deep retrospective

Covers 2026-12-17 evening (after `records/2026-12-17-retrospective.md`) to
2026-12-19 04:3x CST, when this was written. Every state below was read again
at writing time; evidence is cited by commit or record.

## Outcome against the owner's goal

The goal set on 2026-12-17 is one declaration per capability (source,
harnesses, revision, why kept), materialised natively on each harness and
reconciled daily. At writing:

- Intent is evaluated, not only recorded: `tools/intent.py --evaluate` reads
  97 library packages with a lineage scope, all 97 conform, with 14 dated
  exceptions; the daily check `tools/skills-consistency.py` reports any
  divergence as an `intent` finding (`63866ae`). Read 04:31 CST: new 0,
  accepted 8.
- Managed harnesses are three (claude_code, codex, hermes); opencode was
  withdrawn by the owner (`decisions/2026-12-18-withdraw-opencode.md`).
- Pins: 40 tag pins with daily `pin_drift`; evidence ledger 504 rows, all
  `pending`; licences 205/205; lineage minimal schema on every record.
- Executor: Skills Manager v1.46.0 failed the six-requirement gate, and the
  time-boxed Magpie 0.1.5560 trial failed it too; Skills Manager stays the
  executor (`records/2026-12-18-tool-acceptance-gate.md`).

Not reached: no deployed pair has passed a real task (all 504 rows are
`pending`, 107 of them due 2026-12-24); 110 library packages still have no
lineage scope and are not evaluated; 18 candidates are open in the ledger
(17 of them library packages the intent check skips).

## What worked

- Independent review after each code change found real defects every time
  (stage 3: eight; intent evaluator: two; the `--check` change: the test gap)
  and each was answered in code and tests the same day.
- Reading the installed library copy, not a source-repository copy, turned
  14 apparent mis-deployments into lineage corrections instead of undeploys.
- Each deploy batch was dry-run, then executed, then each link resolved and
  the native lists (Codex prompt, `hermes skills list`) were read back.

## Failures and repeated work, traced to their cause

1. Scope judged twice by two rules. The 12-15 per-package review used a broad
   rule (publisher repository, `metadata.hermes`, any Claude-only token); the
   12-17 backfill used a narrow one (Hermes tool calls) and read the
   `personal-agent-skills/skills/` copy rather than the installed one. They
   disagreed on 51 packages, 17 of them evaluated, and the day spent two
   rounds reconciling them. Cause: the rule lived in notes, not in the
   standard. Correction landed in `STANDARD.md` (scope is judged on the
   installed library copy; a non-managed product's metadata does not bind),
   commit `ce381ef`.
2. Exceptions reconstructed after the fact. 56 missing pairs had no recorded
   reason because decisions on 12-14 to 12-16 were written as actions
   (「撤」「部署」) in the handover, not as intent. Cause: intent had no
   exception vocabulary for "another owner already supplies it", so those
   decisions had nowhere to go. Correction: the `elsewhere` kind in
   `tools/intent.py` and `intent.toml`; an exception is now written with the
   decision.
3. The evaluator could not gate. `--evaluate` exited 0 whatever it found,
   and the daily audit did not run it. Correction: `--check`, and the
   `intent` finding in the daily check (`63866ae`), so a divergence shows up
   in the existing daily report without a new scheduled task.
4. Records of the same package diverged. Lineage `publisher_url` for 12
   openclaw-source packages still named NousResearch/hermes-agent three days
   after the source moved. Cause: `set-source` changed the Manager record
   and nobody owned updating lineage in the same batch. Corrected
   (`personal-agent-skills` `f117a091`, blob-id equality checked first). The
   rule that both move in one batch is already in `personal-agent-skills`
   `AGENTS.md`; the instance was missed, not the rule.
5. An unattended update slipped in. The Manager app updated
   `answer-me-with-html` at 2026-12-18 21:59 (audit_log 6285) while
   `auto_update_check_interval` is off; the daily check caught it as
   `evidence_expired`. This is gate requirement 6 (hidden writes) observed
   again; it stays an open tool risk, not a fixable instance here.

Earlier retrospectives: item 1 repeats the 12-17 finding "one fact is
written in several places"; item 5 repeats the 12-17 auto-update
observation. Both are now caught by a check rather than by reading.

## Decisions taken under delegation (2026-12-18/19)

- 14 exceptions in `intent.toml`, three of them new `elsewhere` entries on
  claude_code (code-review-and-quality, code-simplification,
  using-agent-skills), on the evidence of the enabled Claude plugins.
- `migrate-to-codex` bound to codex in lineage.
- 50 deployment pairs added (claude_code 37, codex 2, hermes 11), each
  dry-run first; undo is `skills undeploy --agent <harness> <names>`.
- Ledger rows rebound for `answer-me-with-html` (pending rows only).

## Ranked risks

1. No real task on any pair: a deployed skill may not work on a harness
   (for example `browser-testing-with-devtools` has no chrome-devtools MCP
   on this host). Owner: this session; first L2 batch is due 2026-12-24.
2. The Manager app writes without a user command (auto-update, backups).
   Owner: this session watches through the daily check; no executor switch.
3. 110 packages without a lineage scope are invisible to the intent check.
4. Claude Code has no native skill list; its 37 new links are checked only
   as links.

## Open for the owner

Nothing waits on the owner today. Items that will need the owner later:
the 18 open candidates (`by` 2027-01-17) and any executor decision.

## Unproved

- Natural triggering and task quality of the 50 new pairs.
- Whether the Manager app repeats the unattended update on the next launch.
- The addyosmani overlap on Claude Code was judged from plugin inventory and
  bodies, not from trigger measurement.

## Next strategy

1. Run the L2 batch on the 107 rows due 2026-12-24, starting with the
   packages new to a harness today, and record outcomes in
   `evals/evidence.json`.
2. Give the 110 unscoped packages a scope from their installed copy under
   the `STANDARD.md` rule, so the intent check covers the whole library.
3. Keep exceptions written at decision time; the daily `intent` finding is
   the backstop.
