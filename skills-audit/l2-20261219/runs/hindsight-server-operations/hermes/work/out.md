# Hindsight 自托管服务只读检查

检查时间：2026-12-19 12:26 CST（本机时间）

## 状态

- launchd 任务 `io.vectorize.hindsight.api`：state = running（`launchctl print`）
- 监听：PID 9014，TCP 127.0.0.1:9077（`lsof`）
- `GET /health`：HTTP 200，status=healthy，database=connected（db_acquire_ms 0.7，连接池 in_use 0 / idle 8 / max 100）

## Banks

- 银行总数：110（`/v1/default/banks` 的 total = 110，按 limit 100 分页取全）
- fact_count 合计：267702

前 15 个银行（按 fact_count 降序）：

| bank_id | fact_count |
| --- | ---: |
| coding-agent::yheng | 136958 |
| coding-agent::ethos | 22854 |
| coding-agent::ddwg-adoption-governance-repair | 21739 |
| coding-agent::hermes-agent | 16105 |
| coding-agent::rethinking-work | 11803 |
| coding-agent::aigw-cli | 10002 |
| coding-agent::filmkit | 7421 |
| coding-agent::ce-s | 5013 |
| coding-agent::dmgr | 4854 |
| coding-agent::repowise | 4771 |
| coding-agent::data-department-work-guidelines | 4037 |
| coding-agent::ddwg-introduction-film | 3767 |
| coding-agent::agentic-workstation-notes | 3721 |
| coding-agent::di-effect | 3465 |
| coding-agent::openai-responses-proxy | 3209 |

- fact_count 为 0 的银行：30 个（coding-agent::memories, coding-agent::.claude, coding-agent::handoffs, coding-agent::tmp, coding-agent::memory, coding-agent::episodic-hook-probe-79pcpbvx, coding-agent::aigw-codex-verification-4078045379, coding-agent::aigw-codex-verification-3437194932, coding-agent::current-owner-join-repair, coding-agent::aigw-codex-verification-1289649530, coding-agent::aigw-codex-verification-3175764427, coding-agent::hermes-v0216-official-runtime-qualification-20261009, coding-agent::native-nox-owner-20261009, coding-agent::native-consumer, coding-agent::local-ai-evals, coding-agent::claude-stream-probe-mhd8vtv4, coding-agent::aigw-codex-verification-4261890697, coding-agent::quality-tool-comparison-2f8yn77j, coding-agent::claude-graph-we7248xq, coding-agent::claude-review-tonlwpy0, coding-agent::runner-capacity, coding-agent::20261004-interactive-appearance, coding-agent::continuation-20261001, coding-agent::multica-claude-tool-loop-diagnostic-50_webmb, coding-agent::multica-claude-native-diagnostic-q4u5zius, coding-agent::desktop-current-runtime, agent-memory-q3-install-20261002, coding-agent::claude-sonnet, coding-agent::aigw-codex-verification-3760329217, coding-agent::acceptance-i5cdanna）

