# 2026-12-21: skill usage ranking and removal recommendation

All 225 library skills ordered by genuine invocations across claude_code, codex and hermes (ground truth read 2026-12-21 14:28 CST). Audit-run invocations (skills-audit L2) are excluded; see Method.

## Summary

- 1,823 genuine invocations: claude_code Skill tool 556, claude_code slash commands 22, codex 1,175, hermes 70. 92 skills were used at least once, 133 never.
- Recency: 46 skills were used in December 2026, 10 in November, 6 in October, 3 in September, 26 only in July (the July codex burst, 770 of the 1,175 codex calls).
- Listing cost: 88,394 chars across the three harnesses (claude_code 60,092, codex 13,759, hermes 14,543), about 22.1k tokens at 4 chars per token. It is the description-plus-name cost of the deployed skills, not the skill bodies.
- 67 deployed skills (created before 12-14) and 29 stale skills have no genuine invocation since 10-01; together 96 skills, 40,625 chars (46% of the listing cost, about 10.2k tokens).
- Claude listing budget setting: owner asked for 2% of the 1M context on 12-21; `~/.claude/settings.json` held `skillListingBudgetFraction: 0.04` since 11-16 and was set to `0.02` (backup `~/.claude/backups/settings.json.before-skill-listing-budget-20261221`). The report showed that 0.02 halved the existing value and that the measured claude_code listing (managed 15.3k + unmanaged 0.8k + plugins 4.3k, about 20.4k tokens) sits at the 2% line. The owner then chose to restore `0.04`; it was set back at 14:36 CST and read back as 0.04. The backup file was left in place.

## Method

- claude_code: `~/.claude/projects/**/*.jsonl` (41,277 files), tool_use blocks named `Skill`, input `skill` matched to the library name or its directory basename, deduplicated by tool_use id (subagent transcripts copy the parent tool_use id). Retention starts 2026-10-10. User slash commands (`<command-name>`) counted in the slash column where the name matches a library skill: manage-skills 7, improve-codebase-architecture 7, cli-anything 4, writing-clearly-and-concisely 4. Excluded: parent session `e05850fe-fd5f-40b1-acb1-e947403739c8` and the subagents of this session (prompts targeted `/tmp/l2-*` audit runs).
- codex: `~/.codex/sessions/**/*.jsonl`, `archived_sessions/*.jsonl` and `archived_sessions/*.jsonl.zst` (6,448 files), `function_call` payloads whose arguments read `.../skills/<name>/SKILL.md` under the user skill root (`/Users/yheng/.codex`, `$HOME/.codex`, `~/.codex`). Project and plugin skill reads are not counted; one command reading several skills counts each. Logs start 2026-06-24. Excluded: sessions whose `session_meta.cwd` is under `/tmp/l2-*`.
- hermes: `~/.hermes/state.db` `messages.tool_calls`, function `skill_view`, argument `name` matched to the library name. Excluded: 271 session ids recorded by the L2 audit runs. State starts 2026-07-19.
- Directory basenames used by claude_code differ from the library name for seven skills: agent-merge-conflict-arbiter (merge-reconciler), creative-ideation (ideation), docx (docx-2), hf-cli (huggingface-hub), literature-search-arxiv (arxiv), notion-meeting-prep (notion-meeting-intelligence), pdf (ocr-and-documents).
- Not in the table: non-library skills (plugins such as superpowers and ponytail, project skills, retired `~/.codex` skills) and the 18 undeployed candidate skills (they appear at the bottom with zero use and zero cost).
- Listing chars per skill: claude_code name + description + 2, codex name + 55 (location path), hermes name + description clipped at 60, each counted only where the skill is deployed.

## Ranking

Ties are ordered by listing chars, then name. Columns: C = claude_code Skill calls, S = claude_code slash calls, X = codex, H = hermes, last = last genuine use anywhere, chars = listing cost, deployed: cc claude_code, cx codex, hm hermes.

|   # | Skill                             | Total |   C |   S |   X |   H | Last used  | Created    | Tag                      | Deployed | Chars |
| --: | --------------------------------- | ----: | --: | --: | --: | --: | ---------- | ---------- | ------------------------ | -------- | ----: |
|   1 | planning-with-files               |   405 |   0 |   0 | 405 |   0 | 2026-07-10 | 2026-09-27 | planning                 | cc cx hm |   874 |
|   2 | mcp-builder                       |   217 |   0 |   0 | 217 |   0 | 2026-07-05 | 2026-09-27 | engineering              | cx hm    |   137 |
|   3 | config-doctor                     |   125 |   0 |   0 | 125 |   0 | 2026-09-07 | 2026-09-27 | operations               | cc cx hm |   439 |
|   4 | source-grounded-research          |   110 |  85 |   0 |  21 |   4 | 2026-12-15 | 2026-09-27 | research                 | cc cx hm |   515 |
|   5 | code-review                       |    77 |  40 |   0 |  37 |   0 | 2026-11-19 | 2026-09-27 | testing-review           | cc cx hm |   365 |
|   6 | test-pilot                        |    69 |   1 |   0 |  68 |   0 | 2026-12-07 | 2026-09-27 | testing-review           | cc cx hm |   268 |
|   7 | spec-aligner                      |    57 |  53 |   0 |   4 |   0 | 2026-11-16 | 2026-09-27 | testing-review           | cc cx hm |   385 |
|   8 | humanizer-zh                      |    53 |  41 |   0 |  12 |   0 | 2026-11-26 | 2026-09-27 | writing                  | cc cx hm |   235 |
|   9 | repo-cartographer                 |    50 |  32 |   0 |  18 |   0 | 2026-11-15 | 2026-09-27 | architecture             | cc cx hm |   513 |
|  10 | terminal-sense                    |    47 |   0 |   0 |  47 |   0 | 2026-09-28 | 2026-09-27 | operations               | cx       |    69 |
|  11 | humanizer                         |    45 |  45 |   0 |   0 |   0 | 2026-11-21 | 2026-10-01 | writing                  | cc cx hm |   442 |
|  12 | analysis-memo-writer              |    41 |  25 |   0 |  16 |   0 | 2026-11-19 | 2026-09-27 | writing                  | cc cx hm |   617 |
|  13 | worktree-guardian                 |    33 |  12 |   0 |  19 |   2 | 2026-12-14 | 2026-09-27 | operations               | cc cx hm |   331 |
|  14 | dependency-guard                  |    32 |  29 |   0 |   3 |   0 | 2026-12-10 | 2026-09-27 | security                 | cc cx hm |   766 |
|  15 | risk-register                     |    31 |   0 |   0 |  31 |   0 | 2026-07-09 | 2026-09-28 | operations               | cc cx hm |   466 |
|  16 | capability-admission              |    31 |   0 |   0 |  31 |   0 | 2026-07-10 | 2026-09-27 | agent-tooling            | cc cx hm |   248 |
|  17 | agent-reach                       |    30 |  27 |   0 |   1 |   2 | 2026-12-09 | 2026-09-30 | agent-tooling            | cc cx hm |   478 |
|  18 | owner-intent                      |    28 |  28 |   0 |   0 |   0 | 2026-12-20 | 2026-11-19 | agent-tooling            | cc cx hm |   561 |
|  19 | skill-stack-doctor                |    24 |   2 |   0 |  22 |   0 | 2026-12-20 | 2026-09-27 | agent-tooling            | cc cx hm |   286 |
|  20 | codex-thread-messaging            |    20 |  20 |   0 |   0 |   0 | 2026-12-11 | 2026-10-15 | agent-tooling            | cc       |   221 |
|  21 | codebase-design                   |    19 |  19 |   0 |   0 |   0 | 2026-12-20 | 2026-09-30 | architecture             | cc cx hm |   427 |
|  22 | answer-me-with-html               |    16 |  16 |   0 |   0 |   0 | 2026-12-18 | 2026-10-06 | design                   | cc cx hm |  1193 |
|  23 | automation-governance             |    15 |  13 |   0 |   2 |   0 | 2026-12-11 | 2026-09-27 | operations               | cc cx hm |   433 |
|  24 | agent-swarm                       |    15 |   0 |   0 |  15 |   0 | 2026-07-21 | 2026-09-30 | agent-tooling            | cc cx hm |   150 |
|  25 | manage-skills                     |    13 |   6 |   7 |   0 |   0 | 2026-12-21 | 2026-10-01 | agent-tooling            | cc cx hm |   760 |
|  26 | planning-and-task-breakdown       |    12 |  12 |   0 |   0 |   0 | 2026-12-01 | 2026-10-02 | planning                 | cc cx hm |   435 |
|  27 | cli-creator                       |    12 |   0 |   0 |  12 |   0 | 2026-07-10 | 2026-09-27 | engineering              | cx       |    66 |
|  28 | archify                           |    11 |   7 |   0 |   0 |   4 | 2026-12-15 | 2026-12-14 | architecture design      | cc cx hm |   726 |
|  29 | hindsight-coding-agent            |     9 |   5 |   0 |   0 |   4 | 2026-12-16 | 2026-09-30 | agent-tooling            | -        |     0 |
|  30 | writing-clearly-and-concisely     |     8 |   4 |   4 |   0 |   0 | 2026-11-21 | 2026-10-01 | writing                  | cc cx hm |   415 |
|  31 | knowledge-distillation-writer     |     7 |   0 |   0 |   7 |   0 | 2026-07-07 | 2026-09-27 | writing                  | cc cx hm |   507 |
|  32 | cli-anything                      |     7 |   1 |   4 |   0 |   2 | 2026-12-20 | 2026-12-20 | agent-tooling            | cc cx hm |   396 |
|  33 | improve-codebase-architecture     |     7 |   0 |   7 |   0 |   0 | slash only | 2026-09-30 | architecture             | cc       |   156 |
|  34 | hermes-agent                      |     7 |   0 |   0 |   0 |   7 | 2026-12-16 | 2026-10-12 | agent-tooling            | cc cx    |   141 |
|  35 | ui-ux-pro-max                     |     6 |   0 |   0 |   4 |   2 | 2026-09-30 | 2026-09-27 | design                   | cc cx hm |   651 |
|  36 | performance-optimization          |     6 |   6 |   0 |   0 |   0 | 2026-11-18 | 2026-10-02 | engineering              | cc cx hm |   603 |
|  37 | quant-research-writer             |     6 |   0 |   0 |   6 |   0 | 2026-07-09 | 2026-09-27 | writing                  | cc cx hm |   379 |
|  38 | improve-skill                     |     6 |   0 |   0 |   6 |   0 | 2026-07-04 | 2026-09-27 | agent-tooling            | cc cx hm |   366 |
|  39 | quant-experiment-admission        |     6 |   2 |   0 |   3 |   1 | 2026-11-26 | 2026-09-27 | data-quant               | cc cx hm |   327 |
|  40 | marketplace-inventory-router      |     6 |   0 |   0 |   6 |   0 | 2026-07-05 | 2026-09-27 | agent-tooling            | cx       |    83 |
|  41 | architecture-designer             |     5 |   0 |   0 |   0 |   5 | 2026-12-19 | 2026-12-18 | architecture             | cc cx hm |   689 |
|  42 | cua-driver                        |     5 |   5 |   0 |   0 |   0 | 2026-12-11 | 2026-10-02 | agent-tooling            | cc cx hm |   523 |
|  43 | hindsight-coding-agent-setup      |     5 |   2 |   0 |   0 |   3 | 2026-12-16 | 2026-11-29 | agent-tooling            | -        |     0 |
|  44 | git-history-backup                |     4 |   0 |   0 |   0 |   4 | 2026-12-16 | 2026-12-16 | operations               | cc cx hm |   217 |
|  45 | jupyter-notebook                  |     4 |   0 |   0 |   4 |   0 | 2026-07-03 | 2026-09-27 | data-quant               | cx       |    71 |
|  46 | market-data-contract-test         |     3 |   0 |   0 |   3 |   0 | 2026-07-09 | 2026-09-28 | testing-review           | cc cx hm |   377 |
|  47 | screenshot                        |     3 |   0 |   0 |   3 |   0 | 2026-07-03 | 2026-09-30 | productivity             | cc cx hm |   367 |
|  48 | domain-modeling                   |     3 |   3 |   0 |   0 |   0 | 2026-12-20 | 2026-09-30 | architecture             | cc cx hm |   313 |
|  49 | backup-and-restore-verification   |     3 |   0 |   0 |   0 |   3 | 2026-12-16 | 2026-12-16 | operations               | cc cx hm |   282 |
|  50 | omh-memory-curation               |     3 |   0 |   0 |   0 |   3 | 2026-12-17 | 2026-12-17 | agent-tooling            | hm       |    79 |
|  51 | migrate-to-codex                  |     3 |   0 |   0 |   3 |   0 | 2026-07-03 | 2026-09-27 | agent-tooling            | cx       |    71 |
|  52 | define-goal                       |     3 |   0 |   0 |   3 |   0 | 2026-07-07 | 2026-09-27 | planning                 | cx       |    66 |
|  53 | git-workflow-and-versioning       |     2 |   0 |   0 |   2 |   0 | 2026-10-12 | 2026-10-02 | operations               | cc cx hm |   814 |
|  54 | rust-anything                     |     2 |   2 |   0 |   0 |   0 | 2026-12-21 | 2026-12-20 | engineering              | cc cx hm |   800 |
|  55 | security-ownership-map            |     2 |   0 |   0 |   2 |   0 | 2026-07-03 | 2026-09-27 | security                 | cc cx hm |   715 |
|  56 | write-pr-description              |     2 |   2 |   0 |   0 |   0 | 2026-12-17 | 2026-12-15 | writing                  | cc cx hm |   645 |
|  57 | open-code-review                  |     2 |   2 |   0 |   0 |   0 | 2026-12-20 | 2026-09-30 | testing-review           | cc cx hm |   628 |
|  58 | hf-cli                            |     2 |   0 |   0 |   0 |   2 | 2026-12-16 | 2026-10-12 | machine-learning         | cc cx hm |   598 |
|  59 | data-cleaner                      |     2 |   0 |   0 |   2 |   0 | 2026-07-05 | 2026-09-27 | data-quant               | cc cx hm |   583 |
|  60 | security-best-practices           |     2 |   0 |   0 |   2 |   0 | 2026-07-10 | 2026-09-27 | security                 | cc cx hm |   571 |
|  61 | notion-meeting-prep               |     2 |   0 |   0 |   2 |   0 | 2026-07-04 | 2026-09-30 | productivity             | cc cx hm |   482 |
|  62 | literature-search-arxiv           |     2 |   0 |   0 |   0 |   2 | 2026-12-16 | 2026-10-12 | research                 | cc cx hm |   422 |
|  63 | accessibility-audit               |     2 |   1 |   0 |   0 |   1 | 2026-11-01 | 2026-09-27 | testing-review           | cc cx hm |   411 |
|  64 | review-router                     |     2 |   0 |   0 |   2 |   0 | 2026-07-04 | 2026-09-27 | testing-review           | cc cx hm |   330 |
|  65 | review-animations                 |     2 |   2 |   0 |   0 |   0 | 2026-10-19 | 2026-09-27 | media                    | cc cx hm |   327 |
|  66 | mermaid-design-review             |     2 |   1 |   0 |   0 |   1 | 2026-10-26 | 2026-09-27 | design                   | cc cx hm |   302 |
|  67 | knowledge-base                    |     2 |   0 |   0 |   2 |   0 | 2026-07-04 | 2026-09-30 | productivity             | cc cx hm |   298 |
|  68 | grilling                          |     2 |   2 |   0 |   0 |   0 | 2026-12-20 | 2026-12-15 | planning                 | cc cx hm |   293 |
|  69 | public-market-data-ingestion      |     2 |   0 |   0 |   2 |   0 | 2026-07-04 | 2026-09-27 | data-quant               | cc cx hm |   275 |
|  70 | mcporter                          |     2 |   0 |   0 |   0 |   2 | 2026-12-16 | 2026-10-12 | agent-tooling            | cc cx hm |   241 |
|  71 | blogwatcher                       |     2 |   0 |   0 |   0 |   2 | 2026-12-16 | 2026-10-12 | research                 | cc cx hm |   221 |
|  72 | openhue                           |     2 |   0 |   0 |   0 |   2 | 2026-12-16 | 2026-10-12 | operations               | cc cx hm |   194 |
|  73 | diagram-design                    |     1 |   1 |   0 |   0 |   0 | 2026-10-20 | 2026-10-14 | design                   | cc cx hm |  1161 |
|  74 | agentic-actions-auditor           |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | security                 | cc hm    |   679 |
|  75 | hermes-local-maintenance          |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | agent-tooling            | cc cx hm |   569 |
|  76 | gh                                |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | operations               | cc cx hm |   505 |
|  77 | notion-knowledge-capture          |     1 |   0 |   0 |   1 |   0 | 2026-07-04 | 2026-09-30 | productivity             | cc cx hm |   464 |
|  78 | data-lineage                      |     1 |   0 |   0 |   1 |   0 | 2026-07-04 | 2026-09-28 | data-quant               | cc cx hm |   462 |
|  79 | notion-spec-to-implementation     |     1 |   0 |   0 |   1 |   0 | 2026-07-03 | 2026-09-30 | planning                 | cc cx hm |   448 |
|  80 | migration-buddy                   |     1 |   0 |   0 |   1 |   0 | 2026-07-03 | 2026-09-27 | operations               | cc cx hm |   446 |
|  81 | openmontage                       |     1 |   1 |   0 |   0 |   0 | 2026-10-16 | 2026-10-02 | media                    | cc cx hm |   409 |
|  82 | convergence-engine                |     1 |   0 |   0 |   1 |   0 | 2026-10-07 | 2026-09-30 | agent-tooling            | cc cx hm |   396 |
|  83 | codebase-onboarding               |     1 |   0 |   0 |   0 |   1 | 2026-12-15 | 2026-12-15 | productivity             | cc cx hm |   344 |
|  84 | duckdb-docs                       |     1 |   1 |   0 |   0 |   0 | 2026-12-18 | 2026-12-16 | data-quant               | cc cx hm |   316 |
|  85 | query                             |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | data-quant               | cc cx hm |   290 |
|  86 | hindsight-server-operations       |     1 |   0 |   0 |   0 |   1 | 2026-12-17 | 2026-12-17 | agent-tooling operations | cc cx hm |   256 |
|  87 | playwright-cli                    |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | testing-review           | cc cx hm |   236 |
|  88 | local-model-ops                   |     1 |   0 |   0 |   0 |   1 | 2026-12-17 | 2026-12-17 | machine-learning         | cc cx hm |   204 |
|  89 | frontend-design                   |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | design                   | cx hm    |   145 |
|  90 | docx                              |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | productivity             | hm       |    64 |
|  91 | xlsx                              |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-12-16 | productivity             | hm       |    64 |
|  92 | pdf                               |     1 |   0 |   0 |   0 |   1 | 2026-12-16 | 2026-10-12 | productivity             | hm       |    56 |
|   - | ai-sdk                            |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | engineering              | cc cx hm |  1098 |
|   - | constraint-driven-development     |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | engineering              | cc cx hm |  1084 |
|   - | mobile-native                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   894 |
|   - | security-and-hardening            |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | security                 | cc cx hm |   783 |
|   - | framework-builder                 |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | planning                 | cc cx hm |   782 |
|   - | fireworks-tech-graph              |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-17 | design                   | cc cx hm |   768 |
|   - | spec-driven-development           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | planning                 | cc cx hm |   764 |
|   - | run-provenance                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | data-quant               | cc cx hm |   751 |
|   - | api-contract-guard                |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | architecture             | cc cx hm |   749 |
|   - | meeting-recap                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   677 |
|   - | animate-expo                      |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | media                    | cc cx hm |   676 |
|   - | doubt-driven-development          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | engineering              | cc cx hm |   676 |
|   - | spatial                           |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | data-quant               | cc cx hm |   664 |
|   - | reverse-engineer-anything         |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-15 | engineering              | cc cx hm |   649 |
|   - | interview-me                      |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | planning                 | cc cx hm |   638 |
|   - | documentation-and-adrs            |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | writing                  | cc cx hm |   633 |
|   - | write-swift                       |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | engineering              | cc cx hm |   632 |
|   - | data-context-setup                |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | data-quant               | cc cx hm |   625 |
|   - | open-code-review-delegate         |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-30 | testing-review           | cc cx hm |   621 |
|   - | obsidian-cli                      |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-10 | productivity             | cc cx hm |   620 |
|   - | improve-animations                |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | media                    | cc cx hm |   618 |
|   - | animate                           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | media                    | cc cx hm |   610 |
|   - | animation-vocabulary              |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | media                    | cc cx hm |   601 |
|   - | promptfoo-provider-setup          |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | agent-tooling            | cc cx hm |   600 |
|   - | evaluation-methodology            |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | agent-tooling            | cc cx hm |   590 |
|   - | apple-design                      |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   578 |
|   - | differential-review               |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | security testing-review  | cc hm    |   577 |
|   - | ask-sonner                        |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   570 |
|   - | data-department-work              |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-12 | data-quant planning      | cc cx hm |   561 |
|   - | find-animation-opportunities      |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | media                    | cc cx hm |   559 |
|   - | supply-chain-risk-auditor         |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | security                 | cc cx hm |   559 |
|   - | convert-file                      |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | data-quant               | cc cx hm |   543 |
|   - | s3-explore                        |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | data-quant               | cc cx hm |   540 |
|   - | incremental-implementation        |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | engineering              | cc cx hm |   538 |
|   - | emil-design-eng                   |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   537 |
|   - | web-design-reviewer               |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | design                   | cc cx hm |   535 |
|   - | browser-testing-with-devtools     |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | testing-review           | cc cx hm |   530 |
|   - | deprecation-and-migration         |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | operations               | cc cx hm |   526 |
|   - | observability-and-instrumentation |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | operations               | cc cx hm |   523 |
|   - | archify-pr                        |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-14 | engineering              | cc cx hm |   508 |
|   - | birdview                          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | architecture             | cc cx hm |   508 |
|   - | api-integration-specialist        |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | engineering              | cc cx hm |   506 |
|   - | remotion-to-hyperframes           |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   505 |
|   - | gpt-image-2-style-library         |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   502 |
|   - | source-driven-development         |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | engineering              | cc cx hm |   500 |
|   - | install-duckdb                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | data-quant               | cc cx hm |   497 |
|   - | frontend-ui-engineering           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   492 |
|   - | internal-comms                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-01 | writing                  | cc cx hm |   488 |
|   - | hyperframes-registry              |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   486 |
|   - | technical-writing                 |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   486 |
|   - | promptfoo-redteam-setup           |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | security                 | cc hm    |   474 |
|   - | media-use                         |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   458 |
|   - | find-skills                       |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-30 | agent-tooling            | cc cx hm |   453 |
|   - | notion-research-documentation     |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-30 | research                 | cc cx hm |   453 |
|   - | figma                             |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | design media             | cc cx hm |   451 |
|   - | promptfoo-redteam-run             |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | security                 | cc cx hm |   451 |
|   - | research-synthesis                |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   451 |
|   - | architecture-decision-records     |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   450 |
|   - | documenting-legacy-codebases      |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   446 |
|   - | canvas-design                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-01 | design                   | cc cx hm |   445 |
|   - | shipping-and-launch               |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | operations               | cc cx hm |   445 |
|   - | style-sampling                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   445 |
|   - | api-and-interface-design          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | architecture             | cc cx hm |   440 |
|   - | hyperframes                       |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   438 |
|   - | obsidian-bases                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | productivity             | cc cx hm |   430 |
|   - | obsidian-markdown                 |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-10 | productivity             | cc cx hm |   430 |
|   - | reverse-any-video                 |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   427 |
|   - | slideshow                         |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   423 |
|   - | theme-factory                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-01 | design                   | cc cx hm |   418 |
|   - | refactor-plan                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | engineering              | cc cx hm |   415 |
|   - | promptfoo-evals                   |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | agent-tooling            | cc cx hm |   414 |
|   - | writing-postmortems               |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   410 |
|   - | diagnose-ci-failures              |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | operations               | cc cx hm |   396 |
|   - | writing-runbooks                  |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   394 |
|   - | hallmark                          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   393 |
|   - | ci-cd-and-automation              |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | operations               | cc cx hm |   384 |
|   - | ship-checklist                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-27 | operations               | cc cx hm |   376 |
|   - | writing-issues                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   375 |
|   - | threat-mitigation-mapping         |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | security                 | cc cx hm |   373 |
|   - | context-engineering               |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | agent-tooling            | cc cx hm |   372 |
|   - | read-file                         |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | data-quant               | cc cx hm |   367 |
|   - | attach-db                         |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | data-quant               | cc cx hm |   366 |
|   - | stride-analysis-patterns          |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | security                 | cc cx hm |   358 |
|   - | ce-handoff                        |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | agent-tooling            | cc cx hm |   344 |
|   - | archify-review                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-14 | testing-review           | cc cx hm |   343 |
|   - | gh-address-comments               |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-27 | operations               | cc cx hm |   342 |
|   - | pick-ui-library                   |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   333 |
|   - | writing-changelogs                |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | writing                  | cc cx hm |   326 |
|   - | i-have-adhd                       |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-30 | productivity             | cc cx    |   321 |
|   - | prototype                         |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | design                   | cc cx hm |   319 |
|   - | cli-hub-meta-skill                |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-05 | agent-tooling            | cc cx hm |   314 |
|   - | hyperframes-cli                   |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-17 | media                    | cc cx hm |   300 |
|   - | risk-aging-review                 |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-27 | operations               | cc cx hm |   291 |
|   - | screenshot-qa                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-09-27 | testing-review           | cc cx hm |   287 |
|   - | node-inspect-debugger             |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | operations               | cc cx hm |   265 |
|   - | agent-merge-conflict-arbiter      |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | agent-tooling            | cc cx hm |   251 |
|   - | xurl                              |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | research                 | cc cx hm |   251 |
|   - | apple-reminders                   |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | productivity             | cc cx hm |   248 |
|   - | python-debugpy                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | operations               | cc cx hm |   246 |
|   - | apple-notes                       |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | productivity             | cc cx hm |   240 |
|   - | himalaya                          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | productivity             | cc cx hm |   238 |
|   - | read-memories                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | agent-tooling            | cc       |   237 |
|   - | songsee                           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | media                    | cc cx hm |   225 |
|   - | spike                             |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | planning                 | cc cx hm |   223 |
|   - | creative-ideation                 |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | planning                 | cc cx hm |   220 |
|   - | show-me                           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-01 | design                   | cc cx    |   194 |
|   - | remotion-best-practices           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-01 | media                    | cc cx hm |   186 |
|   - | github                            |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | operations               | cc cx    |   167 |
|   - | code-review-and-quality           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | testing-review           | cx hm    |   161 |
|   - | code-simplification               |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | engineering              | cx hm    |   153 |
|   - | using-agent-skills                |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | agent-tooling            | cx hm    |   151 |
|   - | weekly-review-planning            |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | planning                 | hm       |    78 |
|   - | codex-memory-curator              |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-15 | agent-tooling            | cx       |    75 |
|   - | pptx-generator                    |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-01 | productivity             | hm       |    74 |
|   - | pptx                              |     0 |   0 |   0 |   0 |   0 | -          | 2026-12-16 | productivity             | hm       |    64 |
|   - | baoyu-infographic                 |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | design                   | -        |     0 |
|   - | blocked-page-recovery             |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | research                 | -        |     0 |
|   - | claude-design                     |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | design                   | -        |     0 |
|   - | competitor-news-monitor           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | research                 | -        |     0 |
|   - | document-to-action-items          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | planning                 | -        |     0 |
|   - | dogfood                           |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | testing-review           | -        |     0 |
|   - | email-inbox-triage                |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | productivity             | -        |     0 |
|   - | grounded-citations                |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | research                 | -        |     0 |
|   - | hermes-agent-skill-authoring      |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | agent-tooling            | -        |     0 |
|   - | idea-refine                       |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-02 | planning                 | -        |     0 |
|   - | inspecting-hermes-desktop-dom     |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | operations               | -        |     0 |
|   - | llm-wiki                          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | productivity             | -        |     0 |
|   - | meeting-action-items              |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | planning                 | -        |     0 |
|   - | opencode                          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | agent-tooling            | -        |     0 |
|   - | popular-web-designs               |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | design                   | -        |     0 |
|   - | product-price-monitor             |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | research                 | -        |     0 |
|   - | sdlc-review                       |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | testing-review           | -        |     0 |
|   - | songwriting-and-ai-music          |     0 |   0 |   0 |   0 |   0 | -          | 2026-10-12 | media                    | -        |     0 |

## Removal recommendation

Nothing was removed or undeployed. "Undeploy" removes the skill from the harness listings (and keeps the library copy, reversible with `skills deploy`); "remove" also deletes the library copy and its source record. All tiers assume a change to all three harnesses unless a harness is named.

### Tier 1 — undeploy from all three harnesses (recommended now)

67 skills with zero genuine invocation ever, created on or before 2026-12-13 (so at least 8 days and mostly 2.5 months of history), currently deployed. 30,164 chars (20,562 claude_code, 4,684 codex, 4,918 hermes), about 7.5k tokens; 34% of the listing cost. All are upstream or imported skills with a source record, so undeploying loses no library copy.

`ai-sdk`, `constraint-driven-development`, `mobile-native`, `security-and-hardening`, `fireworks-tech-graph`, `spec-driven-development`, `animate-expo`, `doubt-driven-development`, `reverse-engineer-anything`, `interview-me`, `documentation-and-adrs`, `write-swift`, `open-code-review-delegate`, `obsidian-cli`, `improve-animations`, `animate`, `animation-vocabulary`, `apple-design`, `ask-sonner`, `data-department-work`, `find-animation-opportunities`, `incremental-implementation`, `emil-design-eng`, `browser-testing-with-devtools`, `deprecation-and-migration`, `observability-and-instrumentation`, `birdview`, `gpt-image-2-style-library`, `source-driven-development`, `frontend-ui-engineering`, `internal-comms`, `find-skills`, `notion-research-documentation`, `canvas-design`, `shipping-and-launch`, `api-and-interface-design`, `obsidian-markdown`, `theme-factory`, `hallmark`, `ci-cd-and-automation`, `ship-checklist`, `context-engineering`, `gh-address-comments`, `pick-ui-library`, `i-have-adhd`, `prototype`, `cli-hub-meta-skill`, `risk-aging-review`, `screenshot-qa`, `node-inspect-debugger`, `agent-merge-conflict-arbiter`, `xurl`, `apple-reminders`, `python-debugpy`, `apple-notes`, `himalaya`, `songsee`, `spike`, `creative-ideation`, `show-me`, `remotion-best-practices`, `github`, `code-review-and-quality`, `code-simplification`, `using-agent-skills`, `weekly-review-planning`, `pptx-generator`

### Tier 2 — undeploy from all three harnesses, or keep codex-only for the three June–September heavy ones (recommended now)

29 skills last used on or before 2026-09-30: 26 only in July 2026, 3 in September (config-doctor 09-07, terminal-sense 09-28, ui-ux-pro-max 09-30), none used on claude_code or hermes except ui-ux-pro-max (hermes 2). 10,461 chars (6,602 claude_code, 2,100 codex, 1,759 hermes), about 2.6k tokens. planning-with-files (405, last 07-10) and mcp-builder (217, last 07-05) are the July codex burst; if they should stay reachable, deploy them to codex only, which cuts their combined cost from 1,011 to 140 chars.

`planning-with-files`, `security-ownership-map`, `ui-ux-pro-max`, `data-cleaner`, `security-best-practices`, `knowledge-distillation-writer`, `notion-meeting-prep`, `risk-register`, `notion-knowledge-capture`, `data-lineage`, `notion-spec-to-implementation`, `migration-buddy`, `config-doctor`, `quant-research-writer`, `market-data-contract-test`, `screenshot`, `improve-skill`, `review-router`, `knowledge-base`, `public-market-data-ingestion`, `capability-admission`, `agent-swarm`, `mcp-builder`, `marketplace-inventory-router`, `jupyter-notebook`, `migrate-to-codex`, `terminal-sense`, `cli-creator`, `define-goal`

### Tier 3 — decide at 2027-01-17 (do not judge yet)

48 skills created 2026-12-14 to 12-20 with zero genuine use, deployed to three harnesses. 22,081 chars (15,425 claude_code, 3,145 codex, 3,511 hermes), about 5.5k tokens; the largest single block. They are 1 to 7 days old. Recommend reviewing them with the same query on 2027-01-17, the date the 18 candidate skills already carry; any still at zero then go through Tier 1. If the listing overflows the 2% budget before then, Claude Code drops descriptions of the least-invoked skills first, which are these.

### Tier 4 — candidate pool (18 skills, no cost)

Undeployed, zero listing cost, already in `evals/evidence.json` with review date 2027-01-17. No action needed for context; decide deploy or remove at that review.

### Tier 5 — low use (1 to 3 calls), keep unless a harness trim applies

32 skills, 12,264 chars. Most were created 12-15 to 12-21 or used in December (the audit and acceptance sessions), so they stay. The ones with an older profile are: `diagram-design` (total 1, last 2026-10-20, 1161 chars), `git-workflow-and-versioning` (total 2, last 2026-10-12, 814 chars), `accessibility-audit` (total 2, last 2026-11-01, 411 chars), `openmontage` (total 1, last 2026-10-16, 409 chars), `convergence-engine` (total 1, last 2026-10-07, 396 chars), `review-animations` (total 2, last 2026-10-19, 327 chars), `mermaid-design-review` (total 2, last 2026-10-26, 302 chars). Watch them at the 2027-01-17 review too.

### Harness narrowing (independent of tiers)

Many skills are deployed to three harnesses but used on one. Among the 31 active and 32 low-use skills, 23 active and 28 low-use skills are deployed somewhere they were never invoked; deploying each only where it is used saves 3,052 + 6,558 = 9,610 chars (about 2.4k tokens) while keeping every recently used skill. hermes-agent is deployed to claude_code and codex but used only on hermes (7); codex-thread-messaging and improve-codebase-architecture are already claude_code-only.
