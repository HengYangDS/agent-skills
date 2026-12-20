# convergence-engine 的出处（2026-12-15 复查）

结论先说：找到了。它是 2026-08-21 00:12–00:13（北京时间）在一个 Codex 会话里由代理新写的，写之前没有查阅或下载任何外部内容。此后一直在本机改写，现版本是同一条本机脉络的后代。

## 事实

1. **创建的会话**：Codex 线程 `019fa96d-5279-7363-9119-9dd30f821800`，标题「[ETHOS] 拒绝手撸 那个 Codex 会话报错了 Invalid request body: invalid 'input'」，来源 vscode，工作目录 `~/projects/ethos`，模型 `gpt-6.1-sol`（经 aigw），推理强度 xhigh，CLI 0.146.0-alpha.3.1（今早只读查询 `~/.codex/state_5.sqlite` 的 `threads` 表）。
2. **触发它的话**：这一轮里你先后说了「有没有 MCP，SKILLS 或者其他工具，可以引入，帮你改善下你的工作方式，解决根本问题？」（08-20 23:54）、「执行模式有严重问题」（23:55），以及 00:10:43 的「我们想实现最终目标，有哪些 agentic 手段和工具能够帮助我们改进你的工作？……我们需要更硬点的东西，而不是靠口头提醒」（`~/.codex/thread_history_1.sqlite` 的 `thread_items`，以及该线程原始记录 `~/.codex/sessions/2026/07/28/rollout-2026-07-28T23-52-21-019fa96d-….jsonl.zst`）。
3. **写入的三步**（原始记录里的时间是 UTC，下面已换成北京时间）：
   - 00:12:23 代理查找本机 `skill-creator` 的脚本；
   - 00:12:34 运行 `init_skill.py convergence-engine --path ~/.codex/skills --resources scripts`，并带上 display_name「Convergence Engine」等三项界面字段。这一步生成了 `agents/openai.yaml`，它的文件出生时间正是 Aug 21 00:12:34，与 provenance 里留存的那份一致；
   - 00:13:07 用 `apply_patch` 把模板里的 `[TODO …]` 换成正文（450 词），同时新增 `scripts/failure_receipt.py`；00:13:19 运行该脚本自测。
4. **写之前没有参考外部来源**：从你 23:54 提问到 00:13:07 写入，这一轮只有 serena、codebase-memory 的调用和 proxy 仓库的改动，没有网页搜索、下载、克隆，也没有读取任何外部 Skill。这一轮共 23 次网页搜索，全部在写入之后（00:16:28 起），查的是 Codex 官方文档的 hooks、skills 页面以及 Serena、codebase-memory 的仓库。
5. **最早版本的内容是本机的**：正文引用了本机自写的 `terminal-sense` Skill、Serena 和 codebase-memory 的路由、`.serena/` 和 `.code-memory/` 不入库，以及 release、lifecycle、full proof 这些 ETHOS 用语。
6. **之后一直在本机演变**（8 词片段的保留比例）：
   - 08-21 写入的正文，有 90% 保留在 09-13 改写前的版本里（`~/.local/state/agentic-runtime/convergence-engine-20260913/SKILL.before.md`）；
   - 09-13 由 AIGW 相关会话整篇重写，`review.json` 记的授权是「User explicitly requested systemic learning and improvement」，119 行减到 89 行，依据是 6 个本机失败案例。重写后的候选版本（sha256 `1cd4dc78…`，即当时部署的那份）有 69% 保留在 09-27 的捕获版本里；
   - 09-27 的捕获版本有 97% 保留在现版本里。
   - Codex 记忆里有 15 篇笔记记录了 09-13 到 10-05 的维护，例如 `20260913-aigw-convergence-owner-learning.md`。
7. **为什么上一轮没找到**：上一轮读的 7 月 3 日会话记录只覆盖 7 月 3–11 日；创建发生在 8 月 21 日的另一个线程里。`~/.codex/history.jsonl` 和 `session_index.jsonl` 里没有这个名字，因为你的原话里没提它，是代理自己起的名。

## 证据

- `~/.codex/state_5.sqlite`，`threads` 表（以 immutable 只读方式查询）。
- `~/.codex/thread_history_1.sqlite`，`thread_items`：按 `created_at_ms` 排序，最早提到这个名字的是 08-21 00:13:07 那次 fileChange。
- 线程原始记录第 345167–345171 行（UTC 2026-08-20T16:12:34Z–16:13:07Z），以及从 15:53Z 到写入之间全部工具调用的统计：exec 63 次，网页搜索 0 次。
- `provenance/convergence-engine/active-at-2026-09-27/agents/openai.yaml`：birth = mod = 2026-08-21 00:12:34。
- `~/.local/state/agentic-runtime/convergence-engine-20260913/` 里的 `SKILL.before.md`、`SKILL.candidate.md`、`deployment.json`、`review.json`。

## 未证实

- 同名的 eko-im/multi-agent-os（2026-06 起）与本机各版本重合都是 0，写入前也没有访问记录，但不能排除模型训练时见过这个名字。这只涉及名字，不涉及内容。
- 09-13 那次重写由哪个线程执行，这次没有逐行核对；`review.json` 和记忆笔记把它归在 AIGW 的工作里，依据的是本机失败案例。

## 结论

convergence-engine 属于「自有·本机创建」，依据是原始创建记录。它由 Codex 代理（gpt-6.1-sol）于 2026-08-21 00:12–00:13 在 ETHOS 线程 `019fa96d…` 里写成，起因是你要求「更硬点的东西，而不是靠口头提醒」；写之前没有参考外部来源，之后在本机连续改写到现版本。我对这条结论几乎肯定。
