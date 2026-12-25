# 2026-12-25: expert committee on author-prefixed names and the skills system end state

The owner chose option 3 for name collisions (author-prefixed names across the
library) at 17:56 CST, and asked for a committee to discuss that and a full
repair and optimisation of the skills system: 「采用最范式一致，干净、完整、彻底的方式」
「召开专家委员会，全面讨论，这个问题以及 skills 体系全面修复+优化」「不抱残守缺，追求理想终态」.

Five members worked read-only in parallel: naming and identity; Skills Manager
tooling and migration; harness runtime; evidence and governance; system repair
and optimisation. This record summarises what they agreed on, where they
disagreed, and the proposed plan. Nothing in the library, database, deployments
or repository was changed for this discussion.

## Facts re-read for the committee (2026-12-25 17:58–18:25 CST)

- Library: 226 packages (217 `git`, 9 `local`); 188 deployed; 519 `skill_targets`
  `ok` (claude_code 169, codex 176, hermes 174); 225 `skill_tags` rows; 1
  preset; 4 projects.
- Names: 5 already carry their GitHub owner as prefix (`duckdb-docs` and
  `promptfoo-evals`, `-provider-setup`, `-redteam-run`, `-redteam-setup`) and
  stay; 221 would change. Every package's frontmatter `name:` equals its
  library name (0 differ). 7 library names differ from their directory; 13
  targets have a link basename different from the library name.
- Governance: `intent.toml` has 83 `[[exception]]` blocks (withdrawn 59,
  elsewhere 18, no_facility 4, acceptance_failed 2) and 40 `[[pin]]` blocks
  (all 40 packages in the library); `evals/evidence.json` has 516 rows (187
  packages: 510 passed, 6 pending) and 18 candidates; `skills-consistency.json`
  has 10 accepted findings; `skills-audit/` is 203 MB in 139 entries; 22
  archived `cases.json` files hold 3,087 package entries (204 in the latest);
  1,183 archived result files; 24 archived `run.py` copies with hard-coded
  ALIAS/DIRS tables; `~/projects/personal-agent-skills/provenance/` has 403
  directories, 225 matching library names.
- Harness naming (read from the harnesses' own surfaces and source): Claude
  Code names a skill by its deployed directory (link) name and displays the
  frontmatter name in parentheses (`huggingface-hub (hf-cli)`); Codex
  (`codex debug prompt-input`) and Hermes (`hermes skills list`, resolver in
  `agent/skill_utils.py`) key on the frontmatter `name:`. Hermes also accepts
  the directory name and relative path as aliases, and marks two same-layer
  candidates with the same name `ambiguous`.
- Manager CLI 1.46.0 has no rename (`skills install --name` sets library name,
  directory and link name only; it leaves frontmatter `name:` alone and keeps
  the custom name across `skills update`; duplicate names get a `-2` suffix;
  duplicate frontmatter names are not refused). A throwaway `--skills-root`
  test showed that editing `name`/`central_path` in a stopped library's DB and
  its per-id JSON, renaming the directory and link, keeps id, tags and
  deployment working, and that content hash does not depend on the path.

## Where the committee agrees

1. Two identity layers. The stable identity of a package is its source:
   `repo URL + subpath` for git (`/tree/<branch>/<path>` normalised), the source
   directory for local. The name is a display alias derived from it.
2. Name rule. `name = <publisher>-<upstream name>`: publisher = the GitHub owner
   in lowercase (characters outside `[a-z0-9-]` folded to `-`), for local
   packages from a small fixed table (`hengyangds` for personal-agent-skills
   and owner-intent; `calesthio` for openmontage; `morluto` for
   reverse-engineer-anything). Idempotent: a name that already starts with its
   publisher stays. Longest resulting name 44 characters (spec limit 64).
   After the rule the library has 0 collisions (the two today — mattpocock's
   `code-review` and `prototype` — disappear).
3. Library name, directory basename and every deployed link basename become
   the same value; the 7 name≠directory and 13 link≠name cases disappear.
4. The ledger and intent keys move with the name: 516 rows and 18 candidates,
   83 exceptions and 40 pins; the ledger `revision` (content hash) does not
   change when content does not change; historical evidence paths, results
   files and records stay as they are.
5. Migration by editing the stopped library (DB + per-id JSON + directory +
   link renames, backup first, 3-package pilot, then batches), not by
   `skills remove` + `skills install --name`: the latter changes the id, loses
   tags/preset/deployment and fetches the remote HEAD (bypassing the 40 pin
   tags and the 24-hour release age). Rollback = restore the backup or reverse
   the mapping.
6. Two decisions to write first: the naming rule, and the migration record.
7. System repairs to fold into or schedule after the migration: new-package
   admission procedure; package-level rerun runner instead of 24 copied
   run.py; the 6 pending rows and 7 `update_status='error'` packages; wayfinder
   missing rows and case; provenance directories in the other repository;
   accepted findings that are name patterns; audit archive retention;
   `intent.toml` maintenance; the two executors (session update vs app
   auto-update).

## Where the committee disagrees: the upstream frontmatter

Four members (naming, governance, migration, system repair) say: do not change
upstream packages' `SKILL.md` `name:`. It is upstream content; `skills update`
re-fetches the tree and would revert it; changing it changes the content hash
and invalidates all 510 passed ledger rows (678 L2 rows to rerun); bodies call
sibling skills by bare frontmatter name; and global rules forbid nonessential
local modification of upstream source.

The harness member says: Codex and Hermes key on the frontmatter name, so a
library-level rename leaves those two harnesses showing the old bare name, and
a future package whose frontmatter name collides with an installed one still
collides on Codex/Hermes (Hermes turns both into `ambiguous`; the existing
`code-review` loses its callable name). Also, Claude Code's directory-name
keying raises an untested question: after prefixing, a body that calls a
sibling by bare name (e.g. `wayfinder` calls `grilling`, `domain-modeling`)
may or may not resolve.

Recommended resolution: run a bounded pilot first (one ordinary package, one
with name≠directory, one hermes nested path) and test on all three harnesses
(a real task per harness, transcript shows the invoked name; Codex catalog
and Hermes list read back) whether directory-prefix with untouched frontmatter
keeps cross-skill calls working and resolves names as expected. If Claude Code
calls still resolve by frontmatter name and Codex/Hermes behave, proceed with
the library-level rule. If any harness breaks, decide per case rather than
patching 217 upstream files: patch only colliding new packages, or route that
publisher through its plugin channel.

## Proposed plan

- Phase A — freeze and design: write the naming-rule decision and the
  migration decision; generate the 221-row old→new map (plus the 5 unchanged)
  and verify 0 collisions, names valid, identity computable from the Manager
  row; verify provenance directory names in the other repository and agree
  their rename with that session; freeze the app (quit Skills Manager) and
  back up DB and library directory. Exit: map checked; tests, intent --check
  and consistency (--no-updates) green.
- Phase B — pilot and migrate: 3-package pilot, per-harness acceptance, then
  batches of ~25 packages with per-batch verification; then governance files
  (intent, evidence, accepted, provenance, the runner); clear the 7 error
  states; add wayfinder's 3 pending rows and case. Exit: 226 names = dirs =
  links; 519 targets ok; intent --evaluate --check 0; consistency has no
  unexpected new findings.
- Phase C — repairs after migration: one executor for updates (owner decision
  on the app auto-update), incremental consistency check, package-level rerun
  automation, audit archive retention, Orca owner row, candidates due
  2027-01-17, presets/tags/notes decision.

## Open questions for the owner

1. Upstream frontmatter: keep it (recommended, with the pilot first) or
   rewrite it for three-harness uniformity.
2. The app's own auto-updates: turn them off so this session is the single
   updater under the release-age rule, or keep them and accept the repair
   batches (36 rows on 12-22, 18 rows on 12-25).

## Unproved

- Whether a directory-prefix rename keeps Claude Code's bare-name cross-skill
  calls resolving; whether Codex/Hermes are affected by the same rename beyond
  display.
- Whether a stopped-library edit survives an app restart and the library's
  git backup; whether `skills install --name` reproduces the recorded content
  hash for pinned tags; whether Hermes target subdirectories are kept.
- Whether provenance dir renames in personal-agent-skills are owned by that
  session (not yet asked).
