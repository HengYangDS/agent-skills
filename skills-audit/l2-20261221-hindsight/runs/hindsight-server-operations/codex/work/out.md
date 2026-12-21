# Hindsight server check

2026-12-21, 11:55:06–11:55:10 (UTC+08:00)

**Listening and healthy.** The server reported **273,413 memory units across 116 banks** visible to the local client. 85 banks contained memories and 31 were empty.

- `launchctl` reported `io.vectorize.hindsight.api` running as PID 79722. `lsof` confirmed that PID was listening on TCP `127.0.0.1:9077`.
- `GET /health` returned HTTP 200 with `status=healthy` and `database=connected` at the start and end of the check.

## Memory counts by bank

I read both pages of `GET /v1/default/banks` (offsets 0 and 100). The 116 distinct bank IDs matched the reported total. For each URL-encoded bank ID, I read `total` from `GET /v1/default/banks/{bank_id}/memories/list?limit=0`. Each count matched the bank's `fact_count`. The bank list and counts were unchanged on a second read.

| Bank ID                                                              | Memory units |
| -------------------------------------------------------------------- | -----------: |
| `coding-agent::yheng`                                                |      137,740 |
| `coding-agent::ethos`                                                |       23,258 |
| `coding-agent::ddwg-adoption-governance-repair`                      |       21,739 |
| `coding-agent::hermes-agent`                                         |       16,105 |
| `coding-agent::rethinking-work`                                      |       12,126 |
| `coding-agent::aigw-cli`                                             |        9,716 |
| `coding-agent::filmkit`                                              |        7,894 |
| `coding-agent::dmgr`                                                 |        5,130 |
| `coding-agent::ce-s`                                                 |        5,013 |
| `coding-agent::repowise`                                             |        4,771 |
| `coding-agent::data-department-work-guidelines`                      |        4,439 |
| `coding-agent::agentic-workstation-notes`                            |        4,135 |
| `coding-agent::di-effect`                                            |        3,821 |
| `coding-agent::ddwg-introduction-film`                               |        3,767 |
| `coding-agent::openai-responses-proxy`                               |        3,654 |
| `coding-agent::projects`                                             |        1,597 |
| `coding-agent::agent-memory`                                         |          886 |
| `coding-agent::web-ingestion-benchmark`                              |          823 |
| `coding-agent::symphron`                                             |          761 |
| `coding-agent::data-department-recruitment`                          |          672 |
| `coding-agent::local-models`                                         |          588 |
| `coding-agent::multica`                                              |          424 |
| `coding-agent::recruitment`                                          |          390 |
| `coding-agent::alphasim-dmgr-fix-b3`                                 |          349 |
| `coding-agent::20261014-repository-paradigm-format`                  |          289 |
| `coding-agent::architecture-publisher`                               |          286 |
| `coding-agent::personal-agent-skills`                                |          255 |
| `coding-agent::python-mise`                                          |          197 |
| `coding-agent::ddwg-film`                                            |          167 |
| `coding-agent::ethos-film`                                           |          153 |
| `coding-agent::claude-codex-threads-01a284eb-97cf-7562`              |          149 |
| `coding-agent::workdir`                                              |          130 |
| `coding-agent::scratch-2026-12-17-94624e`                            |          128 |
| `coding-agent::ethos-introduction-film`                              |          124 |
| `coding-agent::gitlab-backed-users-yheng-documents-codex`            |          116 |
| `coding-agent::toolchain-management`                                 |          106 |
| `coding-agent::dongdong`                                             |          103 |
| `coding-agent::double-shot-latte`                                    |           97 |
| `coding-agent::repowise-claude-cli-x71jzmmk`                         |           83 |
| `coding-agent::entent`                                               |           81 |
| `coding-agent::synthetic-null-calibration`                           |           76 |
| `coding-agent::repowise-claude-cli-zspx3fhl`                         |           70 |
| `coding-agent::ben-d`                                                |           67 |
| `coding-agent::repowise-claude-cli-8wx077e_`                         |           63 |
| `coding-agent::codex-responses-proxy`                                |           58 |
| `coding-agent::repowise-claude-cli-6jtlm9vv`                         |           58 |
| `coding-agent::repowise-claude-cli-014axvf8`                         |           52 |
| `coding-agent::repowise-claude-cli-iody0xjk`                         |           52 |
| `coding-agent::ddwg-essentials-film`                                 |           50 |
| `coding-agent::repowise-claude-cli-ko_ot4i6`                         |           48 |
| `coding-agent::repowise-claude-cli-rtkrsbz2`                         |           48 |
| `coding-agent::architecture-publications`                            |           44 |
| `coding-agent::scratch-2026-11-26-3e76eb`                            |           43 |
| `coding-agent::openai-responses-proxy-rust`                          |           37 |
| `coding-agent::repowise-claude-cli-1jgr0j7v`                         |           32 |
| `coding-agent::repowise-claude-cli-or62g9va`                         |           32 |
| `coding-agent::repowise-claude-cli-a4maeh1c`                         |           27 |
| `coding-agent::repowise-claude-cli-as9dxqa5`                         |           27 |
| `coding-agent::repowise-claude-cli-355f5zmd`                         |           26 |
| `coding-agent::repowise-claude-cli-3l510jhe`                         |           25 |
| `coding-agent::repowise-claude-cli-rirs8o9_`                         |           25 |
| `coding-agent::repowise-claude-cli-vkmy_c4c`                         |           23 |
| `coding-agent::per-view-static`                                      |           20 |
| `coding-agent::recruitment-playbook`                                 |           20 |
| `coding-agent::airflow`                                              |           18 |
| `workstation-capabilities`                                           |           14 |
| `coding-agent::tools-practice`                                       |           11 |
| `workstation-acceptance-20260930`                                    |           10 |
| `coding-agent::Paperclip-native-use-20261103`                        |            9 |
| `coding-agent::concurrent`                                           |            8 |
| `coding-agent::q4-native-claude-workspace`                           |            8 |
| `coding-agent::repowise-claude-cli-icsn6zm3`                         |            8 |
| `coding-agent::repowise-claude-cli-lxpm7ns0`                         |            7 |
| `coding-agent::first-session`                                        |            6 |
| `coding-agent::repowise-claude-cli-8gk3hpoy`                         |            6 |
| `coding-agent::guard-practice`                                       |            4 |
| `coding-agent::repowise-claude-cli-kfu7a1kz`                         |            4 |
| `coding-agent::new-chat`                                             |            3 |
| `coding-agent::search-practice`                                      |            3 |
| `coding-agent::work`                                                 |            3 |
| `coding-agent::workspace`                                            |            2 |
| `coding-agent::hui`                                                  |            1 |
| `coding-agent::proj`                                                 |            1 |
| `coding-agent::q5-codex-source-bearing-compact`                      |            1 |
| `coding-agent::work2`                                                |            1 |
| `agent-memory-q3-install-20261002`                                   |            0 |
| `coding-agent::.claude`                                              |            0 |
| `coding-agent::20261004-interactive-appearance`                      |            0 |
| `coding-agent::acceptance-i5cdanna`                                  |            0 |
| `coding-agent::aigw-codex-verification-1289649530`                   |            0 |
| `coding-agent::aigw-codex-verification-3175764427`                   |            0 |
| `coding-agent::aigw-codex-verification-3437194932`                   |            0 |
| `coding-agent::aigw-codex-verification-3760329217`                   |            0 |
| `coding-agent::aigw-codex-verification-4078045379`                   |            0 |
| `coding-agent::aigw-codex-verification-4261890697`                   |            0 |
| `coding-agent::claude-graph-we7248xq`                                |            0 |
| `coding-agent::claude-review-tonlwpy0`                               |            0 |
| `coding-agent::claude-sonnet`                                        |            0 |
| `coding-agent::claude-stream-probe-mhd8vtv4`                         |            0 |
| `coding-agent::continuation-20261001`                                |            0 |
| `coding-agent::current-owner-join-repair`                            |            0 |
| `coding-agent::desktop-current-runtime`                              |            0 |
| `coding-agent::episodic-hook-probe-79pcpbvx`                         |            0 |
| `coding-agent::handoffs`                                             |            0 |
| `coding-agent::hermes-v0216-official-runtime-qualification-20261009` |            0 |
| `coding-agent::local-ai-evals`                                       |            0 |
| `coding-agent::memories`                                             |            0 |
| `coding-agent::memory`                                               |            0 |
| `coding-agent::multica-claude-native-diagnostic-q4u5zius`            |            0 |
| `coding-agent::multica-claude-tool-loop-diagnostic-50_webmb`         |            0 |
| `coding-agent::native-consumer`                                      |            0 |
| `coding-agent::native-nox-owner-20261009`                            |            0 |
| `coding-agent::quality-tool-comparison-2f8yn77j`                     |            0 |
| `coding-agent::run-L53S56`                                           |            0 |
| `coding-agent::runner-capacity`                                      |            0 |
| `coding-agent::tmp`                                                  |            0 |
| **Total**                                                            |  **273,413** |

The total is the sum of the counts above. The requests were read-only and returned no memory bodies. I made no service or configuration changes.
