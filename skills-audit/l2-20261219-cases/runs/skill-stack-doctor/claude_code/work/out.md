# Agent Skills audit (read-only)

Captured 2026-12-19 against the live host with the Skills Manager CLI
`/Users/yheng/.skills-manager/bin/skills-manager-cli` (stamped 1.46.0).

## Answer

- **Physical packages in the Skills Manager library: 224.**
- **Deployed through Skills Manager:** claude_code **185**, codex **191**, hermes **190**.
- **Links that do not resolve: none** in any of the three consumer roots, the library, or `~/.agents/skills`.

## Library

`repo status --json` (no `--skills-root`, so the app's active library is used) returned:

- `base_dir`: `/Users/yheng/Library/Application Support/skills-manager/library`
- `skills_dir`: `/Users/yheng/Library/Application Support/skills-manager/library/skills`
- `db_path`: `/Users/yheng/Library/Application Support/skills-manager/library/skills-manager.db`
- `skill_count`: 224

Verified against the filesystem:

- 224 immediate child directories each contain a `SKILL.md`; all 224 database paths are unique and match those directories.
- A real managed link (`~/.claude/skills/accessibility-audit`) resolves to
  `.../library/skills/accessibility-audit`, confirming `skills_dir` is the canonical package parent.
- `repo-config.json` has `pending_migration_from: null` (no move pending).
- `library/skills` contains no symlinks. The other entries are non-package artifacts:
  `.git/`, `.skills-manager/`, `shared-resources/`, `.gitignore`,
  `commit-map-2026-12-01.tsv`, `deployment-targets.json`.
- Top-level `library/{docs,references,site}` symlinks all resolve into
  `skills/shared-resources/`.

## Deployment by consumer

Counts reconcile exactly between the native `skills list --json` `deployed_to`
field and links resolving to a library package.

| Consumer | Native `deployed_to` | Resolving library links | Nested links | Broken links | Other entries in root |
|---|---:|---:|---:|---:|---|
| claude_code (`~/.claude/skills`) | 185 | 185 | 0 | 0 | 3 unmanaged links to `~/.agents/skills` (`orca-cli`, `orca-computer-use`, `orchestration`, all resolve and contain `SKILL.md`) + 2 real directories (`hindsight-coding-agent`, `hindsight-coding-agent-setup`) |
| codex (`~/.codex/skills`) | 191 | 191 | 0 | 0 | `.system/` directory and `.DS_Store` |
| hermes (`~/.hermes/skills`) | 190 | 190 | 2 | 0 | 29 builtin/category directories and 7 metadata files (`.bundled_manifest`, `.bundled_references.json`, `.curator_*`, `.usage.json*`) |

Notes:

- **hermes** has 188 links at the root plus 2 nested links:
  `creative/creative-ideation` → library `ideation`, and
  `productivity/ocr-and-documents` → library `ocr-and-documents`.
  Immediate-child scan alone would undercount hermes by 2.
- **claude_code** active software skills = 190: 185 managed links + 3 unmanaged
  links via `~/.agents/skills` + 2 local real directories. Only the 185 are
  Skills Manager deployments.
- **codex** active software skills = 191, all managed links.
- Native deployment names differ from package directory names for 7 skills;
  matching by canonical package path removes any apparent discrepancy:
  `agent-merge-conflict-arbiter` → `merge-reconciler`,
  `creative-ideation` → `ideation`, `docx` → `docx-2`,
  `hf-cli` → `huggingface-hub`, `literature-search-arxiv` → `arxiv`,
  `notion-meeting-prep` → `notion-meeting-intelligence`,
  `pdf` → `ocr-and-documents`.

## Symlink resolution

Every symlink at every depth was tested with an existence check:

| Location | Symlinks | Unresolved |
|---|---:|---:|
| `~/.claude/skills` | 188 | 0 |
| `~/.codex/skills` | 191 | 0 |
| `~/.hermes/skills` | 190 | 0 |
| `.../library/skills` | 0 | 0 |
| `~/Library/Application Support/skills-manager/library` (top level) | 3 | 0 |
| `~/.agents/skills` | 1 | 0 |

## Scope and limits

- Read-only: no files, links, database rows or settings were modified outside
  the reporting directory.
- Counts and link resolution were verified; actual runtime loading inside each
  consumer application was not exercised.
