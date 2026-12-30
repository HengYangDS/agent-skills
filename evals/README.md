# Evaluations

Evaluation definitions and results by package, harness and revision. L0 static
and fidelity checks run in `tools/`; L1 trigger and L2 real-task records join
when a package is admitted, first deployed to a harness, or its description
changes. L3 usage counts are read on demand from session logs and are never
scheduled or stored here.

## Evidence ledger

`evidence.json` (schema version 1) is the ledger the daily consistency check
reads. It is a derived snapshot: its rows list every deployed
package × harness pair in the Manager library, and its candidates list the
library packages that are not deployed.

- `rows[]`: `package` (Manager skill name), `harness` (one of `claude_code`,
  `codex`, `hermes`), `revision` (the Manager's `content_hash` of
  the package content the row was recorded for), `state` (`pending`, `passed`
  or `failed`), `since` (date the row was recorded or judged). Rows of the
  packages that were admitted, or joined the library, after the last review
  also carry `layer` (`L2`), and `due` (the date the review is due) until they
  are judged. A judged L2 row carries `evidence`, the run record or records in
  `skills-audit/` at the repository root; a `failed` row also carries
  `reason`, and a
  row that passed only once the skill was named carries `note`. A row whose
  run was blocked by host setup stays `pending` with `evidence` and a `note`
  naming the block.
- `candidates[]`: `package`, `by` (date by which a decision is due),
  `conclusion` (`null` while open, otherwise the decision), `note` (why the
  package is kept but not deployed).

`skills-audit/` is committed with the ledger. Before committing a new run
archive, remove `node_modules/` inside its `work/` folders and any `.git`
folder a task created there. `skills-audit/backups/` and
`skills-audit/rollback-*.tgz` stay out of Git.

Each batch folder keeps these while any ledger row or record cites it: its
`cases.json`, `results/`, `logs/` and per-run logs (`events.jsonl`, `err.txt`,
`last.txt`, `out.txt`, `usage.json`). The `runs/<package>/<harness>/work`
folders hold what the agents produced. A ledger row cites a batch through a
file in `results/` (no row cites a file under `work/`), so a batch that a
retrospective has reviewed may have its `work/` folders emptied, leaving the
logs. The single `skills-audit/l2_runner.py` runs every new batch with
`L2_BASE` set to the batch directory. The 96 per-batch scripts the older
batches used were deleted on 2026-12-26 under the owner's decision and stay in
git history; the batch folders keep the records named above. Applied on
2026-12-26: 779 `work`
folders in 27 batches were emptied, 160 MB in all (2,742 tracked files and 37
untracked ignored files). The batch created after the 2026-12-25
retrospective, `l2-20261225-evaluation-methodology`, keeps its `work/` folders
until a retrospective reviews it. See `records/2026-12-26-skills-audit-cleanup.md`. Applied again on 2026-12-30:
79 `work` folders in 8 batches were emptied (255 tracked files, 12.7 MB);
see `records/2026-12-30-skills-audit-cleanup.md`.

Evidence binds to content, not to `source_revision`: the Manager advances
`source_revision` on its checks and on repository commits even when this
package's bytes stay the same (a provenance-only commit, a sibling folder in
a monorepo), and those advances must not void an acceptance. `pending` is the
待验 state: the pair is deployed and no acceptance has been recorded for this
content hash yet. The daily check reports `evidence_missing`
for a deployed pair with no row and `evidence_expired` when a row's
`revision` no longer matches the library's `content_hash` (a content change
voids the old acceptance), and `candidate_overdue` for a candidate past its `by`
date with no conclusion.

## Layers

- **L0**: static and fidelity checks that run in `tools/` (consistency,
  intent). No per-package record.
- **L1**: trigger check at a decision point (admission, description change).
- **L2**: a real task with its outcome, at admission, first deployment to a
  harness, or an update. This is the layer `evidence.json` records.
- **L3**: usage snapshot, on demand only, diagnostic; not stored.

## Case checks

An L2 case is a fixture directory and a plain request, with an acceptance
check over the files the request asks for. A check names what the request
itself asks the deliverable to contain, and accepts the reasonable ways an
answer may state it: the terms the request uses, their equivalents in the
language the answer may be written in, and common number and heading forms.
A check that proved too literal for an output that met its request is
corrected for every harness and the reason is recorded in the case's
`judge_changes`; it is never loosened to accept an output that does not meet
the request.

From 2026-12-29 a case asserts completeness by content, never by size alone.
The protected outcome is a deliverable that holds what the request asks for;
`contains` (or `xml_contains` inside a zip) names that content, and where the
skill ships a validator for the deliverable, the case runs it through `runs`
(`{"argv": [...], "cwd": "work" | "skill"}`, `{work}` standing for the work
directory; exit 0 passes) and its verdict is the primary criterion.
`min_bytes` guards only the narrower outcome "not an empty or stub file": it
never stands as the sole completeness criterion, and it does not exceed the
smallest template the skill ships for that deliverable. A unit test in
`tools/test_l2_runner.py` checks both rules on every committed `cases.json`
in a batch dated 2026-12-29 or later; earlier batches stay as recorded.
