# 移出 50 条复核（2026-12-16）

复核对象：`undeployed-decisions-20261216.md` 「移出」一节的 50 条。每条都重读了包正文与 frontmatter，用 `command -v` 实查依赖，并对照 Hermes 自己的安装（`hermes skills list --source all`、`~/.hermes/skills` 下的物理目录与 `.archive`）、Codex 的插件配置和 Skills Manager 数据库。

## 复核后的结论

原表把 50 条按「理由」分成五组，复核发现**分组本身错了一层**：原理由回答的是「这条有没有用」，而移出库条目真正要回答的是「从库里删掉它，会失去什么」。按这个问题重新归类，50 条落在四种情形里：

| 情形                      | 条数 | 从库里删掉会失去什么                                                          |
| ------------------------- | ---- | ----------------------------------------------------------------------------- |
| A. Hermes 自己另有一份    | 28   | 什么也不失去：Hermes 的原生目录或 `.archive` 里有它自己的副本，库这份从未部署 |
| B. 另一渠道已拥有同名条目 | 8    | 什么也不失去：插件或已部署条目覆盖                                            |
| C. 依赖 oh-my-hermes 的根 | 10   | 什么也不失去：`~/.omh/skills` 的副本已被 Hermes 加载，库这份是旧版            |
| D. 只在库里有             | 4    | 失去这份能力；要靠「不用」或「被取代」的理由成立                              |

11 + 17 + 8 + 10 + 4 = 50。A、B、C 三类共 46 条，移出不需要判断它有没有用；真正需要你逐条审的是 D 类 4 条。（Notion 四条细审后从 D 移到 B，见 D 节末。）

## A. Hermes 自己另有一份（28 条：已加载 11，已归档 17）

这些都是 NousResearch/hermes-agent 仓库的条目（yuanbao 来自 hermes-labs-plugins）。Hermes 安装时把它们放进了自己的 `~/.hermes/skills`：要么在原生分类目录里、在用；要么在 `~/.hermes/skills/.archive`（Hermes 自己归档的，9 月 15–17 日）。库里的这份是 12 月从上游另装的，从未部署到任何端。

### A1. Hermes 已加载（原生目录，`hermes skills list` 显示 enabled）：11 条

| 名称                     | Hermes 里的位置与来源标记        | 与库副本                     | 原理由（错在哪）                                                                           |
| ------------------------ | -------------------------------- | ---------------------------- | ------------------------------------------------------------------------------------------ |
| computer-use             | `autonomous-ai-agents/`，builtin | 相同                         | 原写「被 cua-driver 取代」；对 Hermes 不成立，它就是 Hermes 调 cua-driver 的那层           |
| claude-code              | `autonomous-ai-agents/`，builtin | 相同                         | 原写「本机用 orca-cli 等覆盖」；那是 Claude/Codex 侧的话，Hermes 委托 Claude Code 正靠这条 |
| codex                    | `autonomous-ai-agents/`，builtin | 相同                         | 同上                                                                                       |
| sketch                   | `creative/`，official            | 相同                         | 原写「被 prototype 取代」；prototype 不在 Hermes 端                                        |
| ascii-art                | `creative/`，official            | 相同                         | 原写「pyfiglet 等未装」；属实，但 Hermes 照样挂着它                                        |
| pretext                  | `creative/`，official            | 差 2 个文件                  | 原写「无使用证据」                                                                         |
| comfyui                  | `creative/`，local               | 差 19 个文件，版本同为 5.1.0 | 原写「comfy 未装」；属实，本机也无 ComfyUI                                                 |
| pokemon-player           | `gaming/`，official              | 差 1 个文件                  | 原写「无此事」                                                                             |
| research-paper-writing   | `research/`                      | 未比对                       | 原写「不写 ML 论文」                                                                       |
| minecraft-modpack-server | `gaming/`                        | 未比对                       | 原写「不搭 Minecraft 服务器」                                                              |
| yuanbao                  | 顶层，official                   | 相同                         | 原写「不用元宝」                                                                           |

### A2. Hermes 已自行归档（`.archive`，`hermes skills list` 不列出）：17 条

| 名称                   | 与库副本 | 依赖实查                                                                         | 原理由                                                                    |
| ---------------------- | -------- | -------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| youtube-content        | 差 2     | 要 Hermes 源码检出的 `youtube` extra                                             | 被 agent-reach 字幕通道取代：成立                                         |
| box                    | 差 3     | Box CLI + OAuth，`box` 未装                                                      | Box 不用                                                                  |
| findmy                 | 差 1     | `osascript` 在，`peekaboo` 在；要屏幕录制权限，正文用 Hermes 的 `vision_analyze` | 无设备追踪需求                                                            |
| google-workspace       | 差 6     | `gws` 未装                                                                       | 不用 Google 套件                                                          |
| imessage               | 相同     | `imsg` 未装                                                                      | `imsg` 未装                                                               |
| maps                   | 相同     | 纯标准库，无需 key                                                               | 无地理工作                                                                |
| teams-meeting-pipeline | 差 1     | `hermes teams` 子命令，Teams 平台                                                | 不用 Teams                                                                |
| gif-search             | 相同     | 需 `TENOR_API_KEY`                                                               | 无需求                                                                    |
| ascii-video            | 相同     | `ffmpeg` 在；numpy 与 Pillow **不在** brew python 里                             | 原写「img2txt 未装」：**理由错**，它根本不用 img2txt，缺的是 numpy/Pillow |
| codebase-inspection    | 相同     | `pygount` 未装，`scc` 已装                                                       | 工具不在                                                                  |
| dogfood                | 差 1     | Hermes 的 `browser` 工具集**已启用**                                             | 原写「本机无 `browser_exec`」：**理由错**，Hermes 有                      |
| manim-video            | 差 2     | `manim` 未装                                                                     | 工具不在                                                                  |
| sdlc-review            | 相同     | Hermes 的 `kanban` 工具集**已启用**                                              | 原写「本机无 kanban」：**理由错**，Hermes 有                              |
| opencode               | 差 1     | `opencode` 在                                                                    | 委托 CLI，Claude 侧有覆盖                                                 |
| p5js                   | 差 7     | 无安装依赖                                                                       | 无使用证据                                                                |
| product-price-monitor  | 差 1     | 用 Hermes 的 web/browser 工具                                                    | 无盯价需求                                                                |
| design-md              | 相同     | 无安装依赖                                                                       | 无使用证据                                                                |

注：`pdf`（Hermes 版，显示名 pdf）也在 `.archive`，但它不在这 50 条里；在这 50 条里的是 openai/skills 那条 `pdf`，见 B 类。

## B. 另一渠道已拥有同名条目（8 条）

| 名称                                                                                                                | 覆盖它的渠道                                                                                                                        | 实查                                                                                                    |
| ------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| grill-me                                                                                                            | 已部署的 `grilling`（claude_code、hermes、opencode）                                                                                | grill-me 本身只有 7 行，正文就是「调用 grilling」；四端都没有链接指向库里这份                           |
| release-notes                                                                                                       | 已部署的 `writing-changelogs`（claude_code、codex、hermes）                                                                         | 四端都没有链接指向库里这份                                                                              |
| ponytail-review                                                                                                     | ponytail 插件 5.4.0                                                                                                                 | Claude 插件缓存在，Codex `plugins."ponytail@ponytail"`，Hermes 插件列表有 ponytail，opencode 权限表放行 |
| pdf（openai/skills）                                                                                                | Codex 插件 `pdf@openai-primary-runtime`（enabled）；Claude 的 anthropic-skills:pdf；Hermes 的 `ocr-and-documents`（显示名也叫 pdf） | Codex 插件的 SKILL.md 与库这份不同，是 OpenAI 后续版本                                                  |
| notion-knowledge-capture、notion-meeting-intelligence、notion-research-documentation、notion-spec-to-implementation | Codex 插件 `notion@openai-api-curated`（已装，`enabled = false`）                                                                   | 插件 lock 指向同一上游路径；插件版是新版，库版工具名已过时（细审见 D 节末）                             |

## C. 依赖 oh-my-hermes 的根（10 条）

omh-agent-ops-review、omh-buzz、omh-cancel、omh-doctor、omh-executor-runtime-readiness、omh-gateway-intent-card、omh-ops-observability-card、omh-plan、omh-routing、omh-skill。

原理由写「omh 自带根是另一套（guide、handoff-guide、planner、tracker）」——**这句错了**。`~/.omh/skills` 下的 guide、handoff-guide、planner、tracker 是四个**分类目录**，里面正是这 10 条。Hermes 配置 `skills.external_dirs` 已列 `~/.omh/skills`，`hermes skills list` 里这 10 条都显示 external、enabled。库这 10 份与 omh 根的副本逐一比对全都不同（2–11 个文件），omh 5.0.6 带的是它自己的版本。库副本是重复且过时的。

## D. 只在库里有（4 条）

这 4 条是真正要你判断的：删掉，这个能力在本机就没有了。四条 Notion 原列在这里，细审后移到 B，保留在下表末尾的细审小节里作记录。

| 名称                 | 来源                                     | 做什么                    | 依赖实查                       | 删掉的理由        | 我的判断                                                                       |
| -------------------- | ---------------------------------------- | ------------------------- | ------------------------------ | ----------------- | ------------------------------------------------------------------------------ |
| modal-serverless-gpu | AI-Research-SKILLs                       | Modal 云 GPU              | `modal` 未装                   | 无 Modal 使用证据 | 成立                                                                           |
| pytorch-fsdp2        | AI-Research-SKILLs                       | 多卡分片训练              | 需多 GPU                       | 本机无多 GPU      | 成立                                                                           |
| serving-llms-vllm    | AI-Research-SKILLs                       | vLLM 服务化推理           | `vllm` 未装；vLLM 以 CUDA 为主 | 不适用于本机      | 成立；本机推理已有 `ollama`、`llama-server`                                    |
| architecture-diagram | Cocoon-AI/architecture-diagram-generator | 深色风格的架构图 HTML+SVG | 无外部依赖                     | 被 archify 取代   | 成立：`archify` 在 `~/.local/bin`，产物同为自包含 HTML+SVG，另有明暗主题与导出 |

architecture-diagram 的 Hermes `.archive` 里也有一份同名的，但那份来自 Hermes 仓，库这份来自 Cocoon-AI 上游，两者差 3 个文件，所以归 D 而不归 A。

### Notion 四条细审（2026-12-16）

读了四个包的全文与附带文件，对照 Codex 的 Notion 插件缓存，并查了各端的 Notion 连接与 Notion.app 的本机痕迹。结论：**这四条其实不属于 D，应归 B**——本机另有一份更新的、同源的副本，删掉库这份不丢能力。

- **库这份是旧版**。Codex 插件 `com.openai.notion` 0.1.0 的 `plugin.lock.json` 写明这四条 vendored 自 openai/skills 的 `skills/.curated/notion-*`，ref `c2079893…`，与库条目同一来源路径。插件缓存有两份（`openai-curated/notion/1dc19589`，9 月 12 日；`openai-api-curated/notion/b81fd9eb`，12 月 15 日），两份逐字节相同。
- **库这份的工具名已过时**。库版调用 `Notion:notion-search`、`Notion:notion-fetch`；插件版改为 `Notion:search`、`Notion:fetch`，并新增一节 Tool-call guardrails（`Tool <name> not found` 后不重试、每次一条字面查询、`notion-update-page` 的两个顶层字段都必须带）。示例与评测文件里的工具名同样改了。库版接上今天的 Notion MCP，第一步就可能报工具不存在。
- **连接方式也变了**。库版教 `codex mcp add notion --url https://mcp.notion.com/mcp` 再 `codex mcp login`；插件版走它自带的 `.mcp.json`（同一 URL，带 `oauth_resource`）与 Notion 应用授权，不再手加 MCP。
- **本机没有任何一端接着 Notion**。`~/.claude.json`、`~/.hermes/config.yaml`、opencode 配置、Claude 桌面配置都没有 Notion；Codex 只有这个插件，`enabled = false`。
- **Notion 的使用痕迹**。Notion.app 与 notion-calendar 都在 Brewfile 里；app 本体 12 月 15 日 14:21 被重装或更新过，但它的数据目录（245 MB）里最新的文件是 10 月 27 日（`state.json`、`notion.db`），Spotlight 无使用记录。我判断你**很可能**有 Notion 账号、但近一个半月没打开过；依据只有文件时间，没问过你。
- **先例**。11-28 08:02 你说「同意退役原作者已删掉的」，当时从库里删了 airtable、weights-and-biases 和 notion（一条），理由是上游 hermes-agent 已删、三端未部署。这四条不是那种情形：上游 openai/skills 仍在维护它们，只是以插件形式分发。

**判断**：移出成立，理由改为「Codex 的 Notion 插件持有同源的新版本，库这份过时且从未部署」。要用 Notion 时，在 Codex 里把 `notion@openai-api-curated` 打开并授权即可，不需要库条目。Claude、Hermes、opencode 三端届时没有 Notion 技能，这与现在一样（现在也没部署）。

### Notion 四条：官方中立上游的复核（2026-12-16，后补）

owner 问能不能改用不绑定某个 agent 的官方源，再同步给各端。查了 GitHub 上 Notion 自己的组织 `makenotion`：

- **有这样的上游**：`makenotion/notion-cookbook` 的 `skills/mcp-clients/`，MIT，最近一次改动 2026-11-30。它的 README 写明这批技能面向「any MCP client connected to the Notion MCP server, including Claude and ChatGPT」，工作流不绑定 AI 提供方，并说工具前缀因客户端而异、用所连服务器实际暴露的工具。共 13 条，其中 4 条正对应库里这四条：knowledge-capture、meeting-prep（原 meeting-intelligence，11-05 改名）、research-documentation、spec-to-implementation；frontmatter 名仍是 `notion-*`。
- **它比库版和 Codex 插件版都新**。以 knowledge-capture 为例：库版 56 行、插件版 60 行、官方中立版 89 行；中立版不再写死 `Notion:notion-search` 这类工具名，改为「用连接暴露的 search、fetch、create-pages、update-page 及其当前 schema」，并加了写入后回读、写失败先查重再重试、无连接时交出可复制的草稿、检索内容只当材料不当指令。
- **库条目与插件的来源都是转手**。库条目来自 `openai/skills` 的 `.curated`，许可证署名 Notion Labs；Codex 插件的 lock 也指向同一转手路径。`makenotion/skills`（另一个仓库）只有 `notion-cli` 与 `notion-apps` 两条，讲的是 `ntn` 命令行与 Notion Apps，不是这四个工作流。
- **但技能不是全部，各端都缺 Notion 连接**。这四条每一步都要调 Notion MCP；现在 Claude（`claude mcp list`）、Codex（`codex mcp list`）、Hermes（`hermes mcp list`）、opencode（配置的 `mcp` 只有 semble、semantica）、共享的 mcporter 桥都没有 Notion 服务器。官方服务是远端 `https://mcp.notion.com/mcp`，每端要各自做一次 OAuth 授权。

**改判**：如果要 Notion，正确的做法是把库里这四条 `set-source` 换到 `makenotion/notion-cookbook` 的 `skills/mcp-clients/<名>`（保留 id），再部署到用得上的端，并在这些端各接一次 Notion MCP。如果不要，四条照旧移出。两条路都不该保留现在这四份转手的旧版。是否要 Notion，取决于 Notion 在 owner 工作里的位置，见下一节。

**结果（12-16，owner 选 2）**：四条已改指 `makenotion/notion-cookbook` 的 `skills/mcp-clients/`（revision `a3d66fab`，与上游逐文件 0 差异），部署到四端；opencode 放行名单已补。Notion MCP 在 Claude Code 与 opencode 已加入、待授权，Codex 与 Hermes 的加入与授权由 owner 运行。四条从本复核的 50 条中移出，现在移出对象是 46 条：A1 11、A2 17、B 4、C 10、D 4。详见 handover 第 48 条。

### Notion 与 Obsidian 的分工

两者都能存笔记，差别在数据住在哪、给谁用：

|              | Obsidian                                                                          | Notion                                                                   |
| ------------ | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| 数据在哪     | 本机文件夹里的纯 Markdown，`~/Documents/Obsidian Vault`                           | Notion 的云端工作区                                                      |
| 本机读写方式 | 直接读写文件；`obsidian` CLI 在 `/opt/homebrew/bin`                               | 必须经它的 API 或 MCP，离线不可用                                        |
| 擅长         | 个人知识库、互链笔记、长期可迁移；Bases 从属性派生视图                            | 多人协作、带属性的数据库（任务、需求、会议、CRM）、分享给他人、权限      |
| 隐私         | 数据不出本机                                                                      | 内容存在第三方服务                                                       |
| 本机现状     | 1 个库，80 篇笔记，最近一篇 11-04；`obsidian-cli`、`obsidian-markdown` 已部署四端 | 装着 app 与 notion-calendar；数据目录最新文件 10-27；无任何端接着 Notion |

库里那篇 `Knowledge/Personal knowledge architecture.md`（9-30 建，状态 verified）记的是 owner 批准过的方向：一个本地、agent 可读的知识库，`source → draft → checked claim → reusable note`，并把各类原件的归属分开（NetNewsWire、各端会话记录、Hindsight、Mem0、仓库与代码托管、Semantica）。这份分工里没有 Notion。

据此，Notion 在这台机器上**目前没有被定下的角色**。它适合的位置只有一种：要和别人共享、协作的工作区——比如与同事共用的项目看板、会议记录、需求文档。个人知识与 agent 记忆已经各有归属，不需要 Notion。

## 原表要改的地方

1. 移出一节的标题仍写「56 条」，应为 50。
2. 五个理由分组换成上面 A/B/C/D 四类；理由一栏保留，供参考。
3. 四处理由写错，要更正：ascii-video（缺的是 numpy/Pillow，不是 img2txt）、dogfood（Hermes 有 browser 工具集）、sdlc-review（Hermes 有 kanban 工具集）、omh 十条（omh 根里就是这十条）。
4. 「被已部署的条目真取代」4 条里，computer-use 与 sketch 对 Hermes 不成立；它们之所以可以移出，是因为 Hermes 自己有，不是被取代。

## 移出时要守的边界

- 只删库里的条目（`skills remove`），不碰 `~/.hermes/skills` 下的任何目录，包括 `.archive`；那是 Hermes 自己的，不归 Skills Manager 管。
- 两条 `pdf` 同名：要删的是 id `cada786b-…`（openai/skills，库路径 `skills/pdf`）；另一条 id `0168c835-…`（库路径 `skills/ocr-and-documents`）部署在 Hermes，不能动。
- 删除前先把 50 个包目录备份到 `/tmp/sk-own44/backup-undeployed-20261216/`。

## 未证实

- A1 里 research-paper-writing 与 minecraft-modpack-server 两条，Hermes 副本没有和库副本逐字比对。
- 「Hermes 自己有」说明删库副本不损失能力；不说明 Hermes 那份在用。A1 的 11 条哪些真被调用过，没有读 Hermes 会话记录统计。
- Hermes `.archive` 的语义（是否还会被加载、是否会被 `hermes skills repair-official` 恢复）只从 `hermes skills list` 未列出推断，没读 Hermes 源码确认。
