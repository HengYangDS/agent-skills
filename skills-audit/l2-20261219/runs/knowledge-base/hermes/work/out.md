# Where project decisions live, and how to find them

Status: recommendation, 2026-12-19. No code changed. Evidence read the same day on this host.

## Recommendation

A decision stays a versioned Markdown file in the repository that owns it, under
`docs/decisions/dr-NNNN-<topic>.md`, written in the fleet's existing decision-record form.
Nothing moves, and no new store is created. The only thing missing is one derived
cross-repository catalogue generated from the per-repo indexes that already exist. Retrieval is:
catalogue (find which repo and which record) → the record file (the authority) → Hindsight bank
of that repo only when the record does not say enough about the history.

## What already exists (facts, read 2026-12-19)

- **48 repositories under `~/projects` have `docs/decisions/`**, one (`context-mode`) has
  `docs/adr/`. Counted with `find ~/projects -maxdepth 5 -type d -name decisions|adr`.
- The form is one contract for the whole fleet, not a per-repo habit: `ethos/docs/decisions/README.md`
  cites `ethos/docs/governance/docs-registry.md` § Decision records.
  - File name `dr-NNNN-<topic>.md`; numbers never reused; front matter has
    `subject: <repo>:decision:<slug>`, `state: canonical`, `decision_id`, `decision_status`
    (`accepted | superseded | deprecated | rejected`), `date`, and `relations` naming the current
    owner and any record it updates. Old records are kept and marked, never rewritten.
  - A record holds only the *why*: alternatives, consequences, revisit condition. Current
    behaviour is owned by the spec or code the record points to.
  - `ethos/docs/decisions/README.md` is a one-row-per-record table (title, status, date) that
    already names superseded-by and updated-by links.
- **Host-level decisions** are kept the same way inside their one owner,
  `agentic-workstation-notes`: `owner-words.md` has the numbered `D-N` items (`D-50`, `D-155`)
  and `rules/AGENTS.md` carries the same rules to every agent. They are not duplicated per repo.
- **OMH memory** (`~/.omh/memory/records/`) holds approved decision records such as
  `mem_5015820a5f513d51`, surfaced to every session. It is a reminder channel, not the record.
- **Hindsight** is running locally (`hindsight-api`, port 9077): 50+ memory banks of the form
  `coding-agent::<repo>` (e.g. `coding-agent::ethos`, `coding-agent::aigw-cli`), no knowledge
  banks. Banks hold extracted session memory, not governed records.
- **`semble`** is installed and searches one repository root at a time. A search over `~/projects`
  or `$HOME` is forbidden by the host admission rules (rule 10), so there is no cross-repo grep.
- The Obsidian vault `~/Knowledge/AgenticVault` has a `20 Projects/Projects Index.md` skeleton and
  no mention of any DR or D- record; nothing in the fleet writes decisions there.

## Where a decision lives

1. **The owning repository's `docs/decisions/`**, committed in the same change that takes the
   decision (a decision under delegation is recorded by the session that took it). Path,
   front matter and prose follow the registry form; do not restate that form here.
2. **The repository's `docs/decisions/README.md`** row: the record's status and date, a link to
   the file. This row is the repo's own index and is updated when a later record supersedes or
   updates the old one.
3. **Host-wide rules** (who may run Homebrew, reply form, and the like) live in
   `agentic-workstation-notes/rules/AGENTS.md` with their `D-N` items in `owner-words.md` of the
   same repository.
4. A decision that only one session could ever use is not a record: it stays in that session's
   history (Hindsight). The registry already says a record is written only when the reason stays
   useful across more than one change.

If a repo uses `docs/adr` today, it is moved to `docs/decisions` in its next change that touches
it; the catalogue reads both so the gap does not block lookup.

## What not to use as the store (and why)

| Candidate | Why not |
|---|---|
| Hindsight memory bank or a new "decisions" bank | It is LLM-extracted session memory and the shared rules treat it as dated history, not current authority. A record read back from it can be a paraphrase that lost a limit or a supersession. It also cannot be reviewed in the change that decides. |
| OMH memory records | Same: a per-session reminder with a character budget and consolidation that may replace or trim, not a reviewable file with a stable id. |
| Obsidian vault copy | A second editable home for the same fact; it drifts from the repo silently. The vault can link to a record later, but not hold it. |
| Open WebUI / Qdrant / a new database or service | Duplicates what git already stores and adds an index to keep in sync; violates "no new database or service". |
| A cross-repo `rg` | Rule 10 forbids searching a directory that holds many repositories. |

The form itself is already covered by the installed `architecture-decision-records` skill, but the
fleet form in `ethos/docs/governance/docs-registry.md` is the one that governs; the skill is
reference only.

## How to retrieve

On demand, in this order. Each step answers a narrower question than the one before.

1. **Which record is about X, in any repo?** — the cross-repo catalogue (below). Match on repo,
   record id, subject slug, title and status. It is enough for "what did we decide about the test
   ceiling" or "is DR-0029 still accepted".
2. **What does it say, and is it still in force?** — open the record file at the path the
   catalogue gives. Its front matter `decision_status`, `relations` and its banner (superseded-by
   link) are the authority for status. Read the cited current owner (`relations.current_owner`)
   for what is in force today; the record itself never owns current behaviour.
3. **Why, beyond what the record says?** — only now use the session history: Hindsight bank
   `coding-agent::<repo>` for that one repository, or `git -C <repo> log -- docs/decisions`.
   Anything taken from these is attributed history and must be checked against the record.
4. **Host-wide rule?** — `agentic-workstation-notes/rules/AGENTS.md` and the `D-N` item in
   `owner-words.md` it cites.

Inside one repository the existing `docs/decisions/README.md` table is already step 1 and 2; the
catalogue only joins those tables so nobody has to know which repo to open first.

## The one piece to build: a derived catalogue

One small script, `libexec/decisions-index.py`, committed in `agentic-workstation-notes` beside
the other host scripts, run on demand, no watcher and no scheduled write.

- **Input**: for each primary checkout under `~/projects` that has `docs/decisions/README.md`
  (or `docs/adr/`), the README table rows, plus the front matter of each record file. It skips
  `-candidate-dev`, `-worktrees` and worktree checkouts — one primary checkout per repo family.
- **Output**: one Markdown table — repo, record id, subject, title, status, date, path — printed
  to stdout, or written where the caller asks. Not a committed, hand-maintained file.
- **Why it is safe to be derived**: every field is read from the record or its repo index, so it
  cannot disagree with them for longer than one run. If the script itself is removed, nothing is
  lost.

Two limits to state in the script's header rather than work around: it reads the local primary
checkout's working tree, so an uncommitted or unpulled row is what you see; and a repo whose
README table lags its files shows the README's status, not the file's — the record file wins
when they disagree.

## Retrieval example

"We cut ten gate rows in December — which record, and does it still hold?"

1. `decisions-index.py | grep -i gate` → rows from `ethos` for DR-0029, DR-0035, DR-0040, DR-0048.
2. Open `ethos/docs/decisions/dr-0048-gate-keeps-the-rows-under-work.md`: accepted 2026-12-18,
   updates DR-0029; its "See also" names DR-0040 as the record it succeeds.
3. Only if the owner's ground for one cut row is unclear: search Hindsight bank
   `coding-agent::ethos` for that discussion, then confirm in DR-0040 or the cited spec.
