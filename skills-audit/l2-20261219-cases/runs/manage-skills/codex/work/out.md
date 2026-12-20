# Skills Manager deployments

As of 2026-12-19 23:44 (UTC+08:00), `claude_code` has **185 deployed skills**, including `accessibility-audit`, `code-review`, `manage-skills`, and `technical-writing`.

| Agent                              | Deployed skills |
| ---------------------------------- | --------------: |
| `claude_code`                      |             185 |
| `codex`                            |             191 |
| `hermes`                           |             190 |
| Each of the other 53 agents (56 − 3) |               0 |

Source: `skills-manager-cli --json agents list` and `skills-manager-cli --json skills list`. Counts use distinct skill IDs per agent in `deployed_to` and exclude project-local deployments.
