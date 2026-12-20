# Where project decisions live, and how to find them

## Recommendation

Keep one authoritative home for each decision, in the carrier its project
already owns, and add nothing new: no database, service, index, watcher or
sync job. Retrieval is a routing rule over the owners that already exist.

| Kind of decision | Authoritative owner | Evidence of record |
| --- | --- | --- |
| Durable design decision of one repository (choice among alternatives, consequences, revisit condition) | The repository's decision records: `docs/decisions/dr-NNNN-*.md` with `docs/decisions/README.md` as the index. Present in ETHOS-governed repositories (ethos, aigw-cli, di-effect); a repository without a register keeps the decision in its design/architecture doc until it needs a register | Git history, the record file and its `decision_status` (`accepted`, `superseded`) |
| Decision bounded to one change (why this delta was built this way) | The ETHOS OpenSpec change (`openspec/changes/<name>/design.md`, `proposal.md`) while it is open; once it closes, only the rationale that outlives the change is written into a decision record | Change archive and commit |
| Cross-repository or host-level decision made by the owner (a convention, a tool retired, a host policy) | The owner's standing record: `owner-words.md` in `~/projects/agentic-workstation-notes` (`D-n` items, with the owner's verbatim words and time, state and carrier), and the in-force rule text in `rules/AGENTS.md` when it changes how every agent works | Verbatim words + the placed rule |
| What was actually said, by whom, when | Original harness transcripts: Claude Code's native session search, or bounded `rg -z` over `~/.codex/sessions` and `~/.codex/archived_sessions` | Original speaker and date; evidence, not authority |
| Proposal, option analysis, open question | The forge issue or the draft Change. Not a decision yet and must not be filed as one | The open issue / change |

Rules that keep the source single:

- A decision is written where it takes effect, not copied around. A repo
  decision stays in the repo; DO NOT mirror it into a personal knowledge tool,
  because that creates a second version that goes stale without notice.
- Record the decision, its reason, alternatives rejected, scope, date and the
  deciding role. Verbatim words, clock times, session names and run evidence
  stay in the transcript or `owner-words.md`, not in the record.
- Supersede by linking: a newer record marks the old `superseded`, the old body
  is not silently rewritten. A replaced decision remains findable as history.
- A host decision that changes every agent's behaviour lands in the shared
  rules text and is tracked by its `D-n` item; it is not repeated per repository.

## How to retrieve

Pick the route by what the question is, in this order:

1. **Known repository, known topic.** Read the decision index in that repository
   (`docs/decisions/README.md`, or the OpenSpec archive for a closed change):
   it is a table of record, status and date; then open the linked file. Git is
   the index; `rg -n "<term>" docs/decisions` over that one repo root is the
   search. No knowledge service is involved.
2. **Don't know which repository holds it.** Use Semantica on the existing
   shared MCPorter route (`semantica.query_graph`, `mode=search`) with one short
   contiguous substring: an identifier such as `DR-0017` or a short English
   phrase that would appear in the title. The query is a literal substring
   match, not keywords and not a question — start with one term and broaden
   only after a zero-hit. Then read the hit with `mode=node` and check that the
   source file's current bytes still hash to the recorded `sha256`: a mismatch
   means the stored copy is a historical version, so answer about that dated
   version or read the current file. Use `mode=neighbors` only for recorded
   relationships. Semantica covers what was ingested at the last reviewed
   refresh, so a miss means "not in that scope", not "never decided".
3. **"Who decided this, and what did they say?"** Search the original
   transcripts with the exact identifier or phrase (Claude Code native session
   search; bounded `rg -z` over the Codex session roots), and read the speaker
   and date. For host-level decisions the same words are already in the
   `D-n` item of `owner-words.md`, which is the faster route.
4. **A synthesized recollection.** Hindsight may recall a summary of a
   decision; treat it as a pointer and confirm against the record, the
   `D-n` item or the transcript it cites. Memory is a dated record of what was
   said, not current authority.
5. **Is it still true now?** Read the live owner — the git file, the
   configuration, the running tool — not any knowledge entry. A decision
   record says what was chosen and why; it does not assert current state.

## What not to build

- No decision database, indexing service, collector or control plane. The
  Semantica file watcher was retired on 2026-09-17 and Episodic Memory on
  2026-10-16; neither is to be rebuilt. Semantica is refreshed only by the
  existing reviewed document-ingestion step when a project's docs change.
- No second index over repositories: GitHub/GitLab and each repo's own index
  own code, changes and delivery; a personal knowledge tool does not copy that
  authority.
- No automatic capture of every conversation into a decision log. Most
  conversation is not a decision.

## Gaps and the smallest next step

- Repositories without `docs/decisions` (for example alphasim) have no
  decision register yet. Their design docs are the carrier until a rationale
  outlives its change; add a register only when the first such record is
  actually written. Nothing to build now.
- Semantica retrieval is literal, so findability comes from the records
  themselves: a stable identifier in the title (`DR-NNNN`) and a plain
  descriptive title. This already matches the existing record form.
- When a repository's `docs/decisions` is next refreshed into Semantica,
  ingest the index file with the records so a search hit leads to the status
  and date. This is a line in the existing ingestion batch, not new code.

## Verified basis (2026-12-19)

- `~/projects/ethos/docs/decisions/README.md` and the record form in
  `~/projects/ethos/docs/governance/docs-registry.md` (Decision records
  section); `~/projects/aigw-cli/docs/decisions/README.md` requires Context,
  Decision, Alternatives Rejected, Consequences and Boundary, Evidence and
  Revisit; a sample record carries `decision_status: accepted`.
- `~/projects/agentic-workstation-notes/owner-words.md` holds the `D-n`
  decisions (for example D-155) with verbatim words and state; the shared
  rules in `rules/AGENTS.md` carry the in-force text.
- One `semantica.query_graph` search (`"decision record"`, limit 5) through the
  documented MCPorter route returned version-hashed document hits, including
  the ETHOS docs index; the operator guide
  `~/Library/Application Support/Semantica/README.md` states the substring
  contract, the retired watcher and Episodic retirement, and that the graph is
  a dated snapshot requiring hash verification.
- Coverage limits: repos without a register were checked by listing
  `docs`; no Hindsight bank was queried for this recommendation.
