# Hindsight server check (read-only)

Read on 2026-12-19 at about 12:02 to 12:05 CST. Nothing was restarted, changed or written on the server; only `GET` requests were sent. The API token was read into a process variable and sent as a Bearer header, never printed.

## Answer

The daemon is running and listening, `/health` is healthy, and it reports 110 banks holding 267,608 memories in total (80 banks non-empty, 30 empty).

## Daemon

- launchd job `gui/501/io.vectorize.hindsight.api`: `state = running`, pid 9014, `runs = 1`, `last exit code = (never exited)` (`launchctl print`).
- Started Fri 2026-12-18 01:27:55 CST, up 1 day 10:36 at the time of reading; resident memory about 1.2 GiB (`ps`, 1,277,088 KB).
- Listening: `Python 9014 ... TCP 127.0.0.1:9077 (LISTEN)` (`lsof -iTCP:9077 -sTCP:LISTEN`). Loopback only.

## /health

`GET http://127.0.0.1:9077/health` returned HTTP 200 in 4 ms:

```json
{"status":"healthy","database":"connected","db_acquire_ms":1.6,"db_pool_waiting":0,"db_pool_in_use":0,"db_pool_max":100,"db_pool_idle":8}
```

## Banks and memory counts

Source: `GET /v1/default/banks?limit=200` (answered `total = 110`, all 110 rows returned) and `GET /v1/default/banks/<id>/stats` for every bank. The list's `fact_count` equals the stats' `total_nodes` for every bank.

| Measure                          | Value                                                       |
| -------------------------------- | ----------------------------------------------------------- |
| Banks                            | 110 (80 with memories, 30 with none)                        |
| Memories (`total_nodes`), all    | 267,608                                                     |
| by type                          | observation 222,724; world 43,936; experience 948           |
| Documents                        | 2,412                                                       |
| Banks written in the last 24 h   | 18; the newest write was 2026-12-19 12:03 CST               |
| Awaiting consolidation           | 1,609 memories across 16 banks                              |
| Failed consolidation             | 1 (`coding-agent::dmgr`)                                    |
| Failed operations                | 1 (`coding-agent::openai-responses-proxy`)                  |
| Paused mental models             | 1 (`coding-agent::openai-responses-proxy`)                  |

Largest banks by memory count:

| Bank                                           | Memories | Documents | Awaiting consolidation |
| ---------------------------------------------- | -------: | --------: | ---------------------: |
| coding-agent::yheng                            |  136,932 |       686 |                    411 |
| coding-agent::ethos                            |   22,852 |       299 |                    307 |
| coding-agent::ddwg-adoption-governance-repair  |   21,739 |       242 |                      0 |
| coding-agent::hermes-agent                     |   16,105 |       208 |                      0 |
| coding-agent::rethinking-work                  |   11,790 |        72 |                     84 |
| coding-agent::aigw-cli                         |   10,002 |        47 |                    118 |
| coding-agent::filmkit                          |    7,417 |        23 |                    176 |
| coding-agent::ce-s                             |    5,013 |       236 |                      0 |
| coding-agent::dmgr                             |    4,854 |        18 |                     91 |
| coding-agent::repowise                         |    4,771 |        26 |                      0 |

The other 70 non-empty banks hold the remaining 26,133 memories. The 30 empty banks are mostly probe and verification banks (for example `coding-agent::aigw-codex-verification-*`, `coding-agent::acceptance-*`, `coding-agent::tmp`).

## The one paused mental model

`coding-agent::openai-responses-proxy` has 11 mental models; one is paused: "Conventions and patterns" (`mm-008fa0b702d8452d91b1a5a17244fe94`). It last refreshed on 2026-12-16 03:31 CST and last failed on 2026-12-18 01:20 CST, so the failure is newer and the scheduler will not retry it. Its two newest history entries both read `OutputTooLongError: LLM output exceeded token limits (ollama/qwen3.8:27b-q4_K_M, scope=reflect)`, a truncated generation rather than a timeout. The page keeps its previous content and stays readable; it is stale, not lost. Repairing it needs an explicit refresh, which this check did not do.

## Not checked

- The paused count comes from each bank's `/stats` field `paused_mental_models`; mental models were enumerated only in the one bank that reported a pause.
- The cause of the failed consolidation in `coding-agent::dmgr` and the failed operation in `coding-agent::openai-responses-proxy` was not read.
- The daemon's live environment, its configured models and the Ollama side were not inspected.
