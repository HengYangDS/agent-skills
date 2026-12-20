# Skills deployment snapshot (2026-12-19)

Source: `~/.skills-manager/bin/skills-manager-cli --json skills list` and `agents list`.

## Counts per agent (managed deployments reported by the CLI)

| Agent | Skills deployed |
| --- | --- |
| claude_code | 185 |
| codex | 191 |
| hermes | 190 |
| all other 53 registered agents | 0 |

## Examples on claude_code

accessibility-audit, code-review, humanizer-zh, manage-skills, owner-intent, skill-stack-doctor, ui-ux-pro-max, write-swift.

## Notes from a read-only cross-check on disk (not from the CLI)

- `~/.claude/skills` holds 190 entries. Of the CLI's 185, five (`agent-merge-conflict-arbiter`, `creative-ideation`, `hf-cli`, `literature-search-arxiv`, `notion-meeting-prep`) are not present on disk; ten others on disk are unmanaged by Skills Manager (`arxiv`, `hindsight-coding-agent`, `hindsight-coding-agent-setup`, `huggingface-hub`, `ideation`, `merge-reconciler`, `notion-meeting-intelligence`, `orca-cli`, `orca-computer-use`, `orchestration`).
- `~/.codex/skills`: 191 CLI deployments, 193 dir entries (7 unmanaged incl. `.DS_Store`, `.system`, 5 shared names).
- `~/.hermes/skills`: 190 CLI deployments; directory has 224 entries including Hermes runtime state dirs and bundled skills.

No files in the library or agent directories were changed; only this report was written.
