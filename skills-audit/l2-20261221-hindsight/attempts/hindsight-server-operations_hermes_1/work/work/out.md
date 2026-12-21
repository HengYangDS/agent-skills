# Hindsight 自托管服务只读检查

检查时间：2026-12-21 11:54 CST。全程只读，未重启、未改动任何配置，未输出 API token。

## 结论

- launchd 任务 `io.vectorize.hindsight.api` 状态为 running。
- 进程 79722 正在 TCP `127.0.0.1:9077` 上监听（LISTEN）。
- `GET /health` 返回 HTTP 200：`{"status":"healthy","database":"connected","db_acquire_ms":0.5,...}`。
- 银行（bank）共 116 个，其中 85 个有数据；按 `/v1/default/banks` 的 `fact_count` 合计 273,413 条记忆。

## 证据

| 检查项 | 结果 | 来源 |
| --- | --- | --- |
| launchd 状态 | running，pid 由 Python 进程承载 | `launchctl print gui/501/io.vectorize.hindsight.api` |
| 端口监听 | 127.0.0.1:9077 (LISTEN)，PID 79722 | `lsof -nP -iTCP:9077 -sTCP:LISTEN` |
| /health | HTTP 200，status=healthy，database=connected | `curl http://127.0.0.1:9077/health` |
| 银行列表 | 116 个（默认分页只给 100 个，需 `?limit=1000`） | `GET /v1/default/banks?limit=1000` |

`/stats` 示例（coding-agent::dmgr）：total_nodes 5130，total_links 56172，total_documents 18，pending_operations 0，failed_operations 0，pending_consolidation 48。

## 记忆数前 10 的银行（fact_count）

| 银行 | 记忆数 |
| --- | ---: |
| coding-agent::yheng | 137,740 |
| coding-agent::ethos | 23,258 |
| coding-agent::ddwg-adoption-governance-repair | 21,739 |
| coding-agent::hermes-agent | 16,105 |
| coding-agent::rethinking-work | 12,126 |
| coding-agent::aigw-cli | 9,716 |
| coding-agent::filmkit | 7,894 |
| coding-agent::dmgr | 5,130 |
| coding-agent::ce-s | 5,013 |
| coding-agent::repowise | 4,771 |
| 其余 106 个银行合计 | 29,921 |

## 未证实

- 未逐个银行拉取 `/stats`；记忆数取自列表接口的 `fact_count`，未与各银行 `total_nodes` 做全量核对。
