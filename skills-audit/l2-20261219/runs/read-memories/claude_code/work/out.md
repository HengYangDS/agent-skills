# skills-manager 相关决定：会话记录检索摘要

检索时间 2026-12-19（北京时间，下同）。范围是 `~/.claude/projects/*/*.jsonl`，即 Claude Code 的会话记录，Codex、Hermes 的记录不在范围内。

## 怎么查的

- 用 `rg` 找出含 `skills-manager` 的会话文件，共 9,941 份。只取主会话里用户和助手的正文（不含工具输出），得到 404 条记录；再按 `Skills Manager`、`skills_manager` 两种写法补查一遍，得到 540 条。
- 2026-12-14 之后的决定几乎都出自一个会话：「SKILLS 管理」（`e05850fe`，从 12-14 跑到 12-19）。此外，「软件工具链」会话（`d58e8b77`）管备份，ETHOS 会话（`0109e52c`、`1a975ba8`）管清理和提交身份，主目录下另有几个会话做过调研。
- 下文分三种：**owner 原话**是你本人的话，附时间；**代理决定**是代理在你授权下自行定的，或者是它的结论；**提议**是代理提出、记录里找不到你答复的。

## 一、背景事实（10 月，没有决定）

- 2026-10-15：`manage-skills` 是一个 Skill，不是命令，出自 `xingkongliang/skills-manager` v1.42.0；CLI 装在 `~/.skills-manager/bin/skills-manager-cli`，中央库当时在 `~/.skills-manager/external/library-0e7f75ac1f`。
- 2026-10-24：本机 `~/projects/skills-manager` 是 HengYangDS 的 fork，upstream 为 `xingkongliang/skills-manager`，当时停在 1.42.1。
- 后来读到的版本：10-29 为 1.43.1，11-19 为 1.44.0（2026-11-12 发布）。

## 二、按时间排的决定

### 2026-10 至 2026-12-13

| 日期 | 决定 | 性质与出处 |
| --- | --- | --- |
| 2026-10-17 | 用 skills-manager 从 Claude Code 撤下 `design-sync`、`release-notes` 两个 Skill，因为它们和 Claude Code 自带的命令同名、把后者盖住了；Codex、Hermes 上的部署和库里的原件都保留 | 代理报告说是「按你的两个决定」执行的，你的原话没找到（会话 `fc7767f8`） |
| 2026-11-14 | 把 `skills-manager/src-tauri/target`（4.9 GiB 的 Rust 构建产物）移进废纸篓 | owner 原话「同意，继续推进」，约 14:20（见于压缩摘要）；14:21 执行 |
| 2026-11-19 | 建议 teamai-cli 只当规则和团队经验的主人，技能目录仍归 skills-manager | 提议；记录里没找到你的答复 |
| 2026-11-26 | 你给 skills-manager 上游开的两个议题被标成不做：一个的处理办法本机已在用，另一个已转到 `mattpocock/skills#1318` | 代理盘点的结果 |
| 2026-12-01 | 改写提交身份时，把 Skills Manager 应用用的 `skills-manager.local` 身份（558 次提交）改成你的身份；本机 skills-manager 是 fork，按你说的「Fork 不动」，不改它的 CHANGELOG | 代理在你定的原则下决定 |
| 2026-12-02 | 技能库克隆里另设作者和提交者为你的身份；应用自 11-28 08:07 起没再自动备份过，它下次备份用什么身份仍未证实 | 代理决定 |
| 2026-12-05 | 上游 `skills-manager#609` 已修复 | 事实 |
| 2026-12-10 | 评估 Plannotator 时，把「Skills Manager 是唯一部署者」当作规则，判定它直接写 `~/.claude/skills` 违规 | 代理依规则判定 |

### 2026-12-14 至 12-15：理顺来源（「SKILLS 管理」会话）

| 日期与时间 | 你的话 | 结果 |
| --- | --- | --- |
| 12-14 18:17、18:33 | 「为什么用我的发布仓承载？这合理么？」「同意，遵循如非必要，勿增实体的原则，不应该非必要地中间转一道」 | 只多一份截短 LICENSE 的条目改为直接指向上游；夹带真实第三方署名的 8 条保留本地承载 |
| 12-14 21:59 | 「5 条都删」 | 删掉与插件重复、或者是旧归档副本的 5 条，库从 273 条降到 268 条 |
| 12-14 22:01 | 「整体保留」 | Hermes 69 条、Orchestra 15 条、OMH 10 条三组整体保留 |
| 12-14 22:36 | 「都删」「说了尽量用上游原始！」「怎么会这么多不知道哪里来的 skills」「再深挖盘点！」 | 重新做来源深挖 |
| 12-15 07:10–07:13 | 「下架干什么？保持与上游一致即可，我可以随时选择部署到某个 agent 啊」「优先上游最权威的来源啊，本地修改或者落后需要评判处理啊」 | 没部署的 Skill 不下架；本地改动和落后版本逐条判断 |
| 12-15 08:03 | 「1 换回上游原名」 | 改过名的条目恢复上游原名 |
| 12-15 08:22–08:32 | 「等一下，为什么提 PR 而不是 issue」「我可不想维护这么多 PR」「按这个模型来」 | 取消向上游提 PR 的计划；每个包只分「原样跟上游」和「自有」两种状态，除非你明确要求，不提 PR 也不开 issue |
| 12-15 10:06 | 「移除这四条」 | 移除 `nano-pdf`、`petdex`、`plan`、`session-librarian`：上游已不单独发布它们，无法跟踪更新 |
| 12-15 11:13–11:23 | 「撤全部 9 条」「撤 answer-me-with-html」，然后「要注意，本质上要求跨 agents 部署的有效性，skills 应该尽量选取中立的官方源头」「1 两处都纠正」 | 先撤了与插件同名的 9 条，随后纠正：Claude 上的 mattpocock 等 5 条改回库版，停用两个插件，恢复 `answer-me-with-html`，共用规则加 `[archify explainer: on-demand]` |
| 12-15 11:30–11:40 | 「对所有 skills，尽量用权威的 agent agnostic 上游源，然后同步到相应的 agents」；三分类「1. agent agnostic skills 2. 具体 agent harness 特有 skills 3. 自建 skills（一般都是要求对所有 agent harness 都适用）」；「确认落地三处」 | 同步规范写进三处：notes 仓库 `skills.md`、`personal-agent-skills` 的 `AGENTS.md`、共用规则一条 |
| 12-15 17:10 | 「managing-youtrack 移除吧」；`fireworks-tech-graph`「应该去找 agent agnostic 的官方上游源吧」 | 移除 `managing-youtrack`，库降到 263 条 |
| 12-15 18:20 | 「尽量用上游原始官方源（我猜星数最多）」 | 定为选源原则 |
| 12-15 19:57–20:00 | 「把 baoyu-infographic 改判为 portable」「更新到上游」 | 已执行 |
| 12-15 22:26、22:51 | 先说「保持未部署」，后说「部署这 12 条」 | 12 条 openclaw 来源的 Skill 部署出去 |
| 12-15 23:56 | 「如果 agent-reach 完全覆盖 github 技能，则不需要保留 github 技能」 | 查明 agent-reach 只能只读检索，覆盖不了，`github` 保留 |

### 2026-12-16 至 12-17：升级、入库，以及管理工具之争

| 日期与时间 | 决定 | 性质 |
| --- | --- | --- |
| 12-16 14:03 | 「2 换官方源并接入」：4 条 Notion Skill 改指 `makenotion/notion-cookbook`，部署到四端；OAuth 授权由你来做 | owner 原话 |
| 12-16 18:31 | 「hermes-agent 用库版 3.3.0」「各 skills 都升级到最新稳定版」 | owner 原话 |
| 12-16 20:31 | 「优选用官方源，agent agnostic 然后部署给各个 agents」 | owner 原话 |
| 12-16 21:34 | 「入库并部署四端」：`git-history-backup`、`backup-and-restore-verification` 归为自有包，入库并部署到四端 | owner 原话 |
| 12-16 22:52–22:58 | 停用 Claude 的 duckdb 插件，改用库里的 8 条 duckdb Skill；「把 read-memories 也装进库」 | owner 原话。notes 会话 22:53 读到它们只部署到三端，不是代理先前说的四端 |
| 12-17 10:26 | 「1 接进每日审计」：Skills 一致性核对成为每日审计的第 9 步 | owner 原话 |
| 12-17 12:10 | Skills Manager 应用启动后，自动更新已把 5 条升到上游最新，不回退 | 代理决定 |
| 12-17 15:06 | Skills Manager 仍是本机最优选，不换 Magpie；不另建第三个仓库 | 代理结论。你 15:32 回「不，我要的是上位本质的理想终态……而不是图省事！」，并允许开专家委员会 |
| 12-17 17:06 | 「采纳，从阶段 0 开始」：采纳委员会的终态方案。后来建了私有仓 `HengYangDS/agent-skills`，存规范和核对工具 | owner 原话 |
| 12-17 21:06 | 「skills manager 中央仓库路径……改为有确切语义的名称和位置」「全面优化远程仓库地址和备份设置」「skills manager 的配置，帮我做全面优化」 | owner 原话。用原生命令 `repo set-path` 把库迁到 `~/Library/Application Support/skills-manager/library` |
| 12-17 23:05–23:20 | 「做单包 tag 钉版实测」：拿 `idea-refine` 钉到 `0.6.18` 试，检查和更新都停在 tag 上，测完恢复原状 | owner 原话加实测。自动更新轮次没有真正跑过，未证实 |

### 2026-12-18 至 12-19：清理、备份、工具验收

| 日期与时间 | 决定 | 性质 |
| --- | --- | --- |
| 12-18 00:20 | 技能库备份仓库的 origin 从 https 改成 ssh；删掉 Manager 配置里两个空的自定义工具 | 代理按你 12-17 的要求执行 |
| 12-18 05:40 | 40 个包按 tag 钉版，与库一致 | 代理执行 |
| 12-18 09:15 | 「可删除」：删掉 `~/.skills-manager/external`（640 MB 残留）和空的旧数据库 `~/.skills-manager/skills-manager.db` | owner 原话；09:17 删除，删后核对过 |
| 12-18 12:23–13:16 | kopia 备份源改为整个 `~/Library/Application Support/skills-manager`，排除 `library/cache`（971 MB，可重建）；旧的 `.secret.key` 停止备份；`~/.skills-manager` 不能删，因为 CLI 还装在里面 | 「软件工具链」和「SKILLS 管理」两个会话商定。第一份快照 12-18 12:47，12-19 03:25 的夜间备份 `sources=44 failed=0` |
| 12-18 15:25–15:26 | 「不要每次推送都问，自动推进」「opencode 拿掉」 | owner 原话；opencode 从受管端撤出（提交 `13af5f2`） |
| 12-18 16:50–17:13 | 「继续试 Magpie」：Skills Manager 和 Magpie 都没通过工具验收门，仍用 Skills Manager，靠 tag 钉版顶住；审计日志、「最新稳定版」两项记为缺口 | owner 指示，代理结论；记录在 `records/2026-12-18-tool-acceptance-gate.md` |
| 12-18 21:26、23:41 | 「按记录处理」「按推荐补齐」：补部署 50 对，写 14 条例外，部署意图检查全部相符 | owner 原话；12-19 00:10 完成并推送 |
| 12-19 05:26–06:05 | 全部 206 个包进入部署意图检查；为 `browser-testing-with-devtools` 补上它依赖的 chrome-devtools-mcp。你说「现在就装 1.17.0」，Homebrew 安装归「软件工具链」会话做，装好后注册到三端 | owner 原话 |
| 12-19 11:08 | 「继续，跑 L2 真实任务实测」 | owner 原话；在做，这次检索本身就是其中一项 |

## 三、贯穿始终的规则

- 只要有上游，就用最权威的上游原版，优先与具体 agent 无关的来源；不中转，不在本地补副本（12-14、12-15、12-16 多次说过）。
- 没部署的 Skill 留在库里，和上游保持一致，部署与否由你随时决定（12-15 07:10）。
- 不给你制造维护上游 PR 的负担（12-15 08:23）。
- Skills Manager 是唯一的部署者，库在 `~/Library/Application Support/skills-manager/library`；它没通过验收门的几项记为缺口，没有换工具（12-17、12-18）。

## 未证实

- 这是历史记录的摘要，不是现在的状态。库路径、部署对数、钉版数量现在是多少，要以 `skills-manager-cli` 和 `agent-skills` 仓库的当前读数为准，这次没有重读。
- 10-17 那两个决定，以及 11-19 teamai-cli 的提议，没找到你的原话或答复。
- 只查了 Claude Code 的会话正文：工具输出、子代理内部步骤，以及 Codex、Hermes 的记录都没逐条看，那里可能还有相关决定。
