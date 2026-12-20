# Skill stack audit (read-only)

Date: 2026-12-19
Host: macOS, user `yheng`

## Summary

| Item | Count |
| --- | --- |
| Physical packages in the Skills Manager library | 224 |
| Deployed to `claude_code` | 185 managed links (+2 unmanaged local dirs, +3 links to `~/.agents/skills`) |
| Deployed to `codex` | 191 managed links |
| Deployed to `hermes` | 190 managed links |
| Links that do not resolve | 0 |

## Method

- Resolver: `~/.skills-manager/bin/skills-manager-cli --json repo status` (verified, stamped binary).
  - `base_dir`: `/Users/yheng/Library/Application Support/skills-manager/library`
  - `skills_dir`: `.../library/skills`
  - `db_path`: `.../library/skills-manager.db`
  - `skill_count`: 224
- Per-skill state: `skills-manager-cli --json skills list` (224 records, each with `path` and `deployed_to`).
- Filesystem cross-check:
  - Library: 224 directories containing `SKILL.md`; one extra directory `shared-resources` (no `SKILL.md`, support resources, not a package); no symlinks inside the library.
  - Deployment roots from `agents list`: `~/.claude/skills`, `~/.codex/skills`, `~/.hermes/skills`.
  - For each root, compared the set of symlinks resolving into the library (basename of `path`) against `deployed_to` from the CLI, and walked the whole tree checking every symlink with `os.path.exists`.

## Details

### Library

- 224 packages, all with `SKILL.md`; no duplicate directory names, no broken or dangling links.
- Non-package entries: `shared-resources/`, `commit-map-2026-12-01.tsv`, `deployment-targets.json`, hidden `.git`, `.gitignore`, `.skills-manager`.

### Deployments

- `claude_code`: 185/185 match `deployed_to`; 0 broken. Other entries in `~/.claude/skills`:
  - 3 links into `~/.agents/skills` (`orca-cli`, `orchestration`, `orca-computer-use`) — resolve fine, not Manager-managed.
  - 2 plain directories (`hindsight-coding-agent`, `hindsight-coding-agent-setup`) — unmanaged local installs, contain `SKILL.md`.
- `codex`: 191/191 match; 0 broken. Extra non-skill entries: `.DS_Store`, `.system`.
- `hermes`: 190/190 match; 0 broken. Two of them are nested under category dirs:
  - `creative/creative-ideation` -> library `ideation`
  - `productivity/ocr-and-documents` -> library `ocr-and-documents`
  - Remaining 188 are top-level links. Non-link entries are Hermes built-in category dirs and dot-state files.
- External roots configured in `~/.hermes/config.yaml` (`~/.agents/skills`, `~/.omh/skills`): 1 and 0 symlinks respectively, none broken.

### Name vs directory note

DB `name` is the `SKILL.md` front-matter name and can differ from the library directory name, e.g. `literature-search-arxiv` -> `arxiv/`, `hf-cli` -> `huggingface-hub/`, `creative-ideation` -> `ideation/`, `agent-merge-conflict-arbiter` -> `merge-reconciler/`, `notion-meeting-prep` -> `notion-meeting-intelligence/`, `docx` -> `docx-2/`, `pdf` -> `ocr-and-documents/`. Comparing by name alone would show false mismatches; the comparison above used the directory basename.

## Unverified

- Whether each harness actually loads all 224/185/191/190 packages at runtime was not tested (no reader invocation).
- Contents/hashes of library packages against their upstream were not checked.
