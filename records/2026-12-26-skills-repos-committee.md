# 2026-12-26: expert committee on the positioning and repair of agent-skills and personal-agent-skills

The owner asked at 06:18 CST: 「针对 agent-skills 和 personal-agent-skills，做全面深度修复优化，从定位开始，
从底层本质上为设计推导，允许召开专家委员会讨论，并思考是否应该 `ethos` 纳管」.

Five members worked read-only in parallel: A, governance positioning of
`agent-skills`; B, source and provenance positioning of
`personal-agent-skills`; C, defect and risk audit of both; D, ETHOS adoption
assessment; E, cross-repository information architecture. This record
summarises what they agreed on, where they differed, the design derived from
the positioning, and the proposed sequence. Nothing was changed for the
discussion itself. Section "Landed first slice" lists what was changed
afterwards on the same morning.

## Facts re-read for the committee (2026-12-26 05:00–06:30 CST)

- Both repositories are clean and pushed: `agent-skills` at `0445c6b`,
  `personal-agent-skills` at `c376813e`.
- `agent-skills`: 154 MB total (`.git` 109 MB, working tree 44 MB of which
  `skills-audit/` 44 MB); 3,772 tracked files, 3,699 of them under
  `skills-audit/`; 50 records, 7 decisions; `evals/evidence.json` 519 rows
  (513 passed, 6 pending) and 18 candidates due 2027-01-17; `intent.toml` 83
  exception blocks and 40 pins; 14 accepted consistency findings; `intent.py
--evaluate --check` evaluates 207 packages, all conform; 115 unit tests
  pass. All 702 evidence paths are under `skills-audit/*/results/`; `work/`
  folders were emptied on 12-26. 24 archived `cases.json` (3,294 entries)
  sit beside the 205-entry central `cases.json`; 109 loose files at
  `skills-audit/` root; 4 non-batch folders; 48 archived runner/prompt
  copies. `skills-consistency.py` must stay Python 3.9-compatible because
  the daily audit runs it with `/usr/bin/python3`.
- `personal-agent-skills`: 1.1 GB after `build/` (15 GB, ignored) was deleted
  on 12-26 (`.git` 726 MB, pack 692 MB); `skills/` 31 live packages (30
  Owned, 1 Upstream `hengyangds--agent-reach`), 1.6 MB; `provenance/` 388 MB:
  403 directories, 400 with `lineage.json` (220 carry the `publisher--`
  prefix, 180 keep old names; 369 have no `skills/` copy; 225 library names
  have a lineage record), 83 directories without lineage, 80 loose files at
  its root; 156 zip/tar archives still tracked; 77 lineage records and 19
  doc mentions cite `build/` paths deleted on 12-26; 9 broken README links
  and 1 broken AGENTS link after the 12-25 rename; `deno task check` and 23
  tests passed before this morning's edit.
- ETHOS: 21 repositories under `~/projects` carry `.ethos/` (for example
  `agent-rules`, `agentic-workstation-notes`, `dmgr`, `ethos`); neither
  `agent-skills` nor `personal-agent-skills` does. Adopted repositories
  carry an `.ethos/profile.toml`, an OpenSpec folder and a mise-owned
  toolchain, and work on a `dev` branch.
- The live facts are in the Skills Manager database: 226 library packages,
  519 `skill_targets` `ok`, content hashes for every package; 519/519 ledger
  rows match the database content hash, and the 519 deployed pairs equal
  the ledger pairs.

## Where the committee agrees

1. **The two repositories have distinct positions.** `agent-skills` is the
   governance record: the standard, the intent declaration, the checks that
   compare declaration with live state, the acceptance ledger, decisions and
   dated records. It owns no package bytes and no live state.
   `personal-agent-skills` is the source of the 31 live `hengyangds--`
   packages and the provenance (lineage) of the packages this host
   maintained. Neither owns library IDs, deployments, presets or harness
   configuration; those belong to Skills Manager and each harness.
2. **Both repositories became archives.** `agent-skills` is 3,699 archive
   files around 454 KB of cited evidence. `personal-agent-skills` keeps 369
   retired packages, 388 MB of provenance payloads and 726 MB of Git
   history (one tracked JSON was re-committed 121 times). The positioning
   does not ask for either.
3. **Evidence pointers must be durable.** `personal-agent-skills` lineage
   records point at ignored `build/` paths that are now gone (77 records);
   readings and lineage should cite committed paths or say the evidence
   was not retained.
4. **A name is a display alias; identity is source plus content hash.**
   The 12-25 rename has already established this in the library. Evidence
   rows key by content hash; lineage names two generations today.
5. **ETHOS adoption is about change proof, not about moving skill facts.**
   ETHOS would govern changes to these repositories (OpenSpec intent,
   gates, attestations); the library, deployments, evidence ledger and
   provenance stay where they are owned.

## Where they differ

- **How far to shrink the archives.** A proposes moving raw run output out
  of Git to a host-local evidence store and keeping only cited result files
  and one case file in the repository. B proposes shrinking `provenance/`
  to one lineage record per live package plus a retired manifest, moving
  evidence out. E cautions that any move must first enumerate the ledger
  rows and records that cite each path; C's smallest fixes keep evidence
  in place until custody is chosen.
- **ETHOS.** D recommends adopting `agent-skills` after prerequisites (it
  has authored Python tools and tests) and not adopting
  `personal-agent-skills` now (a byte-exact package and provenance store;
  Deno is not covered by ETHOS gates). E finds no evidence that skills
  governance itself should move into ETHOS; the two views agree on the
  boundary: adoption would add change proof, not own skill facts.

## Design derived from the positioning

Five principles follow from the two positions:

1. **One owner per fact.** Library state and content hashes: Skills
   Manager database. Source bytes and lineage: `personal-agent-skills`.
   Policy, acceptance judgement, decisions: `agent-skills`. Harness
   configuration and native skill lists: each harness. Records and
   summaries are derived, never edited.
2. **A repository keeps what it cites or proves.** Raw run output that no
   row or record cites has no place in Git; cited results, case
   definitions, runner and logs stay.
3. **Identity is source plus content hash; the name is a display alias.**
   Rename is a view change, not a data migration.
4. **Lineage names committed paths, or says the evidence was not retained.**
   No tracked file points at an ignored, disposable path.
5. **Checks are positive contracts.** Relative links resolve; `provenance/`
   matches `skills/`; no orphan records sit in the `lineage.json` glob;
   one pin source; a stale pointer is a test failure.

Target after repair:

- `agent-skills`: `STANDARD.md`, `intent.toml`, `tools/` (three read-only
  programs, tests, one case file and the runner, consistency config),
  `evals/evidence.json`, `records/`, `decisions/`, and the cited run
  results. One case store; exceptions one block per decision; a trigger
  field in the ledger; the registry pointer derived, not dated.
- `personal-agent-skills`: `skills/` (31 packages), one lineage record per
  live package, a retired manifest generated from Git, the operational
  contract and tests; evidence payloads outside the package record;
  `provenance/` free of orphan directories and second-generation names.

## Defect inventory from the audit (ranked)

| ID  | Repo         | Finding                                                                                                                                     | Evidence                                            | Root cause                                                            |
| --- | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- | --------------------------------------------------------------------- |
| H1  | personal     | `.git` 726 MB: one tracked JSON (`native-stable-currency-20261006.json`, 6.5 MB) re-committed 121 times                                     | 121 blobs, 6.3 GB raw in history                    | no size rule for tracked evidence                                     |
| H2  | personal     | 10 broken local links after the 12-25 rename                                                                                                | README 9, AGENTS 1; fixed this morning              | rename did not update links; no link check                            |
| H3  | personal     | 77 lineage records and 19 doc lines cite deleted `build/` paths                                                                             | `git grep -l build/ -- 'provenance/*/lineage.json'` | ignored path recorded as durable evidence                             |
| H4  | personal     | 156 zip/tar archives tracked against `.gitignore`                                                                                           | e.g. `skills-reference-current-20261029.zip` 7.4 MB | ignore does not untrack                                               |
| H5  | agent-skills | 3,699 of 3,774 tracked files under `skills-audit/`; `.git` 109 MB for 454 KB cited evidence                                                 | `git ls-files`, `git count-objects`                 | bulk copy 12-20 with no separation of pointer and output              |
| H6  | agent-skills | 24 `cases.json` copies (10 distinct), 24 `run.py` copies, 109 loose root files                                                              | `skills-audit/l2-*/cases.json`                      | per-batch copies kept; runner reads a per-batch case file             |
| M1  | agent-skills | 6 pending rows are permanent host blocks with no review date (3 HeyGen rows declined)                                                       | `evals/evidence.json`                               | ledger has no `blocked_by`/`review_by`                                |
| M2  | agent-skills | 18 candidates all due 2027-01-17, nothing reads them earlier                                                                                | `evals/evidence.json`                               | due date is the only trigger                                          |
| M3  | both         | App auto-update defied the 24-hour release age until 12-25 21:22; now turned off                                                            | `records/2026-12-25-app-auto-update-off.md`         | the app is the library executor; its switch is not the session's rule |
| M4  | personal     | The 6,368-line inventory still claims "current checkpoint / next actions"; saved 2026-11-27, no mention of 12-21 retirement or 12-25 rename | `provenance/agents-installed-2026-09-30.md`         | progress narrative accumulated in one document                        |
| M5  | personal     | `provenance/` has no index; 83 dirs without lineage; 80 loose files; retired history in tree                                                | measured above                                      | ad hoc evidence placement                                             |
| M6  | personal     | `AGENTS.md` named an empty legacy-exemption file as holding 199 records                                                                     | fixed this morning                                  | doc not updated at backfill                                           |
| M7  | agent-skills | Acceptance allows a named pass: 54 passed rows note the skill was named; 138 notes mention named runs                                       | `evals/evidence.json`, retrospective risk 4         | no separate trigger layer in the ledger                               |
| M8  | agent-skills | Daily audit runs the checker under Python 3.9 via a host link; tests do not check 3.9                                                       | `AGENTS.md` checks section                          | host link outside the repo                                            |
| M9  | agent-skills | 83 exceptions carry `since` only, no review date                                                                                            | `intent.toml`                                       | no expiry field                                                       |
| L1  | personal     | 16 lineage `publisher_pin` values disagree with the 40 intent pins; 166 upstream records carry a line-only pin                              | E memo: e.g. `addyosmani--api-and-interface-design` | pin stored in three places without one owner                          |

Also from the memos: the consistency config's plugin list is a hand-copied
subset of `~/.claude/settings.json` (27 enabled plugins today); exception
reasons cite notes-repository paths; `roster.py` hard-codes the
`personal-agent-skills` provenance path; `mattpocock--wayfinder` (library
package, 3 ledger rows) has no lineage record; 175 of 400 lineage records
name no library package.

## ETHOS adoption: recommendation

Follow D, with E's boundary:

- **`agent-skills`: adopt after prerequisites, one migration Change.**
  Value: OpenSpec intent for standard and intent changes, signed
  attestations, lanes, a real static gate over the Python tools. Cost:
  missing `README.md`, `CONTRIBUTING.md`, `VERSION`, `CHANGELOG.md`,
  `LICENSE`, `.editorconfig`/`.gitattributes`; the `justfile` would retire
  into a mise-owned toolchain; decisions become `dr-NNNN-*`; records and
  `skills-audit/` must be declared record roots and marked generated so
  formatters leave raw output alone; Ruff would need `target-version =
"py39"` for the daily audit script; live-state checks stay a host audit
  because ETHOS gates are offline and commit-bound.
- **`personal-agent-skills`: do not adopt now.** It is a byte-exact
  package and provenance store whose almost whole tree would be excluded
  from gates, and Deno/TypeScript is not covered by ETHOS gate support.
  Keep its native `deno task fmt/check/test`; revisit if ETHOS gains Deno
  gates or provenance moves to its own owner.

The owner decides this; nothing in ETHOS was changed.

## Proposed sequence

0. **Landed first slice (2026-12-26 06:37–06:45 CST).** `personal-agent-skills`
   commit `ca033956`: 10 broken links fixed to the renamed directories, the
   stale legacy-list sentence replaced, a new test that every relative link
   in `README.md` and `AGENTS.md` resolves, read allowlist updated.
   `agent-skills`: `STANDARD.md` registry pointer no longer names a 12-17
   snapshot as current. Both test suites pass (24 Deno tests; 115 Python).
1. **Safe repairs, no history rewrite (next).**
   - personal: rewrite the 77 `build/` lineage references to "evidence not
     retained; deleted 2026-12-26" or a fixed committed object; add a
     tracked-path rule; `git rm --cached` the 156 tracked archives after
     writing their manifest; stop the inventory claiming current state.
   - agent-skills: one case store (central `cases.json`) and the runner in
     `tools/`; delete the archived copies and uncited loose files after a
     citation scan; exception blocks one per decision; `trigger` and
     `blocked_by`/`review_by` in the ledger; live plugin read instead of
     the copied list.
2. **Owner decisions before larger moves.**
   - ETHOS adoption of `agent-skills` (recommended after prerequisites).
   - Evidence custody: move raw run output and provenance payloads to a
     host-local store, or keep in Git. Moving rewrites 702 evidence paths
     and record references.
   - History rewrite to shrink `.git` (personal H1/H4, agent-skills H5):
     changes pushed history; needs explicit approval.
3. **After those:** provenance consolidation (31 records + retired
   manifest), evidence keyed by `(source, content_hash, harness)`.

## Unproved

- Exact `ethos adopt --json` gap list for `agent-skills`; the adoption
  prerequisites are read from ETHOS documentation only.
- Whether the 16 lineage pin disagreements are stale tags or intentional.
- Whether the GitHub remote carries the same packs as the local `.git`.
- Whether any archived runner copy is still invoked anywhere.
