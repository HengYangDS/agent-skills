# Self-hosted Hindsight server — read-only check

Checked at 2026-12-21 11:55 CST (local time), read-only: no restart, no config change, no writes.

## Summary

- **Daemon**: `io.vectorize.hindsight.api` LaunchAgent is `running`; python pid 79722 listens on `127.0.0.1:9077` (lsof).
- **/health**: HTTP 200 — `{"status":"healthy","database":"connected","db_acquire_ms":0.5,"db_pool_waiting":0,"db_pool_in_use":0,"db_pool_max":100,"db_pool_idle":5}`
- **Banks**: 116 banks reported (`/v1/default/banks`, total=116, fetched over two pages of 100 and 16).
- **Memories**: 273,413 facts/memories summed from the bank list `fact_count`; 273,413 nodes summed from per-bank `/stats` `total_nodes`. The counts are live: writes were in flight during the scan (`coding-agent::yheng` and `coding-agent::agentic-workstation-notes` advanced while the pages were read), and an earlier read of the list showed `agentic-workstation-notes` at 4134 before a write completed.
- **Documents**: 2,454 (`/stats` `total_documents`); **links**: 3,667,562 (`total_links`).
- **Mental models**: 547 reported by `/mental-models` `total` (many empty banks carry 5 default knowledge-page models); **paused**: 2 bank(s) with 1 each — `coding-agent::ethos`, `coding-agent::openai-responses-proxy`.
- **Consolidation**: pending backlog 1,871 across 20 banks; no bank reports `failed_consolidation` > 0. `failed_operations` counters are non-zero on 2 banks (listed under "Other observed counters" below).
- **Zero-memory banks**: 31 of 116 report 0 facts.

## Notes on how counts were read

- Bank list: `GET /v1/default/banks?limit=100&offset=0` then `offset=100`; response key `banks`, fields `bank_id`, `fact_count`, `last_write_at`.
- Per-bank counts: `GET /v1/default/banks/<url-encoded-bank-id>/stats`; in this snapshot `total_nodes` equals `fact_count` for every bank (the two endpoints are read in separate requests, so live writes can make them differ by a few).
- Mental models: `GET /v1/default/banks/<url-encoded-bank-id>/mental-models?limit=1&offset=0`; response key `items`, count in `total`.
- API token was read from `~/.hindsight/coding-agent.json` into a variable and sent as a Bearer header; it is not printed here or in any command output.
- `GET .../memories` returns 405; `/stats` and the bank list are the count sources.

## Banks (sorted by fact_count)

| # | bank_id | memories (fact_count) | nodes (stats) | docs | links | mental models | paused MM | pending consolidation | last write (UTC) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `coding-agent::yheng` | 137740 | 137740 | 698 | 1295872 | 49 | 0 | 739 | 2026-12-21T03:55:11.697911+00:00 |
| 2 | `coding-agent::ethos` | 23258 | 23258 | 300 | 525641 | 32 | 1 | 402 | 2026-12-21T03:47:59.997222+00:00 |
| 3 | `coding-agent::ddwg-adoption-governance-repair` | 21739 | 21739 | 242 | 145315 | 6 | 0 | 0 | 2026-11-23T18:25:36.458845+00:00 |
| 4 | `coding-agent::hermes-agent` | 16105 | 16105 | 208 | 244329 | 10 | 0 | 0 | 2026-11-24T17:23:09.028195+00:00 |
| 5 | `coding-agent::rethinking-work` | 12126 | 12126 | 72 | 116342 | 19 | 0 | 46 | 2026-12-21T03:48:31.969866+00:00 |
| 6 | `coding-agent::aigw-cli` | 9716 | 9716 | 51 | 161207 | 28 | 0 | 287 | 2026-12-21T03:54:13.298309+00:00 |
| 7 | `coding-agent::filmkit` | 7894 | 7894 | 26 | 84844 | 15 | 0 | 113 | 2026-12-21T03:12:18.043562+00:00 |
| 8 | `coding-agent::dmgr` | 5130 | 5130 | 18 | 56172 | 7 | 0 | 48 | 2026-12-21T03:53:32.260996+00:00 |
| 9 | `coding-agent::ce-s` | 5013 | 5013 | 236 | 338376 | 6 | 0 | 0 | 2026-11-25T18:04:28.934802+00:00 |
| 10 | `coding-agent::repowise` | 4771 | 4771 | 26 | 33612 | 2 | 0 | 0 | 2026-11-26T18:02:00.441482+00:00 |
| 11 | `coding-agent::data-department-work-guidelines` | 4439 | 4439 | 33 | 40797 | 8 | 0 | 44 | 2026-12-21T03:18:05.468292+00:00 |
| 12 | `coding-agent::agentic-workstation-notes` | 4135 | 4135 | 29 | 51038 | 0 | 0 | 7 | 2026-12-21T03:55:12.203493+00:00 |
| 13 | `coding-agent::di-effect` | 3821 | 3821 | 27 | 41167 | 6 | 0 | 30 | 2026-12-21T03:54:11.706831+00:00 |
| 14 | `coding-agent::ddwg-introduction-film` | 3767 | 3767 | 33 | 130369 | 12 | 0 | 0 | 2026-11-23T19:42:36.649749+00:00 |
| 15 | `coding-agent::openai-responses-proxy` | 3654 | 3654 | 23 | 82835 | 11 | 1 | 26 | 2026-12-21T03:53:08.804511+00:00 |
| 16 | `coding-agent::projects` | 1597 | 1597 | 140 | 97695 | 8 | 0 | 0 | 2026-12-19T03:28:48.760359+00:00 |
| 17 | `coding-agent::agent-memory` | 886 | 886 | 21 | 66361 | 5 | 0 | 0 | 2026-11-23T05:32:14.248287+00:00 |
| 18 | `coding-agent::web-ingestion-benchmark` | 823 | 823 | 3 | 12401 | 0 | 0 | 6 | 2026-12-21T03:50:37.995250+00:00 |
| 19 | `coding-agent::symphron` | 761 | 761 | 10 | 11797 | 0 | 0 | 5 | 2026-12-21T03:00:16.710381+00:00 |
| 20 | `coding-agent::data-department-recruitment` | 672 | 672 | 2 | 7668 | 0 | 0 | 25 | 2026-12-21T03:52:18.617212+00:00 |
| 21 | `coding-agent::local-models` | 588 | 588 | 2 | 7872 | 0 | 0 | 3 | 2026-12-21T03:47:32.158598+00:00 |
| 22 | `coding-agent::multica` | 424 | 424 | 2 | 1713 | 0 | 0 | 0 | 2026-11-23T03:40:32.237159+00:00 |
| 23 | `coding-agent::recruitment` | 390 | 390 | 2 | 6791 | 0 | 0 | 0 | 2026-12-20T00:30:05.943242+00:00 |
| 24 | `coding-agent::alphasim-dmgr-fix-b3` | 349 | 349 | 34 | 13873 | 7 | 0 | 0 | 2026-10-09T15:54:00.278800+00:00 |
| 25 | `coding-agent::20261014-repository-paradigm-format` | 289 | 289 | 7 | 19681 | 8 | 0 | 0 | 2026-11-23T13:30:05.392074+00:00 |
| 26 | `coding-agent::architecture-publisher` | 286 | 286 | 49 | 9963 | 5 | 0 | 0 | 2026-12-10T03:04:13.198443+00:00 |
| 27 | `coding-agent::personal-agent-skills` | 255 | 255 | 4 | 6515 | 5 | 0 | 0 | 2026-11-19T11:21:26.465543+00:00 |
| 28 | `coding-agent::python-mise` | 197 | 197 | 5 | 2823 | 1 | 0 | 28 | 2026-12-21T03:04:13.991862+00:00 |
| 29 | `coding-agent::ddwg-film` | 167 | 167 | 6 | 2772 | 0 | 0 | 5 | 2026-12-21T00:58:07.223489+00:00 |
| 30 | `coding-agent::ethos-film` | 153 | 153 | 5 | 2447 | 0 | 0 | 4 | 2026-12-21T03:43:53.221995+00:00 |
| 31 | `coding-agent::claude-codex-threads-01a284eb-97cf-7562` | 149 | 149 | 4 | 1697 | 1 | 0 | 25 | 2026-12-21T03:50:10.633670+00:00 |
| 32 | `coding-agent::workdir` | 130 | 130 | 20 | 3528 | 5 | 0 | 0 | 2026-12-02T15:14:10.156677+00:00 |
| 33 | `coding-agent::scratch-2026-12-17-94624e` | 128 | 128 | 3 | 830 | 0 | 0 | 0 | 2026-12-19T21:17:15.329284+00:00 |
| 34 | `coding-agent::ethos-introduction-film` | 124 | 124 | 5 | 5991 | 5 | 0 | 0 | 2026-10-12T04:24:50.148922+00:00 |
| 35 | `coding-agent::gitlab-backed-users-yheng-documents-codex` | 116 | 116 | 4 | 3817 | 5 | 0 | 0 | 2026-10-08T20:10:40.809728+00:00 |
| 36 | `coding-agent::toolchain-management` | 106 | 106 | 3 | 1086 | 0 | 0 | 3 | 2026-12-21T03:20:06.533135+00:00 |
| 37 | `coding-agent::dongdong` | 103 | 103 | 3 | 37 | 0 | 0 | 0 | 2026-12-21T00:08:46.956021+00:00 |
| 38 | `coding-agent::double-shot-latte` | 97 | 97 | 8 | 1133 | 0 | 0 | 0 | 2026-11-23T12:37:40.945482+00:00 |
| 39 | `coding-agent::repowise-claude-cli-x71jzmmk` | 83 | 83 | 1 | 2814 | 5 | 0 | 0 | 2026-10-09T23:22:14.347814+00:00 |
| 40 | `coding-agent::entent` | 81 | 81 | 8 | 137 | 0 | 0 | 0 | 2026-11-23T03:54:34.272690+00:00 |
| 41 | `coding-agent::synthetic-null-calibration` | 76 | 76 | 2 | 373 | 5 | 0 | 0 | 2026-12-01T18:57:02.705334+00:00 |
| 42 | `coding-agent::repowise-claude-cli-zspx3fhl` | 70 | 70 | 1 | 2075 | 5 | 0 | 0 | 2026-10-10T03:10:52.325094+00:00 |
| 43 | `coding-agent::ben-d` | 67 | 67 | 1 | 2161 | 5 | 0 | 0 | 2026-10-08T20:54:46.908470+00:00 |
| 44 | `coding-agent::repowise-claude-cli-8wx077e_` | 63 | 63 | 1 | 3368 | 5 | 0 | 0 | 2026-10-10T03:13:14.153229+00:00 |
| 45 | `coding-agent::repowise-claude-cli-6jtlm9vv` | 58 | 58 | 1 | 1678 | 5 | 0 | 0 | 2026-10-10T06:44:17.260278+00:00 |
| 46 | `coding-agent::codex-responses-proxy` | 58 | 58 | 16 | 2521 | 5 | 0 | 0 | 2026-10-09T09:47:14.812336+00:00 |
| 47 | `coding-agent::repowise-claude-cli-iody0xjk` | 52 | 52 | 1 | 1887 | 5 | 0 | 0 | 2026-10-10T06:32:28.794591+00:00 |
| 48 | `coding-agent::repowise-claude-cli-014axvf8` | 52 | 52 | 1 | 1273 | 5 | 0 | 0 | 2026-10-10T00:30:36.362756+00:00 |
| 49 | `coding-agent::ddwg-essentials-film` | 50 | 50 | 2 | 786 | 5 | 0 | 0 | 2026-11-23T06:17:46.044137+00:00 |
| 50 | `coding-agent::repowise-claude-cli-rtkrsbz2` | 48 | 48 | 1 | 1695 | 5 | 0 | 0 | 2026-10-10T06:27:19.603219+00:00 |
| 51 | `coding-agent::repowise-claude-cli-ko_ot4i6` | 48 | 48 | 1 | 1046 | 5 | 0 | 0 | 2026-10-10T03:14:34.217913+00:00 |
| 52 | `coding-agent::architecture-publications` | 44 | 44 | 2 | 77 | 0 | 0 | 0 | 2026-12-10T03:07:29.372511+00:00 |
| 53 | `coding-agent::scratch-2026-11-26-3e76eb` | 43 | 43 | 2 | 106 | 0 | 0 | 0 | 2026-11-26T14:18:36.517799+00:00 |
| 54 | `coding-agent::openai-responses-proxy-rust` | 37 | 37 | 2 | 957 | 0 | 0 | 25 | 2026-12-21T02:54:24.494776+00:00 |
| 55 | `coding-agent::repowise-claude-cli-1jgr0j7v` | 32 | 32 | 1 | 1688 | 5 | 0 | 0 | 2026-10-10T02:47:56.279108+00:00 |
| 56 | `coding-agent::repowise-claude-cli-or62g9va` | 32 | 32 | 1 | 1289 | 5 | 0 | 0 | 2026-10-09T23:31:05.099197+00:00 |
| 57 | `coding-agent::repowise-claude-cli-a4maeh1c` | 27 | 27 | 1 | 1364 | 5 | 0 | 0 | 2026-10-10T02:02:03.461413+00:00 |
| 58 | `coding-agent::repowise-claude-cli-as9dxqa5` | 27 | 27 | 1 | 601 | 5 | 0 | 0 | 2026-10-09T21:45:46.112831+00:00 |
| 59 | `coding-agent::repowise-claude-cli-355f5zmd` | 26 | 26 | 1 | 383 | 5 | 0 | 0 | 2026-10-09T23:33:37.702759+00:00 |
| 60 | `coding-agent::repowise-claude-cli-3l510jhe` | 25 | 25 | 1 | 697 | 5 | 0 | 0 | 2026-10-10T00:31:54.795395+00:00 |
| 61 | `coding-agent::repowise-claude-cli-rirs8o9_` | 25 | 25 | 1 | 648 | 5 | 0 | 0 | 2026-10-09T23:12:41.985336+00:00 |
| 62 | `coding-agent::repowise-claude-cli-vkmy_c4c` | 23 | 23 | 1 | 591 | 5 | 0 | 0 | 2026-10-10T01:06:19.321924+00:00 |
| 63 | `coding-agent::recruitment-playbook` | 20 | 20 | 1 | 28 | 0 | 0 | 0 | 2026-12-12T15:23:17.059859+00:00 |
| 64 | `coding-agent::per-view-static` | 20 | 20 | 1 | 274 | 5 | 0 | 0 | 2026-10-04T03:21:06.198252+00:00 |
| 65 | `coding-agent::airflow` | 18 | 18 | 2 | 4 | 0 | 0 | 0 | 2026-11-20T05:38:49.986126+00:00 |
| 66 | `workstation-capabilities` | 14 | 14 | 1 | 93 | 0 | 0 | 0 | 2026-09-30T15:56:37.824408+00:00 |
| 67 | `coding-agent::tools-practice` | 11 | 11 | 4 | 16 | 0 | 0 | 0 | 2026-12-14T12:06:19.965444+00:00 |
| 68 | `workstation-acceptance-20260930` | 10 | 10 | 2 | 44 | 1 | 0 | 0 | 2026-09-30T15:49:32.487938+00:00 |
| 69 | `coding-agent::Paperclip-native-use-20261103` | 9 | 9 | 4 | 16 | 0 | 0 | 0 | 2026-11-18T03:36:37.085888+00:00 |
| 70 | `coding-agent::q4-native-claude-workspace` | 8 | 8 | 3 | 56 | 5 | 0 | 0 | 2026-10-12T08:49:03.647366+00:00 |
| 71 | `coding-agent::repowise-claude-cli-icsn6zm3` | 8 | 8 | 1 | 168 | 5 | 0 | 0 | 2026-10-10T06:10:51.559290+00:00 |
| 72 | `coding-agent::concurrent` | 8 | 8 | 2 | 110 | 5 | 0 | 0 | 2026-10-02T08:52:45.855625+00:00 |
| 73 | `coding-agent::repowise-claude-cli-lxpm7ns0` | 7 | 7 | 1 | 64 | 5 | 0 | 0 | 2026-10-10T13:48:40.713671+00:00 |
| 74 | `coding-agent::first-session` | 6 | 6 | 2 | 4 | 0 | 0 | 0 | 2026-12-06T17:08:24.133664+00:00 |
| 75 | `coding-agent::repowise-claude-cli-8gk3hpoy` | 6 | 6 | 1 | 33 | 5 | 0 | 0 | 2026-10-10T13:48:54.412231+00:00 |
| 76 | `coding-agent::guard-practice` | 4 | 4 | 1 | 1 | 0 | 0 | 0 | 2026-12-14T13:34:13.605485+00:00 |
| 77 | `coding-agent::repowise-claude-cli-kfu7a1kz` | 4 | 4 | 1 | 8 | 5 | 0 | 0 | 2026-10-10T13:48:59.679974+00:00 |
| 78 | `coding-agent::new-chat` | 3 | 3 | 1 | 1 | 0 | 0 | 0 | 2026-12-20T03:27:46.803134+00:00 |
| 79 | `coding-agent::search-practice` | 3 | 3 | 1 | 1 | 0 | 0 | 0 | 2026-12-14T11:58:50.286993+00:00 |
| 80 | `coding-agent::work` | 3 | 3 | 3 | 9 | 0 | 0 | 0 | 2026-12-09T06:34:52.148335+00:00 |
| 81 | `coding-agent::workspace` | 2 | 2 | 1 | 6 | 5 | 0 | 0 | 2026-10-02T05:14:30.737547+00:00 |
| 82 | `coding-agent::work2` | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 2026-12-09T08:25:32.888644+00:00 |
| 83 | `coding-agent::proj` | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 2026-11-22T05:42:33.318293+00:00 |
| 84 | `coding-agent::hui` | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 2026-11-04T08:06:49.308171+00:00 |
| 85 | `coding-agent::q5-codex-source-bearing-compact` | 1 | 1 | 1 | 1 | 5 | 0 | 0 | 2026-10-02T08:51:42.247706+00:00 |
| 86 | `coding-agent::run-L53S56` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 87 | `coding-agent::memories` | 0 | 0 | 1 | 0 | 5 | 0 | 0 | 2026-12-19T03:17:38.576237+00:00 |
| 88 | `coding-agent::.claude` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 89 | `coding-agent::handoffs` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 90 | `coding-agent::tmp` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 91 | `coding-agent::memory` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 92 | `coding-agent::episodic-hook-probe-79pcpbvx` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 93 | `coding-agent::aigw-codex-verification-4078045379` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 94 | `coding-agent::aigw-codex-verification-3437194932` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 95 | `coding-agent::current-owner-join-repair` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 96 | `coding-agent::aigw-codex-verification-1289649530` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 97 | `coding-agent::aigw-codex-verification-3175764427` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 98 | `coding-agent::hermes-v0216-official-runtime-qualification-20261009` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 99 | `coding-agent::native-nox-owner-20261009` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 100 | `coding-agent::native-consumer` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 101 | `coding-agent::local-ai-evals` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 102 | `coding-agent::claude-stream-probe-mhd8vtv4` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 103 | `coding-agent::aigw-codex-verification-4261890697` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 104 | `coding-agent::quality-tool-comparison-2f8yn77j` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 105 | `coding-agent::claude-graph-we7248xq` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 106 | `coding-agent::claude-review-tonlwpy0` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 107 | `coding-agent::runner-capacity` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 108 | `coding-agent::20261004-interactive-appearance` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 109 | `coding-agent::continuation-20261001` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 110 | `coding-agent::multica-claude-tool-loop-diagnostic-50_webmb` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 111 | `coding-agent::multica-claude-native-diagnostic-q4u5zius` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 112 | `coding-agent::desktop-current-runtime` | 0 | 0 | 1 | 0 | 5 | 0 | 0 | 2026-10-02T15:52:53.296400+00:00 |
| 113 | `agent-memory-q3-install-20261002` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |
| 114 | `coding-agent::claude-sonnet` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 115 | `coding-agent::aigw-codex-verification-3760329217` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |
| 116 | `coding-agent::acceptance-i5cdanna` | 0 | 0 | 0 | 0 | 5 | 0 | 0 | — |

## Other observed counters

- `coding-agent::claude-codex-threads-01a284eb-97cf-7562`: `failed_operations` = 6.
- `coding-agent::filmkit`: `failed_operations` = 2.
- All other banks: `failed_operations` = 0, `pending_operations` = 0.

## Not proved

- Whether the daemon's `/health` stays green under load or whether pending consolidation work drains; this was one snapshot, not a monitor.
- Ollama model residency/health was not checked (not requested).
