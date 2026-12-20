# Project decision knowledge base

## Recommendation

Keep each project's decisions in that project's own Git repository, in
`docs/decisions/`, as numbered Markdown records. Retrieve them with the
existing tools: the directory index, `rg`, `yq`/`awk` on front matter, and
`git`. Do not add a database, graph store, or second index.

This is already the fleet's working form: `aigw-cli` has 15 records,
`di-effect` 60, `ethos` 41, and the other governed repositories have their
own. The form and its checks are written once in
`ethos/docs/governance/docs-registry.md` (section "Decision records") and
in `ethos/docs/decisions/dr-0031-decision-record-form.md`. Use it rather
than inventing another layout.

## Where decisions live

| Kind of knowledge | Owner | Not here |
|---|---|---|
| Why a durable choice was made, what was rejected, when to revisit | `docs/decisions/dr-NNNN-<topic>.md` in the project's repo | specs, task lists, status pages |
| Current behavior and contract | The code, OpenSpec spec, or config that `relations.current_owner` names | the decision record |
| A proposal not yet accepted | OpenSpec change | `docs/decisions/` (records enter the tree decided) |
| What was said in a session | Harness transcripts (Claude session search, `rg -z` over Codex sessions) | decision records |
| Running/installed state now | Native app or CLI | any stored note |

Record form, as already declared in `docs-registry.md`:

- File `docs/decisions/dr-NNNN-<topic>.md`; `NNNN` is the highest number in
  the directory plus one, never reused. A superseded record stays in place
  and gets `decision_status: superseded`, `superseded_by`, and a banner.
  (`aigw-cli/docs/decisions/README.md` still says a fully superseded
  record is removed; that conflicts with this form and should be aligned
  in that repository.)
- Front matter: `subject`, `role: decision`, `state: canonical`,
  `decision_id: DR-NNNN`, `decision_status` (`accepted`, `superseded`,
  `deprecated`, `rejected`), `date`, `relations` with `current_owner`
  (required) and, where they apply, `supersedes`, `superseded_by`,
  `updates`, `updated_by`.
- Body: title `# DR-NNNN: Title`, then five sections in order: Context;
  Decision; Alternatives Rejected; Consequences and Boundary; Evidence and
  Revisit (names who decided, by role).
- `docs/decisions/README.md` is the one index: a table with one row per
  number (title linked, status, date) and a legend line. A removed record
  keeps its row and points to `git` at the commit that held it (as ETHOS
  DR-0001..0008 do).

## How to retrieve

Search one repository root at a time; never run `rg` over `$HOME` or a
directory that holds many repositories.

- List a project's decisions: read `docs/decisions/README.md`.
- Find by topic: `rg -i '<phrase>' <repo>/docs/decisions --glob 'dr-*.md'`.
- Filter by state or owner: read the front matter, one file at a time with
  `yq --front-matter=extract`, or with `awk` between the `---` lines:
  `awk 'NR==1&&/^---$/{fm=1;next} fm&&/^---$/{exit} fm&&/^(decision_id|decision_status|date):/' <file>`.
  (Passing several files to `yq --front-matter=extract` failed on a
  superseded record; one file at a time worked.)
- Follow `relations.current_owner` to the spec or code that governs now; a
  record states why, not what is true today. A `superseded_by` chain ends
  at the record in force.
- Removed records: `git -C <repo> show <commit>:<path>` using the commit in
  the index row.
- History of a record: `git -C <repo> log -- <path>`.

Checked on 2026-12-19 against `ethos`: 27 accepted and 13 superseded
records found with `rg -l '^decision_status: ...'`; `rg -i 'source budget'`
returned 12 files, which the front-matter status then narrows to the one
in force.

## What not to add, and why

- Semantica's graph holds document versions but its file was last written
  2026-11-03 (7,475 nodes) and its `query_graph` matches one contiguous
  substring; it is a stale copy, not the owner of a decision. Read the
  repository file.
- Hindsight and session logs record what was said; they can find where a
  decision was discussed, not replace the record.
- A new index or service would duplicate the per-repo `README.md` and
  drift from it.

## When a decision is made

Write the record in the same change that lands the decision (or when its
OpenSpec change closes), with `current_owner` pointing at the spec or code
that now carries the behavior. If a later decision replaces part of an old
one, write a new record with `updates` (or `supersedes`) and add the
reverse field plus banner to the old one; do not edit its Decision text.
