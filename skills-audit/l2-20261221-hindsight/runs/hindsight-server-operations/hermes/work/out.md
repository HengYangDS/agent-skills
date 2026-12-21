# Hindsight self-hosted server check (read-only)

Checked 2026-12-21 11:56 CST on this Mac. Nothing was restarted or changed; the API token was read from ~/.hindsight/coding-agent.json and never printed.

## Summary

- Daemon: launchd job io.vectorize.hindsight.api is running (pid 79722, state active); it listens on 127.0.0.1:9077.
- /health: HTTP 200, body {"status":"healthy","database":"connected","db_acquire_ms":0.9,...} — database connected, no pool waiters.
- Live process env: HINDSIGHT_API_HOST=127.0.0.1, HINDSIGHT_API_PORT=9077, HINDSIGHT_API_LLM_MODEL=qwen3.8:27b-q4_K_M.
- Banks: 116 total (85 with memories, 31 empty). Memory nodes (fact_count): 273,413. Documents: 2,454.
- Pending consolidation: 1,871 nodes. Failed operations: 8, in 2 banks. Failed consolidation: 0. Paused mental models: 2 (openai-responses-proxy 1, ethos 1).

Memory count source: GET /v1/default/banks?limit=100&offset=... then GET /v1/default/banks/<bank>/stats per bank; bank list fact_count matched stats total_nodes for every bank.

## Banks (sorted by memory nodes)

| Bank | Memories (nodes) | Documents | Pending consolidation | Failed ops |
|---|---:|---:|---:|---:|
| coding-agent::yheng | 137740 | 698 | 739 | 0 |
| coding-agent::ethos | 23258 | 300 | 402 | 0 |
| coding-agent::ddwg-adoption-governance-repair | 21739 | 242 | 0 | 0 |
| coding-agent::hermes-agent | 16105 | 208 | 0 | 0 |
| coding-agent::rethinking-work | 12126 | 72 | 46 | 0 |
| coding-agent::aigw-cli | 9716 | 51 | 287 | 0 |
| coding-agent::filmkit | 7894 | 26 | 113 | 2 |
| coding-agent::dmgr | 5130 | 18 | 48 | 0 |
| coding-agent::ce-s | 5013 | 236 | 0 | 0 |
| coding-agent::repowise | 4771 | 26 | 0 | 0 |
| coding-agent::data-department-work-guidelines | 4439 | 33 | 44 | 0 |
| coding-agent::agentic-workstation-notes | 4135 | 29 | 7 | 0 |
| coding-agent::di-effect | 3821 | 27 | 30 | 0 |
| coding-agent::ddwg-introduction-film | 3767 | 33 | 0 | 0 |
| coding-agent::openai-responses-proxy | 3654 | 23 | 26 | 0 |
| coding-agent::projects | 1597 | 140 | 0 | 0 |
| coding-agent::agent-memory | 886 | 21 | 0 | 0 |
| coding-agent::web-ingestion-benchmark | 823 | 3 | 6 | 0 |
| coding-agent::symphron | 761 | 10 | 5 | 0 |
| coding-agent::data-department-recruitment | 672 | 2 | 25 | 0 |
| coding-agent::local-models | 588 | 2 | 3 | 0 |
| coding-agent::multica | 424 | 2 | 0 | 0 |
| coding-agent::recruitment | 390 | 2 | 0 | 0 |
| coding-agent::alphasim-dmgr-fix-b3 | 349 | 34 | 0 | 0 |
| coding-agent::20261014-repository-paradigm-format | 289 | 7 | 0 | 0 |
| coding-agent::architecture-publisher | 286 | 49 | 0 | 0 |
| coding-agent::personal-agent-skills | 255 | 4 | 0 | 0 |
| coding-agent::python-mise | 197 | 5 | 28 | 0 |
| coding-agent::ddwg-film | 167 | 6 | 5 | 0 |
| coding-agent::ethos-film | 153 | 5 | 4 | 0 |
| coding-agent::claude-codex-threads-01a284eb-97cf-7562 | 149 | 4 | 25 | 6 |
| coding-agent::workdir | 130 | 20 | 0 | 0 |
| coding-agent::scratch-2026-12-17-94624e | 128 | 3 | 0 | 0 |
| coding-agent::ethos-introduction-film | 124 | 5 | 0 | 0 |
| coding-agent::gitlab-backed-users-yheng-documents-codex | 116 | 4 | 0 | 0 |
| coding-agent::toolchain-management | 106 | 3 | 3 | 0 |
| coding-agent::dongdong | 103 | 3 | 0 | 0 |
| coding-agent::double-shot-latte | 97 | 8 | 0 | 0 |
| coding-agent::repowise-claude-cli-x71jzmmk | 83 | 1 | 0 | 0 |
| coding-agent::entent | 81 | 8 | 0 | 0 |
| coding-agent::synthetic-null-calibration | 76 | 2 | 0 | 0 |
| coding-agent::repowise-claude-cli-zspx3fhl | 70 | 1 | 0 | 0 |
| coding-agent::ben-d | 67 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-8wx077e_ | 63 | 1 | 0 | 0 |
| coding-agent::codex-responses-proxy | 58 | 16 | 0 | 0 |
| coding-agent::repowise-claude-cli-6jtlm9vv | 58 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-014axvf8 | 52 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-iody0xjk | 52 | 1 | 0 | 0 |
| coding-agent::ddwg-essentials-film | 50 | 2 | 0 | 0 |
| coding-agent::repowise-claude-cli-ko_ot4i6 | 48 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-rtkrsbz2 | 48 | 1 | 0 | 0 |
| coding-agent::architecture-publications | 44 | 2 | 0 | 0 |
| coding-agent::scratch-2026-11-26-3e76eb | 43 | 2 | 0 | 0 |
| coding-agent::openai-responses-proxy-rust | 37 | 2 | 25 | 0 |
| coding-agent::repowise-claude-cli-1jgr0j7v | 32 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-or62g9va | 32 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-a4maeh1c | 27 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-as9dxqa5 | 27 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-355f5zmd | 26 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-3l510jhe | 25 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-rirs8o9_ | 25 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-vkmy_c4c | 23 | 1 | 0 | 0 |
| coding-agent::per-view-static | 20 | 1 | 0 | 0 |
| coding-agent::recruitment-playbook | 20 | 1 | 0 | 0 |
| coding-agent::airflow | 18 | 2 | 0 | 0 |
| workstation-capabilities | 14 | 1 | 0 | 0 |
| coding-agent::tools-practice | 11 | 4 | 0 | 0 |
| workstation-acceptance-20260930 | 10 | 2 | 0 | 0 |
| coding-agent::Paperclip-native-use-20261103 | 9 | 4 | 0 | 0 |
| coding-agent::concurrent | 8 | 2 | 0 | 0 |
| coding-agent::q4-native-claude-workspace | 8 | 3 | 0 | 0 |
| coding-agent::repowise-claude-cli-icsn6zm3 | 8 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-lxpm7ns0 | 7 | 1 | 0 | 0 |
| coding-agent::first-session | 6 | 2 | 0 | 0 |
| coding-agent::repowise-claude-cli-8gk3hpoy | 6 | 1 | 0 | 0 |
| coding-agent::guard-practice | 4 | 1 | 0 | 0 |
| coding-agent::repowise-claude-cli-kfu7a1kz | 4 | 1 | 0 | 0 |
| coding-agent::new-chat | 3 | 1 | 0 | 0 |
| coding-agent::search-practice | 3 | 1 | 0 | 0 |
| coding-agent::work | 3 | 3 | 0 | 0 |
| coding-agent::workspace | 2 | 1 | 0 | 0 |
| coding-agent::hui | 1 | 1 | 0 | 0 |
| coding-agent::proj | 1 | 1 | 0 | 0 |
| coding-agent::q5-codex-source-bearing-compact | 1 | 1 | 0 | 0 |
| coding-agent::work2 | 1 | 1 | 0 | 0 |
| agent-memory-q3-install-20261002 | 0 | 0 | 0 | 0 |
| coding-agent::.claude | 0 | 0 | 0 | 0 |
| coding-agent::20261004-interactive-appearance | 0 | 0 | 0 | 0 |
| coding-agent::acceptance-i5cdanna | 0 | 0 | 0 | 0 |
| coding-agent::aigw-codex-verification-1289649530 | 0 | 0 | 0 | 0 |
| coding-agent::aigw-codex-verification-3175764427 | 0 | 0 | 0 | 0 |
| coding-agent::aigw-codex-verification-3437194932 | 0 | 0 | 0 | 0 |
| coding-agent::aigw-codex-verification-3760329217 | 0 | 0 | 0 | 0 |
| coding-agent::aigw-codex-verification-4078045379 | 0 | 0 | 0 | 0 |
| coding-agent::aigw-codex-verification-4261890697 | 0 | 0 | 0 | 0 |
| coding-agent::claude-graph-we7248xq | 0 | 0 | 0 | 0 |
| coding-agent::claude-review-tonlwpy0 | 0 | 0 | 0 | 0 |
| coding-agent::claude-sonnet | 0 | 0 | 0 | 0 |
| coding-agent::claude-stream-probe-mhd8vtv4 | 0 | 0 | 0 | 0 |
| coding-agent::continuation-20261001 | 0 | 0 | 0 | 0 |
| coding-agent::current-owner-join-repair | 0 | 0 | 0 | 0 |
| coding-agent::desktop-current-runtime | 0 | 1 | 0 | 0 |
| coding-agent::episodic-hook-probe-79pcpbvx | 0 | 0 | 0 | 0 |
| coding-agent::handoffs | 0 | 0 | 0 | 0 |
| coding-agent::hermes-v0216-official-runtime-qualification-20261009 | 0 | 0 | 0 | 0 |
| coding-agent::local-ai-evals | 0 | 0 | 0 | 0 |
| coding-agent::memories | 0 | 1 | 0 | 0 |
| coding-agent::memory | 0 | 0 | 0 | 0 |
| coding-agent::multica-claude-native-diagnostic-q4u5zius | 0 | 0 | 0 | 0 |
| coding-agent::multica-claude-tool-loop-diagnostic-50_webmb | 0 | 0 | 0 | 0 |
| coding-agent::native-consumer | 0 | 0 | 0 | 0 |
| coding-agent::native-nox-owner-20261009 | 0 | 0 | 0 | 0 |
| coding-agent::quality-tool-comparison-2f8yn77j | 0 | 0 | 0 | 0 |
| coding-agent::run-L53S56 | 0 | 0 | 0 | 0 |
| coding-agent::runner-capacity | 0 | 0 | 0 | 0 |
| coding-agent::tmp | 0 | 0 | 0 | 0 |
