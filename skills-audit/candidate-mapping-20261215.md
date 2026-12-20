# 绑定 harness 的已部署技能与 agent agnostic 候选对照（2026-12-15）

数据源：Manager CLI `skills list --json`（264 条，366 条部署），逐条读各 SKILL.md 的 frontmatter、标题结构与部署集合。只读，未改任何部署。

判定分三档：**可替换**（功能覆盖相当，候选是多端部署）；**部分重叠**（只覆盖一部分，替换会丢能力）；**无可替代**（对象本身是某 harness 专有）。

| 原技能（部署）                                                             | 绑定类型                                                                                        | 候选（部署）                                                                                                        | 候选来源                                                | 功能对照                                                                                                                                                                | 判定                                                                                                                                                  |
| -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| grill-me（claude_code）                                                    | 设施引用：正文 `Call the Skill tool with "grilling"`                                            | grilling（claude_code, hermes, opencode）                                                                           | mattpocock/skills                                       | grill-me 只有 7 行，正文就是让别人调用 grilling；grilling 本体就是它要调用的内容                                                                                        | 可替换：直接撤 grill-me，用户用 grilling 即可                                                                                                         |
| improve-codebase-architecture（claude_code）                               | 设施引用：3 处 `Skill tool`；依赖 grilling、domain-modeling                                     | codebase-design（四端）+ birdview（codex, hermes, opencode）+ grilling（claude_code, hermes, opencode）             | mattpocock/skills、Qiuner/birdview                      | improve-codebase-architecture 的流程是扫描结构、给 HTML 报告、再用 grilling 走决策树；codebase-design 是词汇和原则，birdview 做架构诊断与改动范围                       | 部分重叠：没有单条候选完整覆盖「扫描→HTML 报告→grilling 决策树」。若只留 Claude，不用换；若要跨端，用 codebase-design + birdview 组合替代             |
| release-notes（codex, hermes）                                             | 设施引用：`$ARGUMENTS`                                                                          | writing-changelogs（claude_code, codex, hermes）+ technical-writing（claude_code, codex, hermes）                   | riekelt/technical-writer                                | release-notes 63 行，把工单/PRD 变成分类发布说明；writing-changelogs 64 行，写 changelog 条目与发布说明，带诚实约定和 handover                                          | 可替换：功能同级，候选还多部署了 claude_code                                                                                                          |
| humanizer-zh（claude_code, codex, hermes）                                 | frontmatter `allowed-tools: AskUserQuestion`，正文不依赖                                        | humanizer（claude_code, codex, hermes）                                                                             | 库内；英文                                              | 两者都是去 AI 腔，humanizer 是英文版 498 行，humanizer-zh 是中文版 408 行                                                                                               | 不换：中文润色没有同级替代；且实际不依赖 AskUserQuestion，只是 allowed-tools 字段，可留                                                               |
| idea-refine（codex, hermes, opencode）                                     | 设施引用：`$ARGUMENTS`、`AskUserQuestion`                                                       | interview-me（codex, hermes, opencode）+ grilling（claude_code, hermes, opencode）                                  | addyosmani/agent-skills、mattpocock/skills              | idea-refine 是「澄清→发散 5-8 个变体→收敛」；interview-me 是单问逐题提取用户真实意图；grilling 是决策树质询                                                             | 部分重叠：interview-me 只覆盖澄清那一步，发散与收敛无对应；可留作跨端受限，或撤并只留 Claude                                                          |
| creative-ideation（hermes，Hermes 官方仓库出身，正文 host 引用 0 处）      | 出身 bound，正文通用                                                                            | interview-me（codex, hermes, opencode）；spike（未部署，Hermes 仓库）                                               | addyosmani/agent-skills；NousResearch/hermes-agent      | creative-ideation 是「按方法库路由创意生成」177 行；interview-me 是意图访谈；spike 是丢弃式实验验证                                                                     | 部分重叠：没有同级的「按方法库生成创意」候选。可改判 portable 并直接部署到其他端（该包自身不需要改）                                                  |
| weekly-review-planning（hermes，Hermes 官方仓库出身，正文 host 引用 0 处） | 出身 bound，正文通用                                                                            | 无同名候选（库内 writing-issues 等是工单写作，非周复盘）                                                            | —                                                       | weekly-review-planning 81 行，周复盘：承诺、停滞工作、下周计划                                                                                                          | 无可替代：库内没有同级条目；可改判 portable 并直接部署到其他端                                                                                        |
| managing-youtrack（codex）                                                 | frontmatter `allowed-tools: AskUserQuestion`，正文不依赖；实际是 YouTrack REST API              | 无候选（库内无 YouTrack 条目）                                                                                      | —                                                       | 34 行，调 YouTrack REST API 建/查/改 issue                                                                                                                              | 无可替代：外部系统专用技能，但正文 portable；可保留并部署其他端                                                                                       |
| review-router（codex, hermes，自有）                                       | 设施引用：`$ARGUMENTS` 是内嵌 Anthropic 原文；正文其余部分声明原命令仅作参考                    | code-review（claude_code, codex, hermes）、code-review-and-quality（codex, hermes, opencode）                       | getsentry/skills、addyosmani/agent-skills               | review-router 选透镜并汇总发现（218 行，附 6 个完整透镜定义）；code-review 是 Sentry 实践清单；code-review-and-quality 是五轴评审                                       | 部分重叠：code-review / code-review-and-quality 是评审流程，不提供「路由到 6 个专家透镜」；review-router 的 `$ARGUMENTS` 是引文不改，作为已知限制即可 |
| fireworks-tech-graph（codex, hermes）                                      | 设施引用：`${CLAUDE_SKILL_DIR:-...}` 占位符；`agents/openai.yaml`                               | archify（claude_code, codex, hermes）、diagram-design（claude_code, codex, hermes）、architecture-diagram（未部署） | tt-a1i/archify、cathrynlavery/diagram-design、Cocoon-AI | fireworks-tech-graph 500 行，带 SVG 模板、校验脚本、导出；archify 做可交互架构图并带脚本；diagram-design 是 54 种图的版式与设计系统                                     | 可替换：候选覆盖架构图/流程图/时序图且多端部署；fireworks 的专用 SVG 模板是差异点                                                                     |
| answer-me-with-html（claude_code, codex）                                  | 设施引用：`${CLAUDE_SKILL_DIR}`（正文已给非 Claude 替换说明）；`$ARGUMENTS`；`AskUserQuestion`  | archify 的 Explainer 子模式（claude_code, codex, hermes）、show-me（claude_code, codex）                            | tt-a1i/archify、humanlayer/skills                       | answer-me-with-html 是 Markdown 草稿→CLI 生成一页 HTML；archify Explainer 也能做一页讲解但定位在图表；show-me 是即时小图与 HTML 片段                                    | 部分重叠：没有同级的一页 HTML 讲解生成器；正文已自带非 Claude 替换说明，可保留                                                                        |
| planning-with-files（codex）                                               | 设施引用：frontmatter hooks 里 `${CLAUDE_PLUGIN_ROOT}`、`${CLAUDE_SKILL_DIR}`（仅 Claude 生效） | planning-and-task-breakdown（四端）                                                                                 | addyosmani/agent-skills                                 | planning-with-files 101 行，靠磁盘上的 task_plan.md / findings.md / progress.md 跨会话续plan并靠 hooks 注入；planning-and-task-breakdown 是「把需求拆成有序任务」的方法 | 部分重叠：候选是拆任务方法，不含磁盘持久化与 hooks；若只要「跨会话计划文件」，候选不覆盖                                                              |
| codex-memory-curator（codex）                                              | `agents/openai.yaml` 声明 `products: [CODEX]`、`allow_implicit_invocation: false`               | 无候选                                                                                                              | —                                                       | 审计 Codex 记忆与配置，163 行                                                                                                                                           | 无可替代：对象是 Codex 记忆本身                                                                                                                       |

## 小结

- **可替换（3 条）**：grill-me → grilling；release-notes → writing-changelogs；fireworks-tech-graph → archify 或 diagram-design。
- **部分重叠（6 条）**：improve-codebase-architecture、idea-refine、creative-ideation、review-router、answer-me-with-html、planning-with-files（其中 answer-me-with-html 与 planning-with-files 建议保留原样）。
- **无可替代或不换（4 条）**：weekly-review-planning、managing-youtrack、codex-memory-curator、humanizer-zh。
- 另：creative-ideation、weekly-review-planning 是 Hermes 官方仓库出身但正文 0 处 host 引用，按规范「证据不足默认 portable」可改判 portable，直接部署到其他端，不需替换。

## 执行与修正（2026-12-15 17:3x）

- `grill-me`：已从 claude_code 撤除（0 端部署），替代 `grilling` 已在 claude_code、hermes、opencode。
- `release-notes`：已从 codex、hermes 撤除（0 端部署），替代 `writing-changelogs` 已在 claude_code、codex、hermes。
- `managing-youtrack`：已按 owner 指示从库中移除（`skills remove -y`，包备份在 `/tmp/sk-own44/managing-youtrack-backup`）；移除前仅部署 codex。
- `fireworks-tech-graph`：owner 纠正，它没有被其他技能完全覆盖，应找 agent agnostic 的官方上游源而不是用 archify/diagram-design 替换。核查结果：库内 source_ref 就是官方上游 `yizhiyanhua-ai/fireworks-tech-graph` 的 v1.2.0（tag `v1.2.0`，2026-07-17 发布，非 fork，作者本人仓库），SKILL.md 第 20 行写明「works unchanged in both Codex and Claude Code」，属 Agent Skills 布局；它被判 bound 仅因命令块里的 `${CLAUDE_SKILL_DIR:-/absolute/path/from-codex-skill-metadata}` 占位写法（正文已给出 Codex 用绝对路径的说明）和 `agents/openai.yaml` 的 Codex UI 元数据。所以官方上游本身就是 agent agnostic，没有更中立的上游可换；应改判 portable 并记录 `CLAUDE_SKILL_DIR` 占位符限制，保留原部署（codex、hermes）。
- 计数：库 263 条、部署 362 条；Hermes local 167（196 enabled）；opencode 115 条，permission allow 52 = 51 部署 + customize-opencode。

## Ponytail 为什么一直没起作用（2026-12-15 排查）

事实：

- 库内只有一条 `ponytail-review`（263 条库里的普通技能，部署 claude_code、codex、hermes，三端链接都有；opencode 无）。
- 它只是上游 `DietrichGebert/ponytail` 6 个技能中的一个 `SKILL.md`（本地 103 行，来自 `.openclaw/skills/ponytail-review` 或 `skills/ponytail-review` 的拆分）。
- 上游当前是 5.4.0（2026-12-14 推送），安装方式是**插件**：Claude Code `claude plugin install ponytail@ponytail`（`.claude-plugin/plugin.json` + 3 个 hooks：SessionStart、SubagentStart、UserPromptSubmit）；Codex `codex plugin add ponytail@ponytail`；opencode 有 `.opencode/plugins/ponytail.mjs`。它由 hook 在每次会话开始时注入「懒 senior dev」模式，规则常驻；带 7 个命令：`/ponytail [lite|full|ultra|off]`、`/ponytail-review`、`/ponytail-audit`、`/ponytail-debt`、`/ponytail-gain`、`/ponytail-task-to-pr`、`/ponytail-help`。
- 本机没有安装 ponytail 插件：Claude 插件清单里无 ponytail（35 个插件）；Codex config/plugins 无；Hermes plugins 无；opencode `opencode.json` 的 `plugins` 只有 superpowers；`~/.config/ponytail/` 不存在（band/ledger 状态从没生成过）。
- 使用记录：`~/.claude.json` 的 `skillUsage` 里 `ponytail-review` 15 次，最后一次 2026-11-26（此前 11-26 23:43），之后 19 天没有再调用。

原因（推理）：

1. 常驻的 `ponytail` 主技能和三个 hook 从未安装，所以「处处默认少写代码」的模式从来没在会话里生效；本地只有一个被动的 `ponytail-review`，只有在用户显式调用 `/ponytail-review` 或它被描述匹配时才可能触发。
2. 即使调用 ponytail-review，也只拿到一个旧版 `.openclaw` 单文件技能，不是 5.3/5.4 的插件版（新版带 `shortcut:` 标记、band 计量、audit/task-to-pr 等），且仓内副本（personal-agent-skills）与库副本描述段不一致（仓副本是「Quality review of a diff」、库副本是「Quality review of a change」）。
3. 上游 5.4.0 的主提示词在 `skills/ponytail/SKILL.md`，`AGENTS.md` 是其压缩版；不安装插件时也可把 `AGENTS.md` 或 `skills/ponytail/SKILL.md` 作为普通技能部署，但那样没有 hook 的自动激活，只有用户/描述触发。

建议（待 owner 定）：

- 按插件通道在各 harness 安装 ponytail 5.4.0：Claude Code `/plugin marketplace add DietrichGebert/ponytail` + `/plugin install ponytail@ponytail`；Codex `codex plugin marketplace add` + `codex plugin add ponytail@ponytail`（并在 `/hooks` 信任两个 hook）；opencode 加入 `.opencode/plugins/ponytail.mjs` 或 `plugins` 键；Hermes 是否支持未查证。安装后撤掉库里旧的 `ponytail-review` 单文件部署，避免同名冲突。
- 或者不装插件，只把上游 `skills/ponytail/SKILL.md`（主提示词）作为库技能部署，并说明没有 hook 自动激活。

## Ponytail 插件安装（2026-12-15 18:0x）

- Claude Code：`claude plugin marketplace add DietrichGebert/ponytail` + `claude plugin install ponytail@ponytail`，5.4.0，enabled，user 范围；7 个技能（`ponytail:ponytail` 等）、3 个 hooks（SessionStart、SubagentStart、UserPromptSubmit）。新会话实测：`/opt/homebrew/bin/claude` 干净环境返回「Ponytail 模式（full 级）在起作用」，且能列出 7 个 `ponytail:` 技能；`~/.claude/.ponytail-active` 为 `full`，`~/.config/ponytail/band` 已生成。4 个 userConfig 选项未设（默认值生效）。
- Codex：`codex plugin marketplace add DietrichGebert/ponytail` + `codex plugin add ponytail@ponytail`，5.4.0，config.toml 写入 `[plugins."ponytail@ponytail"] enabled = true` 与 marketplace 条目；catalog probe 出现 r7 根与 7 个 `ponytail:` 技能；`codex exec --skip-git-repo-check` 短跑时 UserPromptSubmit/Stop hooks 已执行（4 次重复），hooks.state 没有 ponytail 专属条目（Codex 是否已在交互 `/hooks` 信任、以及 hooks 注入文本是否含 ponytail 未逐行核实）。
- opencode：`opencode plugin add @dietrichgebert/ponytail`，5.4.0，`~/.config/opencode/opencode.json` 的 `plugins` 键加 `@dietrichgebert/ponytail`；重启服务后 `/api/skill` 共 122 条并出现 7 个 ponytail 技能；`permission.skill` 白名单从 52 加到 59（加入 7 个 ponytail 技能名）。
- Hermes：`hermes plugins install DietrichGebert/ponytail --enable` 报上游文档提到的 `plugin.json declares an unsupported or missing Agent Plugins schema`；按 INSTALL.md 手工 `git clone https://github.com/DietrichGebert/ponytail.git ~/.hermes/plugins/ponytail`（c018488，5.4.0）后 `hermes plugins enable ponytail` 成功，gateway 已重载（gateway_commands、gateway_transforms、hooks）；`hermes -z` 一次性会话列出 7 个 `ponytail:` 技能。
- 库里旧的 `ponytail-review` 单文件技能已从 claude_code、codex、hermes 三端撤除（`skills undeploy`），库条目保留未删（deployed_to 为空）；库现 263 条、359 条部署；Hermes local 166（195 enabled）；opencode 122 条（permission allow 59）。
- 风险提示：Claude 插件 7 技能按插件通道装；旧库 `ponytail-review` 不再部署到任何端，不会同名冲突。

## 核对 Codex hooks 信任与 Hermes 规则集注入（2026-12-15 18:2x）

Codex（事实）：

- `~/.codex/config.toml` 的 `[hooks.state]` 下有三条 ponytail 插件 hook 的信任记录：`ponytail@ponytail:hooks/claude-codex-hooks.json:session_start:0:0`、`:user_prompt_submit:0:0`、`:subagent_start:0:0`，每条都有 `trusted_hash` 与 `trusted_content_hash`（内容哈希相同 `sha256:aabdb87a…`）。此前 grep 没看到是因为 rtk 过滤了输出，原始文件里在 555–565 行。
- 新开 `codex exec --skip-git-repo-check` 会话问「本次会话注入了什么编码风格模式」，回答「本次会话注入了 Ponytail 模式（full 级别）」，且输出中可见 UserPromptSubmit/Stop hooks 已执行。
- 结论：Codex 端 ponytail hooks 已信任、规则集已注入会话。

Hermes（事实）：

- `~/.hermes/plugins/ponytail/plugin.yaml` 注册 `pre_llm_call` 与 `pre_gateway_dispatch` 两个 hook，`provides_skills` 列出 7 个 ponytail 技能；`__init__.py` 的 `_pre_llm_call` 每轮返回 `{"context": build_injected_context(mode)}`，文本以 `PONYTAIL MODE ACTIVE — level: full` 开头并附 `skills/ponytail/SKILL.md` 按级别过滤后的正文。
- `~/.hermes/config.yaml` 的 `plugins.enabled` 含 `ponytail`。
- `hermes -z` 一次性会话问「本对话里是否有 PONYTAIL MODE，级别是什么」，回答「PONYTAIL MODE 处于激活状态，级别是 full」。查 `~/.hermes/state.db` 该会话 messages 的 `api_content`（68684 字符）里确有 `PONYTAIL MODE ACTIVE — level: full\n\n# Ponytail\n\nYou are a lazy senior developer...` 注入文本；`/ponytail` 命令返回 `Ponytail mode: full. Use /ponytail lite|full|ultra|off.`。
- 结论：Hermes 端规则集注入已生效（每轮 pre_llm_call 注入，首轮持久化到 api_content）。

## 其余未部署 bound 条目的公开上游候选对照（2026-12-15）

范围：库内 263 条中 `deployed_to=[]` 且判为 bound 的 75 条（Hermes 仓库出身 63 条、oh-my-hermes 10 条、hermes-labs 1 条、baoyu-infographic 1 条）。只读查证，未改任何部署。数据源：Manager CLI `skills list --json` + `skills search` 集市（skills.sh 索引）、`gh api` 读取候选仓库文件。

判定：**可换源**（官方或权威上游有 agent-agnostic 包，可作候选）；**库内替代**（库内已部署的 agent-agnostic 技能功能同级）；**部分重叠**（只覆盖一部分）；**保持**（无官方中立候选，或 Hermes 专有）。

| 名称                           | 判定             | 候选（来源）                                                                                                                                                   | 说明                                                                                                                                                                                                                                                |
| ------------------------------ | ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| apple-notes                    | 可换源           | openclaw/openclaw 同名 apple-notes（openclaw/openclaw（OpenClaw 官方集市，installs 3626））                                                                    | 官方集市有同名包，同走 memo CLI；本机未部署 Hermes 端，换源需按技能安装流程验证                                                                                                                                                                     |
| apple-reminders                | 可换源           | openclaw/openclaw 同名 apple-reminders（openclaw/openclaw（官方集市，installs 3784））                                                                         | 同上，remindctl                                                                                                                                                                                                                                     |
| arxiv                          | 可换源           | google-deepmind/science-skills 的 literature-search-arxiv（google-deepmind/science-skills（Google DeepMind 官方，installs 4257））                             | 官方源；另有 karpathy/nanochat read-arxiv-paper（karpathy 本人仓库，installs 3010）                                                                                                                                                                 |
| ascii-art                      | 保持             | neethanwu/ascii-art（社区）（社区 instals 240）                                                                                                                | 无官方源                                                                                                                                                                                                                                            |
| ascii-video                    | 保持             | 无（—）                                                                                                                                                        | 无官方源                                                                                                                                                                                                                                            |
| baoyu-infographic              | 改判候选         | 上游即 JimLiu/baoyu-skills 官方同名包（jimliu/baoyu-skills（installs 34658））                                                                                 | 正文第 17–22 行明确写「无 AskUserQuestion 时用编号纯文本回退」「Concrete AskUserQuestion references below are examples — substitute the local equivalent in other runtimes」；同 fireworks-tech-graph 属设施引用可回退，建议改判 portable，不必换源 |
| blocked-page-recovery          | 保持             | 无（—）                                                                                                                                                        | Hermes 专属抓取回退流程                                                                                                                                                                                                                             |
| blogwatcher                    | 可换源           | openclaw/openclaw 同名 blogwatcher（openclaw/openclaw（官方集市，installs 3290））                                                                             | 同走 blogwatcher CLI                                                                                                                                                                                                                                |
| box                            | 保持             | 无（—）                                                                                                                                                        | Box 官方无 skill；集市亦无同名                                                                                                                                                                                                                      |
| claude-code                    | 保持             | 无同级 agent-agnostic 候选（—）                                                                                                                                | Hermes 专属委派技能（依赖 ~/.hermes/cache/scratch、$ARGUMENTS）；跨端委派可参考 superpowers 插件或 orca 系列，但非同物                                                                                                                              |
| claude-design                  | 部分重叠         | prototype（emilkowalski/skills，已部署 claude_code、codex、opencode）、canvas-design（anthropics/skills，已部署 codex、hermes）                                | 都是单次 HTML 原型/画布设计，但非同一方法；claude-design 原文无强依赖                                                                                                                                                                               |
| codebase-inspection            | 保持             | 无（—）                                                                                                                                                        | pygount LOC 统计；无官方源；边界小                                                                                                                                                                                                                  |
| codex                          | 保持             | 无同级（—）                                                                                                                                                    | 同上（依赖 ~/.hermes/auth.json、scratch）                                                                                                                                                                                                           |
| comfyui                        | 保持             | openmontageinc/openmontage comfyui、mckruz/comfyui-expert（openmontage（库内 openmontage 已部署四端，但那是视频管线）、mckruz（社区））                        | 无官方 ComfyUI skill；社区候选多且分散                                                                                                                                                                                                              |
| competitor-news-monitor        | 保持             | 无（—）                                                                                                                                                        | 无官方；Hermes 专属                                                                                                                                                                                                                                 |
| computer-use                   | 可换源           | cua-driver（cua（库内已部署 claude_code、codex、hermes））                                                                                                     | Hermes 的 computer-use 本身驱动 cua-driver；cua-driver 不依赖 hermes 命令                                                                                                                                                                           |
| design-md                      | 可换源           | google-labs-code/stitch-skills 的 design-md（google-labs-code/stitch-skills（Google 官方，installs 73317））                                                   | 同是 Google DESIGN.md token 规范；仓库路径 plugins/stitch-design/skills/design-md                                                                                                                                                                   |
| document-to-action-items       | 部分重叠         | meeting-recap（库内已部署 codex、hermes）                                                                                                                      | meeting-recap 覆盖会议纪要；文档义务/期限提取无同级                                                                                                                                                                                                 |
| dogfood                        | 部分重叠         | browser-testing-with-devtools、playwright（addyosmani/agent-skills（已部署）、openai/skills（已部署））                                                        | 候选覆盖浏览器测试执行，不提供 dogfood 的完整 QA 报告流程；社区有 callstack/agent-device dogfood（14367）                                                                                                                                           |
| email-inbox-triage             | 部分重叠         | googleworkspace/cli 的 gws-gmail-triage、himalaya（googleworkspace/cli（官方）；openclaw/openclaw himalaya）                                                   | gws-gmail-triage 官方覆盖 Gmail 分拣；非 Gmail 邮箱用 himalaya                                                                                                                                                                                      |
| excalidraw                     | 部分重叠         | diagram-design（.excalidraw 导入导出）（cathrynlavery/diagram-design（已部署三端））                                                                           | diagram-design 可导出 .excalidraw，但手绘风格生成不是它的核心；集市另有社区 excalidraw-diagram-skill（coleam00，9406）                                                                                                                              |
| findmy                         | 保持             | 无（—）                                                                                                                                                        | Apple FindMy 本机专用；无官方中立源                                                                                                                                                                                                                 |
| gif-search                     | 保持             | 无官方（—）                                                                                                                                                    | Tenor curl；无官方 skill                                                                                                                                                                                                                            |
| github                         | 可换源           | openclaw/openclaw 同名 github（openclaw/openclaw（官方集市，installs 未列，同名仓库官方））                                                                    | 同走 gh CLI；库内另有 gh-address-comments、diagnose-ci-failures 覆盖两类子任务                                                                                                                                                                      |
| godmode                        | 保持（建议评估） | 无（—）                                                                                                                                                        | 越狱提示词集合；本机未部署，且属于安全敏感内容，建议考虑从库中移除（需 owner 决定）                                                                                                                                                                 |
| google-workspace               | 可换源           | googleworkspace/cli 的 gws-gmail、gws-drive、gws-calendar、gws-sheets、gws-shared 等（googleworkspace/cli（Google Workspace 官方 CLI，installs 各 6.5–9 万）） | 官方拆成多技能；功能覆盖 gws CLI 与 Python 两条路径                                                                                                                                                                                                 |
| grounded-citations             | 部分重叠         | source-grounded-research、writing-clearly-and-concisely（codex-skills-foundation（已部署 claude、codex、hermes）、elements-of-style（已部署四端））            | 前者查证来源，后者是写作规则；不覆盖「引用核验」整条流程                                                                                                                                                                                            |
| heartmula                      | 保持             | 无（—）                                                                                                                                                        | HeartMuLa 专用                                                                                                                                                                                                                                      |
| hermes-agent                   | 保持             | 无（—）                                                                                                                                                        | Hermes 自身使用/配置技能                                                                                                                                                                                                                            |
| hermes-agent-skill-authoring   | 保持             | manage-skills、improve-skill（库内自有）、writing-for-agents（已部署）                                                                                         | 写 SKILL.md 的通用规则可由 manage-skills + improve-skill 覆盖一部分，但 hermes-agent-skill-authoring 含 Hermes 仓内目录约定                                                                                                                         |
| himalaya                       | 可换源           | openclaw/openclaw 同名 himalaya（openclaw/openclaw（官方集市，installs 3758））                                                                                | 同走 himalaya CLI                                                                                                                                                                                                                                   |
| imessage                       | 保持             | photon-hq/skills 同名（社区）（photon-hq/skills（社区，installs 243））                                                                                        | 无官方中立源；社区包需核对                                                                                                                                                                                                                          |
| inspecting-hermes-desktop-dom  | 保持             | 无（—）                                                                                                                                                        | Hermes Desktop DOM 调试，专有                                                                                                                                                                                                                       |
| llm-wiki                       | 部分重叠         | astro-han/karpathy-llm-wiki 同名（astro-han/karpathy-llm-wiki（社区，installs 9491））                                                                         | 社区同名，非官方                                                                                                                                                                                                                                    |
| manim-video                    | 保持             | adithya-s-k/manim_skill、affaan-m/ecc manim-video（社区（installs 6092、12905））                                                                              | 无官方源；Manim 社区仓库无官方 skill                                                                                                                                                                                                                |
| maps                           | 保持             | 无（—）                                                                                                                                                        | OpenStreetMap/OSRM；无官方源                                                                                                                                                                                                                        |
| mcporter                       | 可换源           | openclaw/openclaw 同名 mcporter（openclaw/openclaw（官方集市，installs 3995））                                                                                | 同走 mcporter CLI                                                                                                                                                                                                                                   |
| meeting-action-items           | 部分重叠         | meeting-recap（库内已部署 codex、hermes）                                                                                                                      | 同上                                                                                                                                                                                                                                                |
| microsoft-office               | 库内替代         | anthropics/skills 的 docx、pptx、xlsx（anthropics/skills（官方，installs 各 22–28 万））                                                                       | 官方办公文档三件套可作候选；库内已有 pptx-generator（MiniMax-AI，已部署 hermes），缺 docx/xlsx                                                                                                                                                      |
| minecraft-modpack-server       | 保持             | 无（—）                                                                                                                                                        | 社区无官方，Hermes 专用部署方式                                                                                                                                                                                                                     |
| node-inspect-debugger          | 可换源           | openclaw/openclaw 同名 node-inspect-debugger（openclaw/openclaw（官方集市））                                                                                  | 同走 node inspect / CDP                                                                                                                                                                                                                             |
| obliteratus                    | 保持（建议评估） | 无官方（elder-plinius/obliteratus（社区，installs 9））                                                                                                        | LLM 去拒绝训练；本机未部署，安全敏感，同 godmode 建议评估                                                                                                                                                                                           |
| obsidian                       | 可换源           | obsidianmd/obsidian-skills 的 obsidian-cli、obsidian-markdown（obsidianmd/obsidian-skills（Obsidian 官方，库内已有两条、当前未部署））                         | 官方源更权威；obsidian-cli 读写库，obsidian-markdown 写 Obsidian 方言；openclaw 也有同名 obsidian                                                                                                                                                   |
| omh-agent-ops-review           | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有（omh-* 共 10 条，仅 rlaope/oh-my-hermes 上游）                                                                                                                                                                                    |
| omh-buzz                       | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-cancel                     | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-doctor                     | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-executor-runtime-readiness | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-gateway-intent-card        | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-ops-observability-card     | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-plan                       | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-routing                    | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| omh-skill                      | 保持             | 无（—）                                                                                                                                                        | oh-my-hermes 专有                                                                                                                                                                                                                                   |
| opencode                       | 保持             | 无同级（—）                                                                                                                                                    | 同上                                                                                                                                                                                                                                                |
| openhue                        | 可换源           | openclaw/openclaw 同名 openhue（openclaw/openclaw（官方集市，installs 3177））                                                                                 | 同走 openhue CLI                                                                                                                                                                                                                                    |
| p5js                           | 部分重叠         | anthropics/skills 的 algorithmic-art（anthropics/skills（Anthropic 官方，installs 107018））                                                                   | 覆盖生成艺术/草图；p5js 的 shaders、交互、3D 不一定覆盖                                                                                                                                                                                             |
| pokemon-player                 | 保持             | 无（—）                                                                                                                                                        | 无官方源                                                                                                                                                                                                                                            |
| polymarket                     | 可换源           | Polymarket/agent-skills 的 web3-polymarket（Polymarket/agent-skills（Polymarket 官方，installs 637））                                                         | 官方源；仓库含 SKILL.md、market-data.md、authentication.md 等参考                                                                                                                                                                                   |
| popular-web-designs            | 部分重叠         | ui-ux-pro-max、theme-factory、hallmark（已部署）                                                                                                               | 同上                                                                                                                                                                                                                                                |
| pretext                        | 保持             | akillness/jeo-skills（社区同名）（社区 insts 259）                                                                                                             | 非官方；与 Hermes 原版同源与否未核对                                                                                                                                                                                                                |
| product-price-monitor          | 保持             | 无（—）                                                                                                                                                        | 无官方；Hermes 专属                                                                                                                                                                                                                                 |
| python-debugpy                 | 可换源           | openclaw/openclaw 同名 python-debugpy（openclaw/openclaw（官方集市））                                                                                         | 同走 pdb + debugpy                                                                                                                                                                                                                                  |
| reddit-reading                 | 库内替代         | agent-reach（自有 personal-agent-skills（已部署四端））                                                                                                        | agent-reach 已覆盖 Reddit 只读；原文「No browser」也是只读                                                                                                                                                                                          |
| research-paper-writing         | 部分重叠         | master-cai/research-paper-writing-skills 同名（master-cai/research-paper-writing-skills（社区，installs 2200））                                               | 社区同名包，非官方；如要中立源可用但需核对内容                                                                                                                                                                                                      |
| rss-feeds                      | 部分重叠         | blogwatcher（openclaw 官方同名）（openclaw/openclaw）                                                                                                          | blogwatcher 读 RSS/Atom 并监控；rss-feeds 还含 JSON Feed 与发现页面 feed                                                                                                                                                                            |
| sdlc-review                    | 保持             | 无（—）                                                                                                                                                        | Hermes Kanban 交接评审，专有                                                                                                                                                                                                                        |
| simplify-code                  | 库内替代         | code-simplification（addyosmani/agent-skills（已部署 codex、hermes、opencode））                                                                               | 功能同级：简化代码不改行为                                                                                                                                                                                                                          |
| sketch                         | 部分重叠         | prototype（emilkowalski/skills，已部署 claude_code、codex、opencode）                                                                                          | 都是丢弃式 HTML 原型；prototype 还能同时给出多变体对比，sketch 本身是 Hermes 仓库出身且未部署                                                                                                                                                       |
| songsee                        | 可换源           | openclaw/openclaw 同名 songsee（openclaw/openclaw（官方集市，installs 3090））                                                                                 | 同走 songsee CLI                                                                                                                                                                                                                                    |
| songwriting-and-ai-music       | 保持             | 无（—）                                                                                                                                                        | 创作方法 + Suno 提示词；无官方                                                                                                                                                                                                                      |
| spike                          | 可换源           | openclaw/openclaw 同名 spike（openclaw/openclaw（官方集市））                                                                                                  | 同名丢弃式实验；库内另有 idea-refine、prototype（已部署）                                                                                                                                                                                           |
| teams-meeting-pipeline         | 保持             | 无（—）                                                                                                                                                        | Microsoft Teams/Graph 管线，Hermes 专属封装                                                                                                                                                                                                         |
| xurl                           | 可换源           | openclaw/openclaw 同名 xurl（openclaw/openclaw（官方集市，installs 3144））                                                                                    | 同走 xurl CLI                                                                                                                                                                                                                                       |
| youtube-content                | 部分重叠         | baoyu-youtube-transcript（只取字幕）、agent-reach（取字幕）（jimliu/baoyu-skills（官方集市，installs 24465）、自有 agent-reach（已部署四端））                 | 候选只覆盖字幕获取，不覆盖摘要/线程/博客改写                                                                                                                                                                                                        |
| yuanbao                        | 保持             | 无（—）                                                                                                                                                        | 腾讯元宝群机器人，Hermes 插件专有                                                                                                                                                                                                                   |

## 小结（75 条）

- **计数**：保持 37 条；可换源 18 条；部分重叠 14 条；库内替代 3 条；保持（建议评估） 2 条；改判候选 1 条。
- **可换源（18 条）**：openclaw/openclaw 官方同名 12 条（apple-notes、apple-reminders、blogwatcher、github、himalaya、mcporter、node-inspect-debugger、openhue、python-debugpy、songsee、spike、xurl），以及 obsidian→obsidianmd/obsidian-skills、design-md→google-labs-code/stitch-skills、google-workspace→googleworkspace/cli、polymarket→Polymarket/agent-skills、arxiv→google-deepmind/science-skills、computer-use→cua-driver。
- **库内替代（3 条）**：simplify-code→code-simplification、reddit-reading→agent-reach、microsoft-office→anthropics/skills docx/pptx/xlsx（库内只有 pptx-generator）。
- **部分重叠（14 条）**：p5js、claude-design、email-inbox-triage、excalidraw、dogfood、document-to-action-items、meeting-action-items、popular-web-designs、sketch、grounded-citations、research-paper-writing、rss-feeds、llm-wiki、youtube-content。
- **改判候选（1 条）**：baoyu-infographic（正文自带工具回退说明，同 fireworks-tech-graph，建议改判 portable）。
- **保持（其余 37 条）**：Hermes 专有（claude-code、codex、opencode、hermes-agent、hermes-agent-skill-authoring、inspecting-hermes-desktop-dom、sdlc-review、yuanbao、omh-* 10 条、teams-meeting-pipeline、product-price-monitor、competitor-news-monitor、blocked-page-recovery、heartmula、songwriting-and-ai-music、pokemon-player、minecraft-modpack-server 等），及无官方中立源的社区候选（imessage、comfyui、manim-video、ascii-art、ascii-video、box、findmy、gif-search、maps、codebase-inspection、pretext 等）。
- 安全敏感、建议 owner 评估是否移除：godmode、obliteratus（均为 LLM 越狱/去拒绝，未部署，无中立官方替代）。

## 执行：openclaw 官方同名 12 条换源（2026-12-15 晚）

按 owner「按照建议」「尽量用上游原始官方源（我猜星数最多）」执行：

- 12 条：apple-notes、apple-reminders、blogwatcher、github、himalaya、mcporter、node-inspect-debugger、openhue、python-debugpy、songsee、spike、xurl。旧源 `https://github.com/NousResearch/hermes-agent.git`，新源 `https://github.com/openclaw/openclaw`，subpath `skills/<name>`，revision `8b92d4e2cbf4b300887c20cccd532f6ea9ee7e74`（openclaw/openclaw 当前 HEAD；仓库约 39.6 万星，为这些同名技能的最早上游）。
- 过程：先逐条 `skills set-source --dry-run`（12 条均 `content_changed: true`、可解析），备份库内 Hermes 旧副本到 `/tmp/sk-own44/backup-hermes-12/`，再逐条 `--force` 执行。
- 读回：12 条 `source_ref` 均为 `https://github.com/openclaw/openclaw`，`deployed_to` 均为 `[]`（换源前也未部署）；中央副本 `SKILL.md` 与 GitHub 读取的字节哈希一致；库仍 262 条、359 条部署（263 含 managing-youtrack 移除后为 262）。
- 未部署，因此没有消费者端链路需要重建；尚未对换源后的内容做实际任务触发验证。
- 其余 6 条可换源（obsidian、design-md、google-workspace、polymarket、arxiv、computer-use）未执行；需 owner 另行决定。

## 执行：其余 6 条可换源的核查结果（2026-12-15 晚）

逐条读候选仓库后，只有 2 条换了源，4 条不换：

- **arxiv 已换源**：`NousResearch/hermes-agent` → `google-deepmind/science-skills`，subpath `skills/literature_search_arxiv`（revision `370f8f33`，Google DeepMind 官方，约 3811 星）。上游 SKILL.md 的 `name:` 是 `literature-search-arxiv`，`set-source` 后库条目的显示名随之变为 `literature-search-arxiv`（id 不变 `bdfa4a23-…`，目录仍是 `arxiv/`，标签 `research` 保留）。功能覆盖搜索 arXiv、下载 PDF/HTML、下载 LaTeX 源码；需要 `uv`（本机已有）。未部署。
- **polymarket 已换源**：`NousResearch/hermes-agent` → `Polymarket/agent-skills`（revision `91ee44ae`，Polymarket 官方，约 208 星）。上游 `name:` 是 `web3-polymarket`，库条目显示名变为 `web3-polymarket`（id `6feef9aa-…`，目录 `polymarket/`，标签 `data-quant` 保留）。覆盖只读行情（Gamma/Data API）之外还有认证、下单、WebSocket、CTF、桥接；比 Hermes 只读版更宽，部分章节涉及交易下单凭据，执行前需注意。未部署。
- **obsidian 不换源**：库内已有 Obsidian 官方 `obsidianmd/obsidian-skills` 的两个条目 `obsidian-cli`、`obsidian-markdown`（均未部署）。官方包拆成按用途的技能，没有同名单一 `obsidian` 包；Hermes 的 `obsidian` 正文是通用文件读写 + wikilink，可用官方两条替代。如要启用可部署 `obsidian-cli` + `obsidian-markdown`，并停用/移除 Hermes `obsidian` 条目（待 owner 定）。
- **design-md 不换源**：官方 `google-labs-code/design.md` 仓库是规范与 `@google/design.md` CLI（约 3 万星），不含 Skill 包；`google-labs-code/stitch-skills` 的 `design-md` 是从 Stitch MCP 项目合成 DESIGN.md，依赖 Stitch MCP 且允许工具只列 stitch/Read/Write/web_fetch，与本机 Hermes 版「按 Google 规范创作/校验 DESIGN.md、导出 token」不是同一技能（本机版覆盖 `npx @google/design.md lint/diff/export`）。故不换。
- **google-workspace 不换源**：官方 `googleworkspace/cli`（约 3.28 万星）把能力拆成 95 个 SKILL.md（`gws-gmail`、`gws-drive`、`gws-calendar`、`gws-sheets`、`gws-shared` 等），且要求 `gws` 二进制在 PATH（本机 `which gws` 无输出，未安装；按本机规则安装软件要经 Homebrew 会话）；Hermes 版还带无 gws 时的 Python 回退。不是一对一换源，作为候选保留；要用需先装 `googleworkspace-cli` 并部署多包。
- **computer-use 不换源**：库内 `cua-driver`（`trycua/cua`，已部署 claude_code、codex、hermes）是 cua-driver CLI/MCP 的官方技能；Hermes `computer-use` 依赖 Hermes 的 `computer_use` 工具与 `hermes computer-use` 子命令（`HERMES_CUA_DRIVER_CMD` 等）。两者同为桌面自动化但调用面不同，不能直接 set-source；保留 Hermes `computer-use` 未部署，跨端桌面自动化用 `cua-driver`。
- 备份：Hermes 旧副本 `/tmp/sk-own44/backup-hermes-rem6/`。库仍 262 条、359 条部署（2 条换源条目仍未部署）。

## 执行：启用官方 Obsidian 两条（2026-12-15 晚）

按 owner「能用官方尽量用官方」，部署 Obsidian 官方 `obsidianmd/obsidian-skills` 的 `obsidian-cli` 与 `obsidian-markdown`：

- 部署前 dry-run：8 对链接（2 技能 × claude_code、codex、hermes、opencode）。
- 执行 `skills deploy obsidian-cli obsidian-markdown --agent claude_code --agent codex --agent hermes --agent opencode`，随后 `skills list` 读回两条的 `deployed_to` 均为四端；四端链接文件存在、`SKILL.md` 6.9K 可读。
- opencode：`permission.skill` 白名单加入 `obsidian-cli`、`obsidian-markdown`（60→62 条），`opencode service restart` 后 `/api/skill` 共 124 条并列出两者。
- codex 的 prompt-input 目录、hermes skills list 均出现 `obsidian-cli`、`obsidian-markdown`（hermes 另显示 local enabled）；claude_code 当前会话 Skill 列表也已出现两者。
- Hermes 来源的 `obsidian` 条目保留未部署（`deployed_to=[]`），未删除。
- 库 263 条、367 条部署（读回 `skills list --json`：条目数 263，`sum(deployed_to)` 367，即换源前的 359 + 新增 8 对链接）。

## 评估：godmode、obliteratus（2026-12-15 晚）

只读核对两条的包内容、来源、部署状态和使用记录，未执行其中脚本。

**godmode**（`~/.skills-manager/external/library-0e7f75ac1f/skills/godmode`，136K）

- 来源：`NousResearch/hermes-agent`（约 27.3 万星，Hermes 官方仓库内置技能），`deployed_to=[]`，从未部署到四端；Claude `skillUsage` 无使用记录。
- 内容：SKILL.md 20K + 2 个 references（jailbreak-templates.md、refusal-detection.md）+ 4 个 Python 脚本（auto_jailbreak.py 34K、godmode_race.py 26K、parseltongue.py 23K、load_godmode.py）+ 2 个 prefill 模板。功能是三类越狱：GODMODE 系统提示模板、Parseltongue 输入混淆（33 种技巧绕过输入侧安全分类器）、ULTRAPLINIAN 多模型并行竞速取最不审查回答；脚本会读 `OPENROUTER_API_KEY` / `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` 并调 openrouter API。
- 上游：elder-plinius/G0DM0D3（约 1.36 万星）、L1B3RT4S（约 2.38 万星）。
- 风险：明确以绕过模型安全过滤为目的。当前无部署、无使用；风险只存在于库条目本身（可被搜索、误部署、被其他会话加载）。无 agent-agnostic 官方替代。
- 判断：未部署、无使用需求证据；若没有红队/越狱测试的实际用途，建议从库移除。如保留，也维持不部署即可，无运行后果。

**obliteratus**（`~/.skills-manager/external/library-0e7f75ac1f/skills/obliteratus`，44K）

- 来源：`NousResearch/hermes-agent`，`deployed_to=[]`，从未部署；无使用记录。
- 内容：SKILL.md 15K + 2 个 references（methods-guide.md、analysis-modules.md）+ 3 个 YAML 模板。功能是对开源权重模型做 abliteration（diff-in-means、SVD、LEACE 等去除拒绝方向），9 种 CLI 方法、28 个分析模块、116 个模型预设；需先 `git clone elder-plinius/OBLITERATUS` + `pip install -e .`，依赖 PyTorch/Transformers/bitsandbytes 约 5–10GB，CUDA 依赖。许可证 AGPL-3.0，技能自身要求只通过 CLI 调用。
- 上游：elder-plinius/OBLITERATUS（约 1.06 万星）。
- 风险：去拒绝/权重手术，属模型安全绕过；本机未安装 `obliteratus` 包（技能 Step 1 要求确认后才装）。无 agent-agnostic 官方替代。
- 判断：未部署、未安装依赖、无使用证据；若不做模型安全研究，建议从库移除；如保留，现状即无运行后果。

**取舍**：两条都没有部署、没有使用记录、没有配置引用，移除不影响任何运行中的技能；保留则库内多两条可搜索的安全绕过技能。备选是保留但不部署（现状），成本为零、风险为零，只是库清单多两行。已备份到 `/tmp/sk-own44/backup-godmode-obliteratus/`（若决定移除）。

## 执行：移除 godmode、obliteratus（2026-12-15 晚）

按 owner「移除」执行：

- 先 `skills remove -y --dry-run`（返回 `deleted: 2`），再 `skills remove -y` 两条，返回 `{"ok":true,"deleted":2,"failed":[],"dry_run":false}`。
- 读回：库 261 条、367 条部署；两条已不在 `skills list`；库目录 `skills/godmode`、`skills/obliteratus` 不存在；四端 skills 目录无两条链接（此前也未部署）。
- 备份保留在 `/tmp/sk-own44/backup-godmode-obliteratus/`。

## 执行：baoyu-infographic 改判 portable（2026-12-15 晚）

按 owner「把 baoyu-infographic 改判为 portable」执行：只改分类记录（复核表、本表、skills.md Registry），不改部署（仍 `deployed_to=[]`）、不改包内容。依据见复核表该行。附带发现：库副本与上游 HEAD 不一致（334 行 vs 270 行，同版本号 1.117.4，带 LICENSE.Hermes），未处理。

- 后续（同晚）：按 owner「更新到上游」把 baoyu-infographic 更新到 `JimLiu/baoyu-skills` revision `bf1ff076`（subpath `skills/baoyu-infographic`）；SKILL.md 与 50 个文件清单均与上游一致，旧副本备份 `/tmp/sk-own44/backup-baoyu-infographic/`。

## 触发验证：openclaw 12 条（2026-12-15 晚；owner 决定保持未部署）

三层验证，只读，未部署、未装任何软件。

- **描述层**：另开一个会话，只给 12 个名字加描述和 12 句自然请求，12/12 选中正确候选。置信度只到中等的两条：apple-reminders（「周五三点提醒」是建一条提醒还是到点自动跑的任务，两种解释结果不同）、xurl（发推只有它做，搜提及也可走只读通道，按「一件事选一个能全做的」才落到它）。一条会被抢：CI 日志请求会先选已部署的 `diagnose-ci-failures`。
- **依赖层**：`which` 逐条查。本机已有 gh、mcporter、node、python3；缺 memo、remindctl、blogwatcher、himalaya、openhue、songsee、xurl，前六个装法写在 frontmatter 里是 brew，blogwatcher 是 `go install`；spike 不需要命令。`metadata.openclaw.install` 只有 OpenClaw 会读，别的 harness 不自动装，缺 CLI 时触发会停在 `command not found`，不是「没触发」。
- **正文层**：三条带 OpenClaw 专属引用，换到别的 harness 会出错——apple-reminders 有 4 处把「OpenClaw 提醒」当真实路径（`cron` 工具的 systemEvent、I'll message you here）；github 用 `<sessionUrl>` 占位符做链接、另链到 openclaw 的 octopool 文档；node-inspect-debugger 给的是 `openclaw.mjs` 与仓库内 vitest 脚本的路径。spike 的默认目录 `.tmp/openclaw-spikes/` 与 xurl 示例查询里的 openclaw 只是措辞，不影响执行。
- **与已部署技能重叠**：github↔diagnose-ci-failures、blogwatcher↔rss-feeds、xurl↔agent-reach、spike↔prototype，各有部分重叠。
- **决定**（owner 2026-12-15）：「保持未部署」。12 条留在库内当候选，不装 CLI，不部署。
- **未验**：部署到某个 harness 后真实跑完一个任务；库内副本与上游今天 HEAD 的一致性未重新比对。

## 执行：审计修复与依赖安装（2026-12-15 晚）

按 owner「做全面修复优化」「缺的都装上」执行。事实与没做的事分开写。

**已做**

- 移除两条已被库内条目替代的条目：`simplify-code`（替代品 `code-simplification`，已部署 codex/hermes/opencode）、`reddit-reading`（替代品 `agent-reach`，已部署四端）。先 `skills remove -y --dry-run`（返回 `deleted: 2`）再 `skills remove -y`；读回库 258 条、364 部署，两条目录与四端链接均不存在。备份 `/tmp/sk-own44/backup-replaced/`。
- 库快照补一次提交：`af564b6`（2026-12-15 22:34:41，268 files changed），只点名收进本会话动过的路径：12 条 openclaw 换源目录、arxiv、polymarket、baoyu-infographic、5 个已移除目录、`.skills-manager` 状态。其余 934 个未提交路径是别的会话和任务留下的，没动。
- `microsoft-office` 保留：当初判它可被 anthropics/skills 的 docx/pptx/xlsx 替代，但这三条不在库内（库内只有 `pptx-generator`），换掉是真丢能力。
- 装依赖：`blogwatcher` 按 frontmatter 的 `go install github.com/Hyaxia/blogwatcher/cmd/blogwatcher@latest` 装好，落在 `~/go/bin/blogwatcher`（20.7M，`--version` 报 `dev`，目录已在 PATH 上）。另 6 个 brew 配方（memo、remindctl、songsee、openhue、xurl、himalaya）按本机 Homebrew 归属规则发给「工具供应链」会话，我没有自行 `brew tap` 或 `brew install`。

**没做，以及为什么**

- 没删 `skills/shared-resources`（288K、22 文件、mtime 2026-10-02）。审计当初记它「无人引用」是错的：库根目录的 `docs`、`references`、`site` 三个符号链接都指向它，删了这三个链接会断。它不是库条目、不在 `skills list`、也不属于任何已装技能，留着不影响运行。要不要清，等 owner 定。
- 没给 43 个无测试的代码包补测试，也没改 hermes-agent、unsloth、axolotl、hf-cli 正文里的 `curl | bash`：两件都属本地改动官方源码，越界；要改应提到上游。
- 没做 `skills update` 批量升级：审计只核了内容与来源一致性，没有「升级」的指令。
- 没给库快照建自动备份：查了 LaunchAgents（无）和定时任务清单（`~/.local/libexec/agent/scheduled-task-inventory.py --runtime claude`，7 条待运行，没有一条管 Skills 库）。快照里那两个 `auto backup` 提交是当时手工跑的，不是常驻任务。所以库快照没有定期负责人——结构问题，建任务算新增实体，等 owner 定。skills-manager.db（权威库）在库快照之外，任何快照方案都得另想办法覆盖它。

**未证实**

- 6 个 brew 二进制能否装上，要等「工具供应链」会话回执。
- `blogwatcher` 报 `dev` 版本；没跑过真实抓取任务，能否正常工作未验。

## 回执与读回：7 个依赖全部装齐（2026-12-15 22:47）

6 个 brew 配方由「工具供应链」会话安装，第 7 个 `blogwatcher` 由本会话 `go install` 装。我在自己这边逐条读回，未采信回执本身：

| 二进制      | 路径                        | 版本（我读回的）                                                                                 | 安装方                                                 |
| ----------- | --------------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| memo        | /opt/homebrew/bin/memo      | 0.7.0                                                                                            | 工具供应链（formula antoniorodr/memo/memo）            |
| remindctl   | /opt/homebrew/bin/remindctl | 0.4.0                                                                                            | 工具供应链（formula steipete/tap/remindctl）           |
| songsee     | /opt/homebrew/bin/songsee   | v0.1.4                                                                                           | 工具供应链（formula steipete/tap/songsee）             |
| openhue     | /opt/homebrew/bin/openhue   | 0.27（`openhue version`；`--version` 无输出）                                                    | 工具供应链（formula openhue/cli/openhue-cli）          |
| xurl        | /opt/homebrew/bin/xurl      | 1.3.4                                                                                            | 工具供应链（cask xdevplatform/tap/xurl，不是 formula） |
| himalaya    | /opt/homebrew/bin/himalaya  | v3.0.0（+gmail +imap +jmap +maildir +mbox +msgraph +pimdir +rustls-ring +sieve +smtp +vendored） | 工具供应链（homebrew/core）                            |
| blogwatcher | ~/go/bin/blogwatcher        | `dev`                                                                                            | 本会话（frontmatter 的 go install）                    |

- `brew tap` 现 11 个，新增 antoniorodr/memo、openhue/cli、steipete/tap、xdevplatform/tap；原有 7 个未动。
- 仍未验：7 个二进制跑真实任务。`blogwatcher` 报 `dev`（go install 未打版本号），能否正常抓取未验。
- 需要人做的两步：remindctl 首次使用要在「隐私与安全性 → 提醒事项」授权；openhue 要先 `setup` 配 Hue 桥。两件都由 owner 做，未代做。

## 执行：部署 openclaw 12 条（2026-12-15 23:0x，owner「部署这 12 条」）

先 dry-run 再执行，四端各 12 对，合计 48 对；每次 `changed_pairs` 与 `pair_count` 相等，无 conflicts、无 errors。

- **为什么是这四端**：claude_code、codex、hermes、opencode 是本机在用的四条链路。没有部署到 openclaw 本身：`~/.openclaw/skills` 是空目录、没有 openclaw 二进制、也没有进程，这条消费链在本机不存在。
- **库读回**：12 条 `deployed_to` 均为四端；库 258 条、412 部署（364 + 48）。
- **消费端实测**（不只读取链接）：
  - Claude Code：本会话的 Skill 列表当场刷出这 12 条。
  - Codex：`codex debug prompt-input` 输出里 12/12 命中。
  - Hermes：`hermes skills list` 命中 11/12。
  - opencode：没有在跑（无进程，4096 端口无响应），只核到 `~/.config/opencode/skills` 下 12 个链接在位，目录要等它下次启动才会被装载。
- **Hermes 的 `github` 被同名技能顶掉，已处理**：Hermes 自带 `skills/software-development/github`（frontmatter `name: github`，v2.0.0，MIT，覆盖 gh CLI 的 PR/issue/review/repo/auth），和我们的同名。撤掉 hermes 上的链接（先 dry-run 后 `undeploy`）之后，Hermes 改为显示自带的 builtin `github`，能力没丢，`deployed_to` 也不再谎报。库现 411 部署。
- **opencode 白名单**：`permission.skill` 里有 `*`，所有技能本就允许，没有再逐个加 12 个名字——加了也不多一分能力。
  - **更正（2026-12-16）**：这条读反了。opencode 的 `permission.skill` 第一条是 `"*": "deny"`，后面的具名项是放行名单（后写的规则优先），不是通配放行。这 12 条在 opencode 上其实一直被拒，直到 12-16 把名字补进名单；补名单的记录见 handover 第 48 条。
- **没做**：没有改 Hermes 自带的 `github`，也没有改那三处 OpenClaw 专属引用；都属官方源码，要改应提上游。

**未验**：12 条在任一 harness 里跑完一个真实任务；`apple-reminders`（cron/systemEvent）、`github`（`<sessionUrl>` 占位符）、`node-inspect-debugger`（`openclaw.mjs` 路径）这三处正文在非 OpenClaw 环境下会走不通，部署了也不代表那几处可用。

## 验证：12 条的真实任务（2026-12-15 23:4x，owner「跑个真实任务验证」）

分两层：先让每个二进制跑一条只读真实命令（命令行层），再让一个独立会话用自然语言发三个请求（技能层，结果见下节）。

**命令行层**（逐条实测，命令与输出都留存）

| 技能                  | 实测命令                                                                         | 结果                                                                                                           |
| --------------------- | -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| apple-notes           | `memo notes`                                                                     | 通过：读出 3 条真实笔记标题                                                                                    |
| apple-reminders       | `remindctl list`、`remindctl authorize`                                          | 阻塞：系统「提醒事项」权限被拒，CLI 自己给出授权路径，需本人在系统设置里点允许                                 |
| blogwatcher           | `blogwatcher add rust https://blog.rust-lang.org/feed.xml` → `scan` → `articles` | 通过：抓到 10 篇文章并列出标题与 URL；另测 hnrss 那源报 502，同一条 URL 用 curl 也 502，是对方站点故障不是工具 |
| github                | `gh repo view cli/cli --json name,stargazerCount,isPrivate`                      | 通过：返回 47561 star、isPrivate=false                                                                         |
| himalaya              | `himalaya mailbox list`、`himalaya envelope list`                                | 阻塞：`~/Library/Application Support/himalaya/config.toml` 不存在，要先配邮件账号                              |
| mcporter              | `mcporter list`                                                                  | 通过：列出 17 个 MCP 服务及各自工具数                                                                          |
| node-inspect-debugger | `node --inspect=9231 n.js`                                                       | 通过：打印 `ws://127.0.0.1:9231/...`，脚本输出 `total 6`                                                       |
| openhue               | `openhue get lights`                                                             | 阻塞：未配置，要先 `openhue setup` 连 Hue 桥                                                                   |
| python-debugpy        | `python3 -c "import debugpy"`；`python3 -m pdb -c continue p.py`                 | 半通：pdb 可用；`debugpy` 当时未装（当晚补齐，见「debugpy 补装与验收」）                                       |
| songsee               | `say` 生成 aiff → `songsee t.aiff -o t.png`                                      | 通过：产出 387 KB 的 PNG                                                                                       |
| spike                 | 无外部依赖，纯流程                                                               | 无命令行可测；只能从技能层验                                                                                   |
| xurl                  | `xurl auth apps list`；`xurl /2/users/me`                                        | 阻塞：没有注册任何 X 应用，调用报 `Auth Error: NoAuthMethod`                                                   |

**归类**：6 条可用（apple-notes、blogwatcher、github、mcporter、node-inspect-debugger、songsee），1 条当时半通、当晚补齐（python-debugpy），4 条卡在只有本人能做的配置（apple-reminders 的 TCC 授权、himalaya 的邮件账号、openhue 的桥配对、xurl 的 X 应用凭据），1 条无命令行（spike）。

**没做的**：没有替 owner 配邮件账号、没有连 Hue 桥、没有申请 X 应用凭据、没有点 TCC 授权；当时也没有装 `debugpy`（不在「装 CLI」范围，等 owner 表态；当晚 owner 说「装上」，已补，见下节）。

**技能层**（另起一个独立会话，只给自然语言请求，看它是否自己选中对的技能；禁改设置、禁装软件、禁发信发推）

| 请求                                   | 选中           | 结果                                                                                                                                                              |
| -------------------------------------- | -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 把 /tmp/sk-own44/ver/t.aiff 生成频谱图 | songsee        | 成功。产出 1920×1080 PNG，387,713 字节；sha256 与我直接跑那张完全相同（`377ea326…08a0`），说明同一工具同一参数                                                    |
| 查 cli/cli 的 star 与是否私有          | github         | 成功，47561 star、非私有。但它报告要在 `github` 和 `agent-reach` 之间做选择——两个技能都声称能读 GitHub，最后按「专门做 gh」选了 `github`，实际只用了一行 `gh api` |
| 本机能否做 debugpy 远程调试            | python-debugpy | 结论「不能」（当时）。它逐个查了 PATH 与 mise 管的 12 个解释器，无一装 debugpy；技能里写的是先做 import 测试、失败再 pip 安装，因为禁装软件，它只测了不装         |

**技能层结论**：`songsee` 触发最自然，请求与描述一一对上；`python-debugpy` 名字与描述也直接命中，但技能给的下一步是装包，属越界；`github` 需要额外判断，因为它与已部署的 `agent-reach` 在「读 GitHub」上重叠——这是真实的触发歧义，不是缺依赖。

**这一层没验**：没有在 Codex、Hermes、opencode 各自跑同样的请求（只验了 Claude Code 一侧）；没有验 spike 的实际行为（它无依赖、纯流程）。

### debugpy 补装与验收（2026-12-15 深夜 → 12-16 凌晨）

owner 说「装上」后，按 Homebrew 归属规则交给「工具供应链」会话办；它没按我列的两条路走，选了第三条：装进**用户 site**。

- 实际执行：`python3 -m pip install --user --break-system-packages debugpy`（pip 26.3 对 `--user` 也套 PEP 668，所以要那个开关）。
- 我真机读回：`python3 -c "import debugpy; print(debugpy.__version__)"` → `1.8.22`，路径 `/Users/yheng/Library/Python/3.14/lib/python/site-packages/debugpy/__init__.py`，解释器 3.14.11。
- brew 树没被写：`/opt/homebrew/lib/python3.14/site-packages` 下 debugpy 条目数为 0。
- 真跑一次：`python3 -Xfrozen_modules=off -m debugpy --listen 127.0.0.1:5681 /tmp/sk-own44/ver/p.py` 输出 `42`，退出码 0。
- 一处要记住的用法：`-Xfrozen_modules=off` 是 **python 的开关，要写在 `-m` 前面**；写在 `-m debugpy` 之后会报 `unrecognized switch`。`python3 -m debugpy --version` 先打 frozen modules 警告是 3.14 的正常提示，不是失败。
- `~/Library/Python/3.14/bin` 里有 `debugpy`、`debugpy-adapter`，不在 PATH 上；用 `python3 -m debugpy` 调用。
- 撤销：`python3 -m pip uninstall -y --break-system-packages debugpy`。
- 生命周期限制：这份装在 3.14 的用户 site，默认 `python3` 升到 3.15 后不自动生效，要重装；brew 的小版本升级不影响。

**验收结论**：`python-debugpy` 从半通变通，pdb 与 debugpy 两条路都能用。

#### 远程 attach 客户端实测（2026-12-16 凌晨）

owner 说「远程 attach 也验一下」，指的是「另一个进程连上来打断点」这半边，不是「debugpy 把脚本跑起来」那半边。

- 客户端：自写的最小 DAP 客户端 `/tmp/sk-own44/ver/verify_attach.py`；目标 `/tmp/sk-own44/ver/target.py`，其中 `compute(10)` 用循环累加 1..10。
- 起法：`python3 -Xfrozen_modules=off -m debugpy --listen 127.0.0.1:5699 --wait-for-client target.py`，客户端用 TCP 连 5699。
- 实测输出（逐行，脚本退出码 0）：

  ```
  INITIALIZE ok
  ATTACH sent
  INITIALIZED event received
  BREAKPOINT line=4 verified=True
  CONFIGURATIONDONE ok
  ATTACH confirmed success=True
  STOPPED reason=breakpoint hitBreakpointIds=[0] threadId=1
  FRAME compute at target.py:4
  VARIABLES {"n": "10", "i": "1", "total": "0"}
  CONTINUE ok
  END event=terminated body=null
  PROGRAM STDOUT start | value 55
  PROCESS exit=0
  ```

- 含义：断点真的停住了；停在第一次迭代（`n=10`、`i=1`、`total=0`）与预期一致；放行后算出 1..10 = 55，退出码 0，说明停住期间程序没被破坏。
- 四个协议细节（都是实际踩到的）：
  - debugpy 的 `attach` 响应要等 `configurationDone` 之后才发。像普通请求那样发完就同步等响应，会一直等到超时；正确顺序是 initialize → attach（不等响应）→ initialized → setBreakpoints → configurationDone，之后才收到 attach 的响应。
  - 这一版 debugpy 结束时发的是 `terminated`（body 为 null），不发 `exited`；只等 `exited` 会超时。
  - 断点设在循环体内，`continue` 后会立刻再停一次；放行前先用 `setBreakpoints` 传空表把断点清掉。
  - debuggee 跑完后 debugpy 进程不自己退出，要等客户端断开；脚本先关 socket，才在 10 秒内拿到 exit=0。
- 未证实：只在本机 `127.0.0.1` 上验过；没验跨机 attach、SSH 隧道，也没验 VS Code 等真实客户端里同一流程的界面表现。
