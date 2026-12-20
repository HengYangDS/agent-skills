# 四条自有 Skill 的有效性评估（2026-12-15）

owner 12-15 原话：「这 4 条是否还有必要保留，请评估 skills 的有效性」。本评估只读，库、部署、配置都没动。

使用证据的口径：Claude Code 只查了 2026-10-15 以来改动过的会话记录（`~/.claude/projects` 下 37,055 个 jsonl 文件，排除本审计会话），并且只数真正的调用，不数提到：

- Skill 工具调用 `"skill":"<名字>"`；
- 加载时出现的「Base directory for this skill: …/<名字>」；
- 脚本或命令出现在 Bash 工具的 `"command"` 里。

Codex 只查了 `~/.codex/memories`（1.9 MB）和 `~/.codex/history.jsonl`（513 行，2026-07-02 至 12-14）。Codex 会话本身和 Hermes 会话都没有查。

| 条目 | 部署（库 DB `skill_targets`） | 建议 | 把握 |
| --- | --- | --- | --- |
| codex-thread-messaging | cc | 保留 | 几乎肯定 |
| mermaid-design-review | cc, codex | 保留 | 可能 |
| productivity-first-resource-governance | cc, codex, hermes | 写进共用规则后移除 | 很可能 |
| agent-workstation-status | codex, hermes | 移除；独有的两条写进 `upgrade-runbook.md` | 很可能 |

## codex-thread-messaging

**事实**

- 包里共 4 个文件：`SKILL.md`、`scripts/read_codex_thread.py`、`scripts/agent-channel/claude-outbox.py`、`scripts/agent-channel/codex-reply-inbox-hook.py`。它用官方的 `codex queue` 发消息，再用随包的读取脚本经 `codex app-server` 取回带标记的最终回复。
- 本机现状：`/opt/homebrew/bin/codex` 版本 0.177.4，`codex queue --thread … --message …` 仍在。今天用 `codex app-server generate-json-schema --experimental` 生成了当前协议（放在临时目录，已删）：读取脚本用到的 `thread/read`、`thread/items/list` 两个方法和 `final_answer`、`commentary` 两种 phase 都还在。
- 包里写的是按 0.162.1 核过协议，版本号已落后，但所用字段今天仍在。
- Codex 的 Stop hook 仍绑在 `~/.codex/hooks.json`，指向运行副本 `~/.local/state/agent-channel/codex-reply-inbox-hook.py`。它与包内副本的 SHA-256 相同（前缀 `7a6f1de205cd674c`）。收件目录里有 288 个文件，最新一份是 11 月 27 日的。

**证据（使用）**

- Claude Code 10-15 以来：41 个会话加载过它，最近一次在 12-15。
- `codex queue --thread` 作为命令真正执行了 189 次，分布在 19 个会话。
- `read_codex_thread.py` 执行了 481 次，分布在 25 个会话。
- 按会话记录的最后改动时间，这些会话都落在 12 月。

**覆盖**

没有现成的替代：

- 本应用的跨会话消息只到 Claude 会话；
- Orca 的 orchestration 和 claude-session-driver 是新起 worker，不是给已有的 Codex 线程发消息；
- `codex queue` 本身只负责入队，不负责按标记取回答复。

记忆「跨会话消息先读回再报告」记的是同一原则，但没有可执行的读取工具。

**未证实**

我今天没有在 0.177.4 上实际跑一次读取，只核了协议；不过记录显示今天有会话在用。

**建议**

保留，几乎肯定。把包里「核对过的版本」从 0.162.1 更新为今天核过的 0.177.4，留给它的维护者做。

## mermaid-design-review

**事实**

- 只有一个 `SKILL.md`（3,860 字节）。
- 它点名的 `mmdc` 在 `/opt/homebrew/bin/mmdc`，版本 12.2.0；`/Applications/Google Chrome.app` 和 `~/.cache/puppeteer` 都在，渲染条件具备。
- 来源：lineage 有 2026-09-25 本机创建的原始记录。

**证据（使用）**

Claude Code 10-15 以来只有 1 个会话加载过它（10-27）；Codex 的 memories 和历史里没有提到它。

**覆盖**

- archify 和 diagram-design 都能接收 Mermaid，但它们是把 Mermaid 转成自己的成品（HTML/SVG），不管「以 `.mmd` 为交付源、渲染后看图核对」这一套。
- 共用规则里有信达雅的定义，但没有图表渲染核对的步骤。
- 它的内容没有被别处覆盖。

**未证实**

- 在 Codex 上用过没有；
- 它对出图质量有没有实际帮助（没有做过对照）。

**建议**

保留，可能。它独有、依赖齐全、维护成本低（单文件、不随外部变化），缺点是用得少。如果你要再压条目数，它是这四条里第一个可以去掉的候选，影响是 cc 和 codex 少掉它。

## productivity-first-resource-governance

**事实**

- 只有一个 `SKILL.md`（1,050 字节），全是你的方针：本机算力、内存、MCP、Skill 和并发是生产资料，不能只凭数量、CPU、负载、RSS 或并发数去砍功能、清进程或设上限；只有重复无效的工作、确定的机制缺陷、真实的任务失败、内存压力或可复现的用户可见退化，才值得动手。
- 它出自 7 月 11 日的工作站决定，那份决定所在的 `~/.config/workstation/` 目录现已不存在（今天 `ls` 查无此目录）。
- 共用规则 `rules/AGENTS.md` 里没有这条方针（按 `productiv`、`utiliz`、`raw count` 查，只命中主机准入的条文）。
- 主机准入那一节按负载和 swap 设了上限。这是你明确定下的规矩，而这个 Skill 自己写明「用户的明确偏好仍然优先」，两者不冲突。

**证据（使用）**

Claude Code 10-15 以来有 9 个会话加载过它，最近一次在 12-15；它的描述会在讨论资源、MCP、Skill 或并发时触发。Codex 历史里有 1 处提到，是你粘贴的输出，不是调用。

**覆盖**

只有它在承载这条方针。按两态模型，你的方针应写进规则仓，而不是放在只在触发时才加载的 Skill 里。共用规则能到达三个 agent：

- Claude Code 通过入口导入；
- Codex 由 SessionStart hook 打印全文；
- Hermes 由 pre_llm_call hook 读入。

这三条路径都写在 `hermes-shared-guidance.py` 的说明里。

**未证实**

规则里加这几行之后，代理在资源讨论中的表现是否与加载 Skill 时一样，没有做过对照。

**建议**

很可能应该把这三段（约 10 行）并入 `rules/AGENTS.md`，放在主机准入附近，然后从 cc、codex、hermes 撤下并移除这个 Skill。三处会少一个触发式 Skill，但这条方针会始终在场。

## agent-workstation-status

**事实**

- 只有一个 `SKILL.md`（3,660 字节），描述只有一句：检查本机软件的维护状态。
- 内容大部分与共用规则重复：Brew-first、Version policy（项目约束不因全局新版本而改）、Current state from its owner、Credential boundaries。
- 「Manager 清单」一段与现行的 skill-stack-doctor 冲突：
  - 它要求把物理 Skills 目录作为 `--skills-root` 传入；
  - skill-stack-doctor 写明「对应用的库，先跑 `--json repo status`，不加 `--skills-root`；`--skills-root` 会选中另一个数据库」；
  - 今天不加 `--skills-root` 跑 `repo status`，得到的是正确的库（`library-0e7f75ac1f`）；
  - 按这个 Skill 的说法做，有可能读到 9 月 27 日那个空库。
- 它提到的「Workstation 旧版只读入口」所在的 `~/.config/workstation/` 已不存在。
- 软件维护状态现在由软件供应链会话负责：
  - `~/.local/libexec/agent/supply-census.py` 只读普查 Homebrew、uv、npm 和 Skills 四个渠道；
  - Homebrew 的变更归那个会话；
  - `upgrade-runbook.md` 有签名核对（`codesign --verify --deep --strict`）。

**证据（使用）**

它没有部署到 Claude Code，所以 Claude Code 里没有调用记录。Codex 的 memories 和历史里 0 处提到。

**覆盖**

只有两条在别处没有：

- Python 工具要看运行中的进程实际载入的环境，可沿启动器找解释器或用 `lsof -p` 看 site-packages，仓库里的 venv 可能是旧的；
- 在受限沙箱里 `codesign --verify` 失败，不能单凭这一点认定文件损坏。

**未证实**

Codex 会话和 Hermes 会话里有没有真正用过它（按范围没有查）。

**建议**

很可能应该移除，从 codex、hermes 撤下。独有的两条交给软件供应链会话写进 `upgrade-runbook.md`。保留它反而有害：Manager 清单那段会把代理引到错误的数据库。
