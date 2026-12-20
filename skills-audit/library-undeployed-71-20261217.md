# 库里 71 条未部署条目：逐条清单（2026-12-17 03:2x）

读数：12-17 03:2x `skills-manager-cli skills list --json`，`deployed_to` 为空的 71 条；对照 Hermes 现有目录（03:2x 整理之后）、Claude 与 Hermes 的使用计数、12-16 的两份判定（`undeployed-decisions-20261216.md`、`removal-50-review-20261216.md`），并查了各 agent 目录里有没有链接指向这 71 条。

只有两种处理：**移出库**（`skills remove`，先备份，可从备份加回）和**留作候选**（不动，要用时按名部署）。候选不出错，代价只是库里多一行、全量更新检查多一次远程读取（12-16 那次 262 条跑了 21 分钟）。

## 一、移出：别处已有同名或同用的一份（25 条）

删掉库这份不丢能力。

| #   | 条目                                                                                                                                                     | 别处的那一份                                                                                                                     |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| 1   | claude-code、codex、computer-use、research-paper-writing、excalidraw、sketch、rss-feeds（7）                                                             | Hermes 自带或商店装的那份，还在用，与库副本逐字相同（03:3x 比对）                                                                |
| 2   | microsoft-office                                                                                                                                         | Hermes 自带的那份；库这份（目录名 `docx`）内容已不同，是旧的                                                                     |
| 3   | llama-cpp                                                                                                                                                | Hermes 商店装的那份更全（多两个参考文件）；库这份来自 Orchestra，内容不同                                                        |
| 4   | playwright                                                                                                                                               | 12-16 已换成官方 playwright-cli                                                                                                  |
| 5   | grill-me、release-notes                                                                                                                                  | grilling、writing-changelogs，12-15 已替换                                                                                       |
| 6   | ponytail-review                                                                                                                                          | ponytail 插件，四端都装                                                                                                          |
| 7   | test-driven-development、debugging-and-error-recovery、verification-before-completion                                                                    | superpowers 插件，四端都装；12-16「统一」时已从各端撤下                                                                          |
| 8   | youtube-content                                                                                                                                          | agent-reach 的 YouTube 字幕通道（已部署四端）；12-16 判过                                                                        |
| 9   | clip、stable-diffusion-image-generation、audiocraft-audio-generation、fine-tuning-with-trl、guidance、outlines、gguf-quantization、grpo-rl-training（8） | Hermes 上游 10-28、04-17 删除时写明由核心或官方源覆盖（核心自带看图、生图；官方音乐插件；Hugging Face 官方技能；并入 llama-cpp） |

7 + 1 + 1 + 1 + 2 + 1 + 3 + 1 + 8 = 25。

## 二、移出：平台不用，或已从 Hermes 卸掉（12 条）

| #   | 条目                     | 理由                                       |
| --- | ------------------------ | ------------------------------------------ |
| 10  | box                      | Box 云盘不用（12-16 判）                   |
| 11  | findmy                   | 无设备追踪需求（12-16 判）                 |
| 12  | google-workspace         | `gws` 未装；Hermes 7 月用过 1 次，之后没有 |
| 13  | imessage                 | `imsg` 未装                                |
| 14  | maps                     | 无地理工作（12-16 判）                     |
| 15  | teams-meeting-pipeline   | 不用 Teams（12-16 判）                     |
| 16  | yuanbao                  | 上游已移入元宝插件；12-16 已从 Hermes 卸掉 |
| 17  | gif-search               | 要 Tenor 密钥，无需求                      |
| 18  | minecraft-modpack-server | 12-17 已从 Hermes 卸掉（你「全按建议」）   |
| 19  | pokemon-player           | 同上                                       |
| 20  | ascii-art                | 同上；所需工具也没装                       |
| 21  | pretext                  | 同上                                       |

## 三、移出：从没用过、也说不出用处（13 条）

| #   | 条目                                                                  | 理由                                       |
| --- | --------------------------------------------------------------------- | ------------------------------------------ |
| 22  | ascii-video                                                           | 缺 numpy、Pillow；无需求                   |
| 23  | codebase-inspection                                                   | 数代码行数本机用 `scc`                     |
| 24  | comfyui、heartmula                                                    | 本机没有 ComfyUI；12-17 已从 Hermes 归档   |
| 25  | manim-video                                                           | `manim` 未装；视频走 Remotion、openmontage |
| 26  | dspy、axolotl、unsloth、peft-fine-tuning、segment-anything-model（5） | 12-17 已从 Hermes 归档；本机不做模型训练   |
| 27  | evaluating-llms-harness                                               | 12-17 已从 Hermes 卸掉；要 GPU             |
| 28  | p5js、design-md                                                       | 无使用证据                                 |

1 + 1 + 2 + 1 + 5 + 1 + 2 = 13。

## 四、留下（21 条）

### 4.1 有链接在用，不能删（2 条）

| #   | 条目                                                 | 理由                                                                                                                                                                                  |
| --- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 29  | hindsight-coding-agent、hindsight-coding-agent-setup | `~/.grok/skills/hindsight-coding-agent` 是 09-30 建的、指向库这份的链接（Skills Manager 没记录这次部署）；删掉库条目这个链接就断了。四端由 Hindsight 安装器管，不受影响。见文末发现。 |

### 4.2 候选（19 条）

12-16 判过「说得上将来会用、库里没有同等的」，03:2x 复查理由仍成立。

| #   | 条目                          | 留的理由                                                                           | 依赖 Hermes 专有工具      |
| --- | ----------------------------- | ---------------------------------------------------------------------------------- | ------------------------- |
| 30  | blocked-page-recovery         | 抓取被 403/429/付费墙挡住时的处置；研究类会话用得上                                | 否                        |
| 31  | claude-design                 | 一次性 HTML 与 1920×1080 幻灯片规则；hallmark 不讲幻灯片                           | 只提 memory               |
| 32  | popular-web-designs           | 54 套真实设计系统的 CSS 语料                                                       | 用 browser_exec           |
| 33  | competitor-news-monitor       | 盯公司新闻出带引用的摘要                                                           | 是（web_search、cronjob） |
| 34  | document-to-action-items      | 从文档抽义务、期限、任务                                                           | 用 web_extract            |
| 35  | meeting-action-items          | 会议记录转决定和任务，带去重、批准后写入、回读                                     | 否                        |
| 36  | email-inbox-triage            | 邮件分诊；要等 himalaya 配好账号                                                   | 否                        |
| 37  | grounded-citations            | 带逐条引文校验脚本的来源台账；source-grounded-research 只有方法说明                | 部分                      |
| 38  | llm-wiki                      | 互链 Markdown 知识库的做法                                                         | 用 web_extract            |
| 39  | product-price-monitor         | 盯价格到目标提醒                                                                   | 是                        |
| 40  | dogfood                       | 网页应用的探索式测试                                                               | 是（browser 工具集）      |
| 41  | sdlc-review                   | 看板交接评审                                                                       | 是（kanban 工具集）       |
| 42  | hermes-agent-skill-authoring  | Hermes 仓库内的技能写法                                                            | 是                        |
| 43  | inspecting-hermes-desktop-dom | 经 CDP 读 Hermes 桌面的界面，排障用                                                | 否（Hermes 专用场景）     |
| 44  | opencode                      | Hermes 把活委托给 opencode 的那层（claude-code、codex 两条 Hermes 自带，这条没有） | 是                        |
| 45  | songwriting-and-ai-music      | 作词与 Suno 提示                                                                   | 否                        |
| 46  | baoyu-infographic             | 12-15 你指示改为可移植、跟上游；部署与否由你定                                     | 否                        |
| 47  | idea-refine                   | 12-15 你定：留库不部署，正文是 Claude 专用                                         | 否                        |

### 4.3 建议移出、但之前是「采用」（1 条）

| #   | 条目                     | 理由                                                                             |
| --- | ------------------------ | -------------------------------------------------------------------------------- |
| 48  | observability-integrator | Kotlin/Spring 的可观测性设计；没有 Kotlin 项目，12-16 从 Hermes 撤下也是这个理由 |

## 合计

- 移出 51 条：第一节 25、第二节 12、第三节 13、第 48 项 1；
- 留下 20 条：有链接的 2 条、候选 18 条（#30–#47）；
- 库从 262 条降到 211 条，部署数不变。
- 全部可撤回：移出前整体备份到 `/tmp/sk-own44/backup-lib-remove-undeployed-20261217/`，附 id 与来源清单；加回时 `skills install --local <备份目录>`，再 `set-source` 回原来源。

## 发现：Skills Manager 管着的 agent 不止四个

Skills Manager 登记了 grok、qwen_code 两个 agent，都 `enabled`、`installed`（`skills-manager-cli agents list --json`，03:2x）。`~/.grok/skills` 里有一个指向库的链接（hindsight-coding-agent，09-30），三个指向 `~/.agents/skills` 的 Orca 链接，一个 hindsight-coding-agent-setup 实目录；`~/.qwen/skills` 是空的。这两个 agent 不在 skills.md 的「四端」里，也没有在 Skills Manager 的部署记录里出现。是否把它们算进来、还是在 Skills Manager 里停用，是你的决定，这次不动。

## 执行结果（12-17 03:31）

按建议移出 51 条，留下 20 条。库 265→214 条，部署 501 处不变，各 agent 没有断链。详见 handover 第 68 条。
