# Skills Manager audit

Read-only snapshot: 2026-12-19 23:57 (Asia/Shanghai).

The library contains **224 physical packages**. All **566 managed deployment links** (185 + 191 + 190) resolve to the registered package and its `SKILL.md`. **No broken links** were found.

| Agent | Registered deployments | Verified managed links | Unresolved links | Top-level skill names |
| --- | ---: | ---: | ---: | ---: |
| `claude_code` | 185 | 185 | 0 | 190 |
| `codex` | 191 | 191 | 0 | 191 |
| `hermes` | 190 | 190 | 0 | 188 |

Top-level names count immediate children with a `SKILL.md`, including symlinks. In `~/.claude/skills`, 3 links to `~/.agents/skills` and 2 local directories are outside Manager's 185 deployments. In `~/.hermes/skills`, 188 top-level links plus `creative/creative-ideation` and `productivity/ocr-and-documents` make 190. All 191 managed links in `~/.codex/skills` are top-level.

## Evidence and scope

`repo-config.json` and the resolved `manage-skills` link identify `~/Library/Application Support/skills-manager/library` as the active library. The 224 distinct physical directories with `skills/<package>/SKILL.md` match the 224 registered paths exactly.

`skills-manager-cli --json repo status` could not open the database (SQLite error 14). I queried `skills-manager.db` directly in read-only, immutable mode, matching `skill_targets.skill_id` to `skills.id` and each target path to its canonical `central_path`. The database and root directories stayed stable during the check, with no database sidecar files present.

I also checked symlinks under the library's `skills` directory, the three agent skill roots and `~/.agents/skills`, excluding Git metadata. This checks filesystem resolution, not whether running agents loaded the skills. I made no changes to the installation.
