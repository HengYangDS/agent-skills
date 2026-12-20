# 按场景盘点全部技能（2026-12-16）

owner 12-16 的要求：「整理下所有 skills 的场景；我们按照每个场景来盘点 查缺补漏，并且尽量用上游官方权威源 同定位和场景下，也要分析细分差异，追求最佳实践」。

## 怎么做的

- 范围：541 条。其中库 259 条；Claude 插件技能 66 条，另有已关闭插件 69 条；Codex 插件 49 条（含已关闭插件 19 条）；Codex 系统 7 条；Hermes 自带 33 条；`~/.agents/skills` 5 条；`~/.omh/skills` 10 条；Claude 应用与命令行自带 24 项。每条只归一个场景，按它的主要用途。清单与归类在 `/tmp/sk-own44/scenes/classified.json`，各场景明细在 `/tmp/sk-own44/scenes/packets/S01.md` 到 `S20.md`。
- 深查：6 个只读子代理分组复核（G1 至 G6），各读正文、用 `gh api` 查上游，原始报告在 `/tmp/sk-own44/scenes/out/G1.md` 到 `G6.md`。下面的结论由我汇总，凡是我另外实测或核实过的，写明时间和方法。
- 已定的事不再重议：superpowers 与 ponytail 走各端插件通道；厂商自带不动；Notion、Obsidian、openclaw 12 条的选源；archify 讲解页按需。

## 一、各场景在四个端上的覆盖

数字是各端实际能用的条数。opencode 只算放行名单里的；插件技能如未进名单，不算。

| 场景                   | 条目 | Claude | Codex | Hermes | opencode |
| ---------------------- | ---- | ------ | ----- | ------ | -------- |
| S01 需求澄清与计划     | 23   | 7      | 10    | 9      | 6        |
| S02 编码实现与工程纪律 | 31   | 10     | 19    | 12     | 8        |
| S03 调试与诊断         | 9    | 6      | 5     | 4      | 3        |
| S04 代码评审与质量     | 22   | 9      | 14    | 9      | 3        |
| S05 测试与验收         | 18   | 6      | 10    | 9      | 2        |
| S06 架构理解与设计     | 19   | 13     | 7     | 9      | 4        |
| S07 图表与可视讲解     | 15   | 7      | 8     | 6      | 0        |
| S08 界面设计与前端     | 37   | 5      | 8     | 14     | 9        |
| S09 动效与视频媒体     | 21   | 8      | 8     | 10     | 7        |
| S10 技术写作与文档     | 24   | 13     | 16    | 18     | 1        |
| S11 研究与网页获取     | 41   | 10     | 5     | 8      | 3        |
| S12 知识库与笔记       | 24   | 14     | 9     | 13     | 9        |
| S13 办公文档与 PDF     | 22   | 5      | 6     | 3      | 0        |
| S14 数据与量化         | 53   | 10     | 6     | 8      | 0        |
| S15 机器学习与模型     | 22   | 1      | 2     | 5      | 0        |
| S16 安全               | 33   | 3      | 24    | 10     | 1        |
| S17 运维、CI 与 Git    | 33   | 7      | 13    | 20     | 6        |
| S18 Agent 与技能工具链 | 65   | 34     | 18    | 20     | 3        |
| S19 个人效率与本机应用 | 13   | 6      | 5     | 7      | 4        |
| S20 特定平台与娱乐     | 16   | 0      | 0     | 2      | 0        |

一眼能看出的：opencode 在图表、办公文档、数据、机器学习四个场景是 0，写作只有 1；Claude 的机器学习只有 hf-cli 1 条；安全上 Codex 有自带插件的整条流水线（24 条），其余三端很薄。

## 二、实测确认的结构问题（比缺几条技能更要紧）

1. **opencode 上 superpowers 装了但调不动。** 事实（15:0x，`opencode debug agents`）：8 个 agent 的技能权限里，superpowers 的 15 条只有 `test-driven-development` 是放行，原因是库里同名那条在名单上；其余 14 条都被 `"*": "deny"` 拦住。插件把技能目录加进了 opencode 的技能路径，但放行名单是按「Manager 部署 + ponytail 七条」推导的，没有把插件通道的 superpowers 算进去。所以 12-15 记的「四端对齐 7.1.0」只对安装成立，对调用不成立。修法：放行名单的推导规则加上「已启用插件的技能」，把 superpowers 15 条加进去；同名的 `test-driven-development` 改由插件提供。
2. **Hermes 上 3 个技能名被歧义锁住。** 事实（15:1x，`hermes -z` 调 `skill_view`）：`blogwatcher`、`mcporter`、`openhue` 各有两份内容不同的副本在同一层：一份是库链接（openclaw 官方），一份是 9 月用 `hermes skills install` 装的 Hermes 可选包（`research/blogwatcher`、`mcp/mcporter`、`smart-home/openhue`）。Hermes 的规则是同层两份不同就拒绝猜，按名字调会报 `Ambiguous skill name`，只能按路径调到那份旧包。也就是说 12-15 改指 openclaw 官方的这三条，在 Hermes 上实际没生效。修法：用 `hermes skills uninstall` 卸掉这三个 hub 安装（hub 锁文件里有 mcporter、openhue 两条；blogwatcher 那份不在锁里，需另查来源），让库链接成为唯一一份。
3. **Hindsight 两条技能在 Claude 上走的不是库。** 事实：`~/.claude/skills/hindsight-coding-agent[-setup]` 是实目录（11-29 插件自装），不是库链接；Hermes 从 `~/.agents/skills` 和库链接各读一份。`-setup` 两份内容已不同（apiUrl 一个写 `api.hindsight.vectorize.io`，一个写 `api.hindsight.ai`），而上游 12-15 又改过一次（提交 `40a2d694`），两份都不是最新；`skills check` 报库版有更新。Hermes 实测按名能载入一份（顶层那份），但读的是哪份没逐字核。修法要先弄清插件安装器会不会重建这些目录，再决定是让插件拥有、还是让库拥有；在此之前不动。
4. **已定「采用」的 3 条至今没部署。** 事实（15:1x，`skills list --json`）：`data-department-work`、`literature-search-arxiv` 的 `deployed_to` 为空；`hermes-agent` 也为空，但 Hermes 自带一份 3.2.0（库里是 3.3.0），直接部署会在 Hermes 上又造一个同名歧义，得先定是用库版覆盖还是只靠自带。

## 三、各场景的最佳实践与细分差异（摘要）

每个场景只写结论和关键差异；细节和证据在对应的 G 报告里。

### S01–S05 计划、实现、调试、评审、测试（G1）

- **计划**：superpowers `writing-plans`（给零上下文的执行者写逐文件计划）与 addy `planning-and-task-breakdown`（依赖序和切片）方法不同，两者都有人用（Claude 7 次、14 次），互补不撤。澄清阶段，`brainstorming` 带设计落档，`grilling` 只做压力测试，也不重复。
- **调试**：`superpowers:systematic-debugging` 是主力（Claude 40 次）。addy 的 `debugging-and-error-recovery` 多了留证据和防复发两步。在 Hermes 上两份并存算重复；在 opencode 上 addy 版是唯一能调的，等第二节第 1 条修好以后再撤。
- **评审**，按子任务：
  - 日常 diff：先用仓库自己的 `.claude/agents/` 评审角色，其次 ponytail-review。
  - 通用五轴：addy `code-review-and-quality`。getsentry `code-review` 是 Sentry 自家的清单，夹着 Django 和 Sentry 专属条款，通用性弱，但 Claude 上用过 38 次，保留。
  - 整库审计：`ponytail-audit`。
  - 独立第二读者：`open-code-review-delegate`。它用宿主模型，不需要另配密钥；`ocr` 已装（15:2x，`command -v`）。
  - 规格漂移：`spec-aligner`（46 次）。
- **测试**：Playwright 的官方 agent skill 在 `microsoft/playwright` 仓库的 `packages/playwright-core/src/tools/skills/`，有 `playwright-cli`、`playwright-trace`、`playwright-component-testing` 三条，12-16 还在更新，Apache-2.0。库里的 `playwright` 是 openai/skills 的转包，路径写死在 `$CODEX_HOME` 下，10-28 以后没有更新。本机已装 `playwright-cli`（15:2x）。

### S06–S09 架构、图表、界面、动效（G2）

- **图表**：archify 管经校验、可导出的图；diagram-design 管品牌化和 54 种图型；mermaid-design-review 管以 Mermaid 为源的图；一页讲解用 answer-me-with-html。architecture-diagram（Cocoon-AI）逐项对照 archify：它没有校验，坐标手写，导出和字体靠 CDN，图型只有架构一种。我判断 archify 几乎肯定完全覆盖它，维持移出。excalidraw 和 mermaid 都没有官方的用户向 skill。
- **界面**：
  - 新页面用 hallmark；Claude 上另有自带的 frontend-design。
  - 设计知识库用 ui-ux-pro-max。
  - 工程化用 addy frontend-ui-engineering。
  - 交互打磨用 emilkowalski 系列，但 emil-design-eng、apple-design、mobile-native 三条只部署到 Hermes 和 opencode，Claude、Codex 没有。
  - anthropics/skills 的 `frontend-design` 是可移植包，可以给 Codex、Hermes、opencode。它的 `LICENSE.txt` 也是 Apache-2.0（22:0x 用 `gh api` 读）。
- **动效与视频**：remotion-dev/skills 官方的 14 个子包库里已经齐了；它没进 opencode，只是因为放行名单没加。Orchestra 的 `whisper` 只有 CUDA 路径，不适合这台机器。本地语音识别没有官方 skill；owner 有 mlx-audio 项目，这是真缺口，但属于要立项的自建，这次不提。

### S10–S12 写作、研究、知识库（G3）

- **中文写作**：最贴 owner 信达雅要求的是 humanizer-zh（47 次），它把「保留信息和确定程度」排在第一；再配 technical-writing 的真实性规则。writing-clearly-and-concisely 是 Strunk 的英文规则，对中文几乎用不上，只作英文备选。
- **研究**：Claude 有 firecrawl、exa 插件，Codex、Hermes、opencode 都没有通用的网页检索技能。firecrawl/skills 和 exa-labs/agent-skills 都有官方目录，但依赖各自的 CLI 或 MCP 和密钥，本机都没装。光装技能会空转，所以这一项卡在 owner 的凭据上。
- **arXiv**：literature-search-arxiv（google-deepmind 官方）已定采用，但还没部署，见第二节第 4 条。
- **知识库**：
  - Obsidian 官方三件和 Notion 官方四件都已到位。
  - desktop-commander 的 obsidian-vault 做 MOC、孤立笔记、去重这些整理流程，官方三件没有，不算冗余；它是插件的一部分，不能单独关。
  - knowledge-distillation-writer 的旧备注已经过期：现在的正文不再写死 Obsidian MCP，归档也要用户明说才做。

### S13–S15 办公文档、数据、机器学习（G4）

- **许可更正**：anthropics/skills 的 docx、pdf、pptx、xlsx 四包的 `LICENSE.txt` 是 Apache-2.0。15:2x 我用 `gh api` 读了 docx 那份，开头确是 Apache License 2.0。所以 Hermes、opencode 可以用官方文档包。Hermes 自带的 `pdf` 有 OCR，保留它，以免出现同名的两份。
- **DuckDB**：duckdb/duckdb-skills 的包与具体端无关，只需要本机的 `duckdb`，已装。Claude 走插件，Hermes 只拿到其中 convert-file 一条，Codex、opencode 一条都没有。`read-memories` 读的是 Claude 会话记录，只适用于 Claude。
- **量化**：
  - polars 官方包 `polars-inc/skills` 存在（MIT）。owner 用不用 polars 未证实，所以不装。
  - pandas、统计、回测卫生这几块，找不到权威包。
  - quant-experiment-admission 和 run-provenance 已覆盖回测评审与可复现。
- **机器学习**：
  - 官方 hf-cli 可以给 Hermes，替掉 Hermes 自带的 3.7 KB 简版。
  - vllm-project/vllm-skills 是官方包，但 6 个包都假定 CUDA、docker GPU 或 k8s，且 04-03 后没再更新。连同 modal、FSDP2、vllm 三条，维持移出。
  - ml-explore 没有发布技能。

### S16–S17 安全、运维与 Git（G5）

- **github**：`gh` 自家仓库 cli/cli 在 `skills/gh` 发了官方 skill（MIT，12-14 最近一次提交；15:2x 我已核对目录在）。它比 openclaw 那份新，也更权威，与 12-15 选 openclaw 的决定相抵触，需要 owner 定。
- **安全**：
  - trailofbits/skills（CC-BY-SA-4.0，8957 星，12-15 推送）是安全厂商自己的包。其中 differential-review、insecure-defaults、supply-chain-risk-auditor 补的是 Claude 缺的整仓扫描和默认配置检查；agentic-actions-auditor 审 GitHub Actions。许可要求相同方式共享，限制比 MIT 大。
  - opencode 连依赖准入都没有；dependency-guard 在 Claude 上用过 29 次，可以扩过去。
- **CI**：所有 CI 技能都只会 `gh`。owner 的 GitLab 流水线和 Parallels 上的 CI 没有任何技能覆盖。gitlab-org 没有面向用户的官方 skill，只有社区包（51 星）。Codex 可以加 openai 的 `gh-fix-ci`。

### S18–S20 Agent 工具链、个人效率、其他（G6）

- **写技能**：Claude 上 anthropics 的 skill-creator 是主力；Codex 有系统自带的那份。不建议铺到 Hermes、opencode：既没有使用证据，它的 eval 流程也依赖 `claude -p`。
- **GUI 操控**：cua-driver（trycua 官方，Claude 上用过 7 次）为主。orca-computer-use 只在 Orca 会话里用。Hermes 的 computer-use 底层也是 cua-driver。
- **日历、快捷指令**：没有官方 skill。
- **apple-reminders 和 songsee**：没有更上位的替代，结论已答复工具供应链会话：两条都保留，steipete/tap 留着，作已知例外。它们的上游 openclaw 包声明的安装源就是这个 tap。
- **S20**：agentforce、resend 都已关，pokemon、minecraft 未部署，与「不用」一致。

## 四、按场景的动作清单

按「修结构 → 落实已定 → 换官方源 → 补缺口 → 移出」排序。每条都可以撤回：重新部署，或从备份恢复。部署和撤部署先预演再执行；移出库要 owner 逐项批准。

| #   | 动作                                                                                                                               | 端                         | 依据                                  | 谁定            |
| --- | ---------------------------------------------------------------------------------------------------------------------------------- | -------------------------- | ------------------------------------- | --------------- |
| 1   | opencode 放行名单补 superpowers 14 条，推导规则写明「含已启用插件的技能」                                                          | opencode                   | 第二节第 1 条，实测                   | owner（改配置） |
| 2   | Hermes 卸掉 mcporter、openhue、blogwatcher 的旧 hub 安装，让库链接唯一                                                             | Hermes                     | 第二节第 2 条，实测                   | owner           |
| 3   | 部署已定采用的 data-department-work（claude_code、codex）、literature-search-arxiv（claude_code、codex、hermes）                   | 见左                       | 12-16 决定，尚未执行                  | 已定，我执行    |
| 4   | hermes-agent：用库版 3.3.0 还是只靠 Hermes 自带 3.2.0                                                                              | Hermes                     | 第二节第 4 条                         | owner           |
| 5   | Hindsight 两条：先查插件安装器是否会重建目录，再定由谁拥有                                                                         | Claude、Hermes             | 第二节第 3 条                         | 我先查          |
| 6   | github 改源 cli/cli `skills/gh`                                                                                                    | Claude、Codex、opencode    | 工具自家，比 openclaw 新              | owner           |
| 7   | playwright 改源 microsoft/playwright `playwright-cli`                                                                              | Codex、Hermes；可加 Claude | 官方，openai 转包已停更               | owner           |
| 8   | hf-cli 扩到 Hermes                                                                                                                 | Hermes                     | 官方版，Hermes 自带的是简版           | 我执行          |
| 9   | duckdb-skills 八条（不含 read-memories）扩到 Hermes、Codex                                                                         | Hermes、Codex              | 官方，与端无关，`duckdb` 已装         | owner           |
| 10  | dependency-guard 扩到 opencode；test-pilot、screenshot-qa 扩到 Claude；write-pr-description 扩到 Codex                             | 见左                       | 端上无同位技能                        | owner           |
| 11  | trailofbits 四条加入库（Claude、opencode；agentic-actions-auditor 四端）                                                           | 见左                       | 安全厂商官方；许可 CC-BY-SA           | owner           |
| 12  | anthropics docx、pptx、xlsx 给 Hermes（可选 opencode）；frontend-design 给 Codex、Hermes、opencode                                 | 见左                       | 官方 Apache-2.0；frontend-design 也是 | owner           |
| 13  | Codex 加 openai `gh-fix-ci`                                                                                                        | Codex                      | Codex 没有 CI 诊断                    | owner           |
| 14  | 撤：Hermes 上库里那份 verification-before-completion（与插件同源同名）；Hermes 上 observability-integrator（只适用 Kotlin/Spring） | Hermes                     | 重复或不适用                          | owner 逐项      |
| 15  | 移出库：architecture-diagram、modal、FSDP2、vllm、openai pdf、web3-polymarket、10 条 omh 副本、whisper 等                          | 库                         | 早先已判，这次复核成立                | owner 逐项      |
| 16  | 不做：firecrawl/exa 进其他端（缺 CLI、MCP 和凭据）；本地语音识别（需要立项）；GitLab（只有社区包）                                 | —                          | 见第三节                              | 记为缺口        |

## 五、与已定决定的出入

- 「superpowers 四端对齐」：安装对齐，opencode 上调不动（第二节第 1 条）。
- 「12 条 openclaw 官方包」：mcporter、openhue、blogwatcher 三条在 Hermes 上被旧包锁住；github 一条有更权威的 cli/cli。
- G2 报的「improve-codebase-architecture 应已撤下却仍在 Claude」不是出入：handover 第 85 条记 12-15 只从 Codex 撤，Claude 保留；`skills.md` 的「withdrawn from Codex only」也一致。
- 「anthropics 文档包不开源」：错，是 Apache-2.0。

## 执行记录

- 12-16 15:4x，owner「补」：opencode 放行名单补 superpowers 14 条，库里 addyosmani 的 test-driven-development 从 opencode 撤部署，同名改由插件提供；8 个 agent 均放行 15/15，`opencode run` 实调两条成功。对应第四节第 1 条。
- 12-16 15:4x，owner「执行」：Hermes 卸掉 mcporter、openhue 的旧 hub 安装，blogwatcher 旧目录移出；三条按名载入库链接，同层同名冲突 0。对应第四节第 2 条。
- 12-16 16:0x，owner「统一」：Hermes 撤 test-driven-development、debugging-and-error-recovery、verification-before-completion 三份库副本，opencode 撤 debugging-and-error-recovery 并去掉白名单那一项；8 个 agent 仍 15/15，Hermes 三条按 `superpowers:` 名载自插件目录。对应第四节第 1、2 条。
- 12-16 17:0x，我执行：data-department-work 部署到 claude_code、codex，literature-search-arxiv 部署到 claude_code、codex、hermes，hf-cli 追加 Hermes；各端链接在位、正文可读，Hermes 按名解析通过。对应第四节第 3、8 条。
- 12-16 17:0x，我先查（Hindsight）：安装器是 `npx @vectorize-io/hindsight-coding-agents`，会原地重拷运行时并每天自动更新；`~/.claude/skills/hindsight-*` 是它写的实目录，库不该在 Claude 上部署这两条。对应第四节第 5 条。
- 12-16 17:2x，我执行：有更新的 9 条已部署技能里，7 条用 `skills update` 更新完（ai-sdk、analysis-memo-writer、answer-me-with-html、cua-driver、diagram-design、planning-with-files、ui-ux-pro-max），都 refreshed、无错，链接与 Hermes 目录读回正常；Hindsight 两条因库版与安装器版 API 基址不同先留着。
- 12-16 17:3x，owner「卸掉旧的」：Hermes 卸掉 hub 装的旧 `mlops/huggingface-hub`（1.0.1），huggingface 场景在 Hermes 上只剩库里的官方 hf-cli，按名解析通过。对应第四节第 8 条。
- 12-16 19:2x，owner「各 skills 都升级到最新稳定版」：库、Hermes hub、Claude 插件（含 superpowers-marketplace 钉点前移、superpowers-chrome 重装到 v3.4.0、understand-anything 到 v2.10.1）、Codex、opencode 都升到最新；Hindsight 两条在 Hermes、opencode 改用安装器的 0.9.1 正式版。hermes-agent 换库版待定（本机有 3 份自写文件）。详见 handover 第 56 条。
- 12-16 20:4x，owner「还原并保留本机文件」「优选用官方源，agent agnostic 然后部署给各个 agents」：Hermes 的 hermes-agent 还原为官方 3.3.0，并部署到 Claude、Codex、opencode；Hermes 后台写进去的本机内容移到新的可移植技能 hermes-local-maintenance，部署四端。对应第四节第 4 条。
- 12-16 21:5x，owner「入库并部署四端」：Hermes 后台自建的 git-history-backup、backup-and-restore-verification 收进 personal-agent-skills（提交 2a6bba21，已推送），装入库，部署到四端；Hermes 原目录移到 /tmp 备份后换成库链接，opencode 白名单加这两项。四端实测能读到全文。详见 handover 第 60 条。
- 12-16 22:3x，owner「全按建议」：新入库并部署官方 gh、playwright-cli、trailofbits 三条、duckdb 七条、anthropics docx/pptx/xlsx/frontend-design，补齐 dependency-guard、test-pilot、screenshot-qa、write-pr-description、diagnose-ci-failures 的空缺；Hermes 撤 observability-integrator、清掉 3 条失效的 hub 记录、ponytail 纳入跟踪；库移出 17 条。四端实测能读到。对应第四节第 6、7、9–15 条，详见 handover 第 61 条。

## 未证实

- 各端的 Hermes 插件技能、opencode 插件技能，除第二节实测的几条外，都没有在真实任务里跑过。
- G 报告里的星数与推送日期，是子代理当天用 `gh api` 读到的，我只抽查了 cli/cli、trailofbits、anthropics docx 许可、vectorize-io/hindsight 四处。
- 「无消费者」「用不上」类判断，依据是部署宽度、Claude 的使用计数和项目清单，没有统计 Codex、Hermes、opencode 的真实使用。
- 上游更新只查了有没有，没有应用。事实（12-16 15:5x，`skills check --all --json`，第一次把 `--json` 放在子命令前时没有输出）：259 条里 238 条已是最新，21 条有更新，没有检查错误。21 条中已部署的 9 条：ai-sdk、analysis-memo-writer、answer-me-with-html、cua-driver、diagram-design、hindsight-coding-agent、hindsight-coding-agent-setup、planning-with-files、ui-ux-pro-max；未部署的 12 条是 grounded-citations、microsoft-office 和 10 条 omh 副本。已部署的 9 条拟随第四节第 3 条一并用 `skills update` 更新，更新后逐条核对各端链接与目录；Hindsight 两条等第 5 条查清再更新。
