# 2026-12-21: the 31 live packages of personal-agent-skills

After the 174 non-live packages were moved out (commit `df01e578`), `~/projects/personal-agent-skills/skills/` holds 31 packages that are the live source of a Skills Manager library package. Read 2026-12-21 23:3x CST from `provenance/<name>/lineage.json`, the Manager library list and the 12-21 usage ranking. Nothing was changed by this review.

## Summary

- Origin: 25 created on this host (19 written by Codex agents in July 2026, 6 by Hermes Agent on 12-10 and 12-11, and `codex-thread-messaging` added 10-15); 5 maintained here because the upstream is unusable on this host; 1 (`agent-reach`) is the unmodified generated output of the Agent Reach 1.6.1 `render_skill`.
- State in lineage: 30 `Owned`, 1 `Upstream` (`agent-reach`).
- Binding in the Manager: 25 through the repository git URL, 6 through the local checkout path (`git-history-backup`, `backup-and-restore-verification`, `omh-memory-curation`, `hermes-local-maintenance`, `hindsight-server-operations`, `local-model-ops`).
- Scope: 27 portable, 4 bound to one harness (`terminal-sense` codex, `codex-thread-messaging` claude_code, `marketplace-inventory-router` codex, `omh-memory-curation` hermes).
- Licence declared in lineage: 14 MIT, 3 Apache-2.0, 14 unknown.
- Use: 29 used at least once, 2 never (`risk-aging-review`, `screenshot-qa`). All 31 passed the functional test on 2026-12-21.
- `risk-aging-review`: necessity test passed (naturally selected; its review actions and red flags were not in the baseline). `screenshot-qa`: necessity weak (naturally selected and adds SSIM and diff image, but the baseline found the same regressions without it); the owner chose to keep it (「先保留」).
- `worktree-guardian`: the repository copy was synced to the library copy on 2026-12-21 (commit `ef54775f`).

## The 31 packages

| Skill                             | Uses | Tag           | Origin                                                                                                                   | Binding    | Scope    | Licence    | Deployed                 |
| --------------------------------- | ---: | ------------- | ------------------------------------------------------------------------------------------------------------------------ | ---------- | -------- | ---------- | ------------------------ |
| `config-doctor`                   |  125 | debugging     | Upstream aj-geddes/useful-ai-prompts (skills/configuration-management) is unusable on this host, so this package is main | git URL    | portable | MIT        | claude_code,codex,hermes |
| `test-pilot`                      |   69 | testing       | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `spec-aligner`                    |   57 | review        | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `terminal-sense`                  |   47 | debugging     | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | bound    | unknown    | codex                    |
| `worktree-guardian`               |   33 | operations    | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `capability-admission`            |   31 | review        | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `agent-reach`                     |   30 | research      | upstream generated output: Panniantong/Agent-Reach v1.6.1 render_skill, byte-identical, no vendor changes                | git URL    | portable | MIT        | claude_code,codex,hermes |
| `skill-stack-doctor`              |   24 | agent-ops     | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | portable | unknown    | claude_code,codex,hermes |
| `codex-thread-messaging`          |   20 | agent-ops     | created on this host, added by commit 94cf814d (2026-10-15)                                                              | git URL    | bound    | unknown    | claude_code              |
| `agent-swarm`                     |   15 | agent-ops     | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | portable | unknown    | claude_code,codex,hermes |
| `knowledge-distillation-writer`   |    7 | knowledge     | Upstream JaimeParker/stable-jarvis (skills/knowledge-distillation-from-discussion) is unusable on this host, so this pac | git URL    | portable | MIT        | claude_code,codex,hermes |
| `improve-skill`                   |    6 | agent-ops     | Upstream openai/plugins (plugins/plugin-eval/skills/improve-skill) is unusable on this host, so this package is maintain | git URL    | portable | MIT        | claude_code,codex,hermes |
| `marketplace-inventory-router`    |    6 | agent-ops     | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | bound    | Apache-2.0 | codex                    |
| `quant-experiment-admission`      |    6 | review        | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `quant-research-writer`           |    6 | writing       | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `git-history-backup`              |    4 | operations    | created on this host 2026-12-10 (Hermes Agent)                                                                           | local path | portable | unknown    | claude_code,codex,hermes |
| `backup-and-restore-verification` |    3 | testing       | created on this host 2026-12-10 (Hermes Agent)                                                                           | local path | portable | unknown    | claude_code,codex,hermes |
| `market-data-contract-test`       |    3 | testing       | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `omh-memory-curation`             |    3 | agent-ops     | created on this host 2026-12-11 (Hermes Agent)                                                                           | local path | bound    | unknown    | hermes                   |
| `accessibility-audit`             |    2 | review        | Upstream mohitagw15856/pm-claude-skills (plugins/pm-design/skills/accessibility-audit) is unusable on this host, so this | git URL    | portable | MIT        | claude_code,codex,hermes |
| `knowledge-base`                  |    2 | knowledge     | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | portable | unknown    | claude_code,codex,hermes |
| `mermaid-design-review`           |    2 | visualization | created on this host 2026-09-25                                                                                          | git URL    | portable | unknown    | claude_code,codex,hermes |
| `public-market-data-ingestion`    |    2 | data          | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | portable | MIT        | claude_code,codex,hermes |
| `review-router`                   |    2 | review        | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | portable | Apache-2.0 | claude_code,codex,hermes |
| `convergence-engine`              |    1 | development   | created on this host 2026-08-21 (Codex)                                                                                  | git URL    | portable | unknown    | claude_code,codex,hermes |
| `hermes-local-maintenance`        |    1 | agent-ops     | created on this host 2026-12 (Hermes Agent background review)                                                            | local path | portable | unknown    | claude_code,codex,hermes |
| `hindsight-server-operations`     |    1 | operations    | created on this host 2026-12-11 (Hermes Agent)                                                                           | local path | portable | unknown    | claude_code,codex,hermes |
| `local-model-ops`                 |    1 | operations    | created on this host 2026-12-11 (Hermes Agent)                                                                           | local path | portable | unknown    | claude_code,codex,hermes |
| `migration-buddy`                 |    1 | operations    | Upstream alirezarezvani/claude-skills (engineering/skills/migration-architect) is unusable on this host, so this package | git URL    | portable | MIT        | claude_code,codex,hermes |
| `risk-aging-review`               |    0 | review        | created on this host 2026-07-04 (Codex session)                                                                          | git URL    | portable | unknown    | claude_code,codex,hermes |
| `screenshot-qa`                   |    0 | review        | created on this host 2026-07-03 (Codex session)                                                                          | git URL    | portable | Apache-2.0 | claude_code,codex,hermes |

## Notes by group

- Created on this host, July 2026 Codex session: `test-pilot`, `spec-aligner`, `terminal-sense`, `worktree-guardian`, `capability-admission`, `skill-stack-doctor`, `agent-swarm`, `marketplace-inventory-router`, `quant-experiment-admission`, `quant-research-writer`, `market-data-contract-test`, `knowledge-base`, `mermaid-design-review`, `public-market-data-ingestion`, `review-router`, `convergence-engine`, `risk-aging-review`, `screenshot-qa`. They are the owner's own procedures, not adaptations of a publisher.
- Created on this host, later: `codex-thread-messaging` (added 10-15), `git-history-backup` and `backup-and-restore-verification` (12-10, Hermes), `omh-memory-curation`, `hindsight-server-operations`, `local-model-ops` (12-11, Hermes), `hermes-local-maintenance` (Hermes background review).
- Upstream unusable on this host: `config-doctor` (aj-geddes/useful-ai-prompts, skills/configuration-management), `knowledge-distillation-writer` (JaimeParker/stable-jarvis, skills/knowledge-distillation-from-discussion), `improve-skill` (openai/plugins, plugins/plugin-eval/skills/improve-skill), `accessibility-audit` (mohitagw15856/pm-claude-skills, plugins/pm-design/skills/accessibility-audit), `migration-buddy` (alirezarezvani/claude-skills, engineering/skills/migration-architect).
- `agent-reach`: the official `Panniantong/Agent-Reach` repository at `7a38047a` holds templates (`version: "{{VERSION}}"`); the package here is the byte-identical `render_skill` output of the installed Agent Reach 1.6.1 with the unchanged MIT notice.

## The other 194 library packages

- 191 are bound to git sources: 190 to 70 third-party upstream repositories, and 1 (`data-department-work`) to the owner's own `HengYangDS/data-department-work-guidelines` repository.
- 3 are bound to local paths: `openmontage` (generated by the OpenMontage tool under `~/.local/share/openmontage/`), `owner-intent` (the owner's skill in `agentic-workstation-notes`), and `reverse-engineer-anything` (shipped by the Homebrew `rea-agents` package).
- 40 packages are pinned to a tag or revision in `intent.toml`; those are the official content of that release, not necessarily the latest. A `skills check --all` read at 23:5x CST returned 216 `up_to_date` and 9 `update_available` (`figma`, `hindsight-coding-agent-setup`, `hyperframes-registry`, `media-use`, `open-code-review`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling`): those nine hold the official content of an earlier revision while upstream has moved on.
