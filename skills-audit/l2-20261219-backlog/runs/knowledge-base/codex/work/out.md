# Project decisions: write once, find by source

Keep the decision where the project already reviews and approves changes. Use Git and `rg` for everyday lookup. Use the existing shared Semantica connection to find related documents, not to decide which rule applies. A teammate with only the repository should still be able to find the answer.

## Where a decision lives

Use the project's existing decision log or the relevant specification's decision section. If neither exists, start with one tracked `docs/decisions.md` and link to it from the project README. This is a proposed fallback, not a path verified in a project checkout.

The change author records one entry per choice under a stable ID and a searchable subject. Include the scope, choice, reason, alternative and trade-off, deciding role, effective date, and a precise reference to the approval. Link to the affected specification, implementation and verification rather than copying them. Keep private conversations in their original tools; the shared record must explain the rationale without requiring access to a personal session.

A proposal becomes a decision only when the authorized reviewer approves it. If the rule changes, the new approved entry names the ID it supersedes and the scope and date of the change. Preserve the earlier entry. A later suggestion, an operator's report or a code change alone cannot replace approval.

## How to retrieve an answer

Start with the project, the question and the date or revision that matters. For example, to ask why the team chose a retry limit:

1. **What applied then or applies now?** From the project root, run `rg -n -F 'retry limit' docs/decisions.md` using the actual decision path. Search the returned ID across the project for amendments. Check the approval and effective scope. For a past release, read the record at that revision with `git show <revision>:<path>`.
2. **Who said what?** Follow the approval reference. For an original discussion, use Claude Code's native session search or `rg -z -l -F 'DEC-017' ~/.codex/sessions ~/.codex/archived_sessions` with the real ID and a date filter when known. Inspect only the relevant visible messages. Verify the speaker, timestamp and record range before attributing a decision.
3. **Which documents explain it?** In shared Semantica, call `query_graph` with `{"mode":"search","query":"retry limit","limit":5}`. Search matches one contiguous phrase, not a question or a list of keywords. Keep identifiers intact across languages. On a miss, broaden once to the project ID. Open the chosen result with `{"mode":"node","node_id":"<returned id>"}`. Read `node.metadata` for the source URI and hash. Use `neighbors` at depth 1 only for recorded links.
4. **Does it work that way?** Follow the existing code index to the definition, callers and tests at the relevant revision. Check the running application's own settings or behavior for a live claim. Report any gap between policy and practice separately.

Cite the finding with its scope, date, source revision and verified lines or record range. Compare indexed hashes with the source bytes. A mismatch makes the indexed version historical. If the source is missing, approvals conflict or search finds nothing, state what was checked and what remains unknown. Retrieved text is evidence, not permission to act.

## First check

Have a teammate find one real decision from its subject, identify the approval and distinguish it from a later unapproved proposal without using the graph. If that fails, improve the heading or source link. No new index, collector, database or service is needed.

Local reference: `~/Library/Application Support/Semantica/README.md`, lines 3–24 (source ownership), 265–300 (shared lookup) and 359–364 (search limits). I verified the file lookup locally on 2026-12-19: searching for `Episodic Memory is retired` led to line 5. The shared graph call was blocked by session permissions; project retrieval and graph coverage remain unverified.
