# One-time rename of the library to publisher-prefixed names

- Date: 2026-12-25
- Decided by: the owner (option 3, 2026-12-25 17:56) and the expert committee
  (`records/2026-12-25-skills-committee.md`); rule in
  `decisions/2026-12-25-namespace-prefix-identity.md`.
- Status: executed on 2026-12-25. The library was first renamed to the
  single-hyphen form between 18:50 and 19:00 CST, then re-renamed to the
  double-hyphen form at the owner's instruction (19:00 CST, 「换个形式」);
  the map, ledger, intent keys and consistency config carry the final names.
  The source-repository rename in `personal-agent-skills` was done on 2026-12-25
  19:40-19:55 CST (commit c376813e): 225 provenance directories, the 31 live
  `skills/` directories, the `package` field of 224 lineage records, and two
  path references (AGENTS.md, README.md, tests). The Manager bindings of the
  31 packages were updated (`source_subpath` for 25 git rows, `source_ref` for
  6 local rows) and the 25 git rows were refreshed to the new HEAD with the
  same content hash. `intent.py --evaluate --check`: 207 packages evaluated,
  207 conform, 0 unused exceptions; `skills-consistency.py --no-updates`: only
  wayfinder's 3 `evidence_missing`.

## Scope

226 library packages: 221 renamed, 5 unchanged because they already carry
their publisher prefix (`duckdb-docs`, `promptfoo-evals`,
`promptfoo-provider-setup`, `promptfoo-redteam-run`, `promptfoo-redteam-setup`).
Map: `records/2026-12-25-library-name-map.json`.

## Method

1. Stop the Skills Manager app (it writes the library on its own; the app was
   not running at 18:44 CST). Back up the database and the whole library
   directory (including `.skills-manager/` and the library's `.git`).
2. Pilot three packages first: one ordinary git package, one whose library
   name differs from its directory, one Hermes nested path. Check on all three
   harnesses that the skill lists, the links resolve, `skills status` shows the
   same deployments and a real task's transcript shows the invoked name.
3. Then batches of about 25 packages. Each package: rename the directory,
   update `skills.name`, `skills.central_path`, the per-id metadata JSON
   (`name`, `path`, `path_key`) and `skill_targets.target_path`, and move the
   symlinks. Content is not touched: `content_hash` and the ledger `revision`
   stay the same. `skills.id`, tags, presets and deployments are kept.
4. Governance files in the same change, keyed by the new names:
   `evals/evidence.json` (516 rows, 18 candidates), `intent.toml` (83
   exceptions, 40 pins), `tools/skills-consistency.json` (10 accepted entries),
   the current runner's package map, and
   `~/projects/personal-agent-skills/provenance/` (225 directory names and
   their `package` fields, with that repository's session).
   Evidence paths, result files and records stay as they are; they are history.
5. Re-run the checks: unit tests, `intent.py --evaluate --check`,
   `skills-consistency.py --no-updates`, links on all three harnesses.

## Why not remove and reinstall

`skills remove` + `skills install --name` creates a new id and drops tags,
preset membership and deployments, and re-install fetches the remote HEAD
(bypassing the 40 pinned tags and the 24-hour release age). Editing the stopped
library keeps all of them; a throwaway `--skills-root` test verified the CLI
accepts the edited rows and links.

## Rollback

Restore the database and library directory from the backup taken in step 1
(the reverse mapping is in the map file).

## Exit criteria

- 226 library names = directory names = link basenames; 519 targets `ok`.
- `intent.py --evaluate --check` exits 0; `skills-consistency.py --no-updates`
  reports no unexpected finding.
- Three-harness pilot and a sampled post-migration real task pass.

## Evidence

`records/2026-12-25-skills-committee.md`;
`records/2026-12-25-library-name-map.json`.
