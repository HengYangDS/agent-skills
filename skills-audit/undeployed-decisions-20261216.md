# 零部署 89 条逐条判定（2026-12-16）

判据三条，按顺序用：

1. **有无替代**：已部署的 169 条里有没有覆盖同一件事的；有就移出，除非两者做的不是同一层。
2. **工具在不在**：正文依赖的命令行本机是否存在（`command -v` 实查）；不在且没有安装理由的，移出。
3. **有没有消费者**：这条能力在 owner 的实际工作里有没有人用（ETHOS、笔记、发布、图册、量化、DDWG、本机自动化）。有消费者才谈采用；说得上将来可能用但今天没人的，留作候选；服务或平台本身不用的，移出。

「采用」的意思是按规范部署到列出的端，并在该端跑一个真实任务验收；「候选」留在库内不部署，以本文件为记录，需要时按名采用。

## 采用（8 条）

| 名称                                                                                                        | 来源                                                | 端                                   | 理由                                                                                                                                                   |
| ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| data-department-work                                                                                        | HengYangDS/data-department-work-guidelines          | claude_code, codex                   | DDWG 是在做的项目，这条是该项目工作规范的入口；库内无替代                                                                                              |
| hermes-agent                                                                                                | NousResearch/hermes-agent                           | hermes                               | Hermes 是本机四个真端之一，这条讲它的用法、配置与编排；库内无替代                                                                                      |
| literature-search-arxiv                                                                                     | google-deepmind/science-skills                      | claude_code, codex, hermes           | arXiv 检索与全文获取；research-synthesis 管综述写法，不管检索，agent-reach 也没有 arXiv 通道                                                           |
| hf-cli                                                                                                      | huggingface/skills                                  | claude_code, codex                   | Hugging Face Hub CLI；`hf` 2.7.0 本机 12-13 已装（`/opt/homebrew/bin/hf`），`hf models ls` 实测取到实时列表，且本机已有 HF token 与受限仓库记录        |
| notion-knowledge-capture、notion-meeting-prep、notion-research-documentation、notion-spec-to-implementation | makenotion/notion-cookbook（`skills/mcp-clients/`） | claude_code, codex, hermes, opencode | 12-16 owner 选「换官方源并接入」：改指 Notion 官方的不绑定 agent 的版本（meeting-intelligence 随上游改名 meeting-prep）；各端 Notion MCP 待 owner 授权 |

安装事实与两个坑（2026-12-16 实测）：

- `hf` 2.7.0 由 Homebrew 管理，`/opt/homebrew/bin/hf` → `Cellar/hf/2.7.0`，12-13 08:27 装好并已链接。`command hf --version` 得 2.7.0。
- `hf` 曾与 `helmfile` 撞名（`~/.zshrc` 旧第 129 行 `alias hf='helmfile'`），12-16 已按 owner 的话删掉，新开交互式 zsh 里 `hf` 就是 Hugging Face CLI（`zsh -ic 'command -v hf'` 得 `/opt/homebrew/bin/hf`）。已在跑的 shell 与终端窗口不会自己重载，那里仍旧别名，要到新窗口或 `exec zsh`；helmfile 改用全名 `helmfile`。
- 2.7.0 只装 `hf` 与 `tiny-agents`，旧名 `huggingface-cli` 已无入口；包里若写旧名会找不到命令。
- 该包正文只列命令名，首次用某个子命令前先跑 `hf <command> --help`。

## 候选（35 条）

现在没有消费者或依赖未就位，但说得上将来会用。

| 名称                              | 来源                                  | 理由                                                                                            |
| --------------------------------- | ------------------------------------- | ----------------------------------------------------------------------------------------------- |
| audiocraft-audio-generation       | Orchestra-Research/AI-Research-SKILLs | 文本生音乐/音效；与 ACE-Step、songsee 同域，未验证                                              |
| axolotl                           | Orchestra-Research/AI-Research-SKILLs | 微调框架参考；本机有 local-ai-evals 与 local-models 两条线                                      |
| baoyu-infographic                 | JimLiu/baoyu-skills                   | 已按 owner 指示重指上游，部署与否是 owner 的决定                                                |
| blocked-page-recovery             | NousResearch/hermes-agent             | 抓取被 403/429/付费墙挡住时的处置；研究类会话会用得上                                           |
| claude-design                     | NousResearch/hermes-agent             | 一次性 HTML 的流程与品味，含 Deck Rules（1920×1080 幻灯片）；hallmark 只管网页、0 处提及 deck   |
| clip                              | Orchestra-Research/AI-Research-SKILLs | 图文检索参考模型，未用到                                                                        |
| competitor-news-monitor           | NousResearch/hermes-agent             | 盯公司新闻出带引用摘要；与 blogwatcher 不同层                                                   |
| document-to-action-items          | NousResearch/hermes-agent             | 从文档抽义务、截止与任务；办公场景备用                                                          |
| dspy                              | Orchestra-Research/AI-Research-SKILLs | 声明式 LLM 程序与提示优化，未用到                                                               |
| email-inbox-triage                | NousResearch/hermes-agent             | 邮件分诊；要等 himalaya 配好账号才有意义                                                        |
| evaluating-llms-harness           | Orchestra-Research/AI-Research-SKILLs | lm-evaluation-harness；与 local-ai-evals 直接对口                                               |
| excalidraw                        | NousResearch/hermes-agent             | 手写 `.excalidraw` JSON 存盘，可拖进 excalidraw.com 编辑；diagram-design 只导入重画、不产该格式 |
| fine-tuning-with-trl              | Orchestra-Research/AI-Research-SKILLs | RL/SFT 微调参考，未用到                                                                         |
| gguf-quantization                 | Orchestra-Research/AI-Research-SKILLs | GGUF 量化；本机在 Apple Silicon 上跑本地模型                                                    |
| grpo-rl-training                  | Orchestra-Research/AI-Research-SKILLs | GRPO 训练参考，未用到                                                                           |
| grounded-citations                | NousResearch/hermes-agent             | 25 KB 纯标准库台账脚本，带逐条引文校验与 verify；source-grounded-research 只有 40 行方法说明    |
| guidance                          | Orchestra-Research/AI-Research-SKILLs | 约束生成（正则/语法），未用到                                                                   |
| heartmula                         | NousResearch/hermes-agent             | 歌词生歌；音乐线与 ACE-Step 重叠，未验证                                                        |
| hermes-agent-skill-authoring      | NousResearch/hermes-agent             | Hermes 仓库内 SKILL.md 的写法；improve-skill 已部署，但讲的是另一层                             |
| idea-refine                       | addyosmani/agent-skills               | owner 已定：留库不部署，正文是 Claude 专用                                                      |
| inspecting-hermes-desktop-dom     | NousResearch/hermes-agent             | 经 CDP 读 Hermes 桌面 DOM，排障时用                                                             |
| llm-wiki                          | NousResearch/hermes-agent             | 互链 Markdown 知识库的做法；知识库已有 obsidian-markdown 与 knowledge-base                      |
| llama-cpp                         | Orchestra-Research/AI-Research-SKILLs | 本地推理与量化；与本地模型线对口                                                                |
| meeting-action-items              | NousResearch/hermes-agent             | 比 meeting-recap 多三步：与 tracker 对账防重复、批准后写入、从 provider 回读                    |
| microsoft-office                  | NousResearch/hermes-agent             | Word/PPT/Excel；Claude 端由插件通道提供同类能力，非 Claude 端没有，等真需要 Office 输出再部署   |
| outlines                          | Orchestra-Research/AI-Research-SKILLs | 结构化生成，未用到                                                                              |
| peft-fine-tuning                  | Orchestra-Research/AI-Research-SKILLs | LoRA/QLoRA 参考，未用到                                                                         |
| popular-web-designs               | NousResearch/hermes-agent             | 54 套真实设计系统的具体 CSS 语汇，14 765 行；hallmark 等给方法与调色板，不给这套语料            |
| rss-feeds                         | NousResearch/hermes-agent             | 零安装读 RSS/Atom/JSON Feed 并能从网页发现订阅；blogwatcher 只做 RSS/Atom 监控库                |
| segment-anything-model            | Orchestra-Research/AI-Research-SKILLs | 图像分割参考模型，未用到                                                                        |
| songwriting-and-ai-music          | NousResearch/hermes-agent             | 作词与 Suno 提示；与音乐线同域，未验证                                                          |
| stable-diffusion-image-generation | Orchestra-Research/AI-Research-SKILLs | 本地文生图，未用到                                                                              |
| unsloth                           | Orchestra-Research/AI-Research-SKILLs | 高效微调参考，未用到                                                                            |
| web3-polymarket                   | Polymarket/agent-skills               | 预测市场交易接入；与量化同域，但无账户与需求证据                                                |
| whisper                           | Orchestra-Research/AI-Research-SKILLs | Whisper 语音识别；本机已有 ASR 线，是否改用这条未验                                             |

## 移出（46 条）

按来源分组；理由按第一条来。

### 被已部署的条目真取代（4 条）

2026-12-16 复核：逐对打开两边的包读正文，并实查替代者的二进制与真实产物能力。只有下列四条成立。

| 名称                 | 取代者                          | 实测依据                                                                                                             |
| -------------------- | ------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| architecture-diagram | archify                         | `archify` 在 `~/.local/bin`；正文首列 architecture 图，产物同为自包含 HTML+SVG，另有明暗主题与导出                   |
| computer-use         | cua-driver                      | `cua-driver` 在 `/opt/homebrew/bin`；本条正文自述底层就是 cua-driver，教的是 Hermes 包装后的动作词汇，原生词汇更直接 |
| sketch               | prototype                       | prototype 做多个真正不同的版本并带可视化选择器，比「2-3 个一次性 HTML 草稿」严格更强                                 |
| youtube-content      | agent-reach 的 YouTube 字幕通道 | 取字幕这一段由 agent-reach 覆盖；本条余下部分是通用写作（摘要、线程、博文），不是独有能力                            |

原判 13 条里有 6 条**不成立**，已升为候选：claude-design、excalidraw、grounded-citations、meeting-action-items、popular-web-designs、rss-feeds。依据：

- **excalidraw**：diagram-design 的 `references/import-excalidraw.md` 明写「This is a redraw, not a render or conversion」，丢掉手绘坐标与配色重建，且不产出 `.excalidraw`；excalidraw 本体是手写 JSON 存盘，两份文件可拖进 excalidraw.com 编辑。
- **grounded-citations**：`scripts/sources.py` 25 KB 纯标准库，子命令 add/ingest/quote/render/verify，实测 `--help` 与全文运行正常；source-grounded-research 只有 40 行来源次序说明，没有校验机制。两者不是同一层。
- **popular-web-designs**：55 个文件、14 765 行，是 54 套真实设计系统的具体 CSS 语汇；hallmark、emil-design-eng、ui-ux-pro-max 给的是方法与调色板，不给这套语料。它自己的正文还写明与 claude-design 是搭档关系。
- **claude-design**：hallmark 全文 0 处提及 deck；本条有 Deck Rules（1920×1080 幻灯片）、Prototype Rules、Anti-Slop 评分。被取代的两条各自只覆盖一部分。
- **rss-feeds**：`scripts/feed.py` 用本地文件实测可读、`[rss]` 标记正常；支持 JSON Feed 并能从网页 URL 发现订阅。blogwatcher 二进制虽在 `~/go/bin`，但只做 RSS/Atom 监控库，不含 JSON Feed 与发现。
- **meeting-action-items**：meeting-recap 只覆盖「决策 / 行动 / 未决」三段格式；本条的 tracker 对账防重复、批准后写入、从 provider 回读三步无人覆盖。

另有 3 条**不是「被取代」，是依赖的工具或平台本机不存在**，改归下方「工具不在」组：codebase-inspection（pygount 缺，但 `scc` 已装可数 LOC）、dogfood（依赖 Hermes 的 `browser_exec`，本机无此工具）、sdlc-review（依赖 `kanban_*` 工具与 Kanban 工作流，本机无）。

### 被同域条目取代的一次性条目（4 条）

| 名称            | 取代者或原因                                                                                             |
| --------------- | -------------------------------------------------------------------------------------------------------- |
| grill-me        | grilling（已部署），12-15 已撤部署                                                                       |
| release-notes   | writing-changelogs（已部署），12-15 已撤部署                                                             |
| ponytail-review | ponytail 插件 5.4.0 已装四端，插件通道拥有该条目                                                         |
| pdf             | 指的是 openai/skills 那条；与 ocr-and-documents 重名，Claude 端插件自带 pdf，Hermes 端已有该显示名的条目 |

### 服务或平台本来就不用（10 条）

| 名称                     | 理由                                                         |
| ------------------------ | ------------------------------------------------------------ |
| box                      | Box 云盘不用                                                 |
| findmy                   | 无 AirTag/设备追踪需求证据                                   |
| google-workspace         | `gws` 未装，Gmail/Calendar/Drive 无使用证据，邮件走 himalaya |
| imessage                 | `imsg` 未装                                                  |
| maps                     | 无地理工作证据                                               |
| minecraft-modpack-server | 不搭 Minecraft 服务器                                        |
| pokemon-player           | 无此事                                                       |
| teams-meeting-pipeline   | 不用 Teams                                                   |
| yuanbao                  | 不用元宝                                                     |
| gif-search               | 无需求                                                       |

### 工具不在且无安装理由（10 条）

| 名称                 | 缺的工具                                                           |
| -------------------- | ------------------------------------------------------------------ |
| ascii-art            | pyfiglet、cowsay、boxes 均未装                                     |
| ascii-video          | img2txt 未装                                                       |
| codebase-inspection  | pygount 未装；数 LOC 已由 `scc` 覆盖，为这一条装 pygount 不值      |
| comfyui              | comfy 未装；图像走 gpt-image 与 baoyu                              |
| dogfood              | 依赖 Hermes 的 `browser_exec`，本机无此工具；浏览器侧有 playwright |
| manim-video          | manim 未装；视频走 Remotion 与 openmontage                         |
| modal-serverless-gpu | 无 Modal 使用证据                                                  |
| pytorch-fsdp2        | 本机无多 GPU                                                       |
| sdlc-review          | 依赖 `kanban_*` 工具与 Kanban 工作流，本机无                       |
| serving-llms-vllm    | vLLM 不适用于本机                                                  |

### 依赖别的产品的内部运维，或无使用证据（18 条）

| 名称                                                                                                                                                                          | 理由                                                                                                                                           |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| claude-code、codex、opencode                                                                                                                                                  | 都是「把活委托给同名 CLI」；本机用 orca-cli、codex-thread-messaging、agent-swarm 覆盖                                                          |
| omh-agent-ops-review、omh-buzz、omh-cancel、omh-doctor、omh-executor-runtime-readiness、omh-gateway-intent-card、omh-ops-observability-card、omh-plan、omh-routing、omh-skill | oh-my-hermes 的工作流技能；omh 自带根 `~/.omh/skills` 是另一套（guide、handoff-guide、planner、tracker），这 10 条从未部署，需要时按名单独采用 |
| p5js                                                                                                                                                                          | 无 p5 使用证据                                                                                                                                 |
| pretext                                                                                                                                                                       | 无 DOM 文本排版演示，毫无使用证据                                                                                                              |
| product-price-monitor                                                                                                                                                         | 无盯价需求证据                                                                                                                                 |
| research-paper-writing                                                                                                                                                        | 不写 ML 论文                                                                                                                                   |
| design-md                                                                                                                                                                     | 无 DESIGN.md 使用证据                                                                                                                          |

> 分组只按主要理由归类；4 + 4 + 10 + 10 + 18 = 46，每条只出现一次。8 采用 + 35 候选 + 46 移出 = 89。（12-16：Notion 四条从移出改为采用。移出各组的理由正在逐条复核，见 `removal-50-review-20261216.md`。）

## 执行口径

- 采用：`skills deploy --agent <端> <名>`，随后在该端跑一个真实任务，把结果写进 candidate-mapping。
- 移出：先把 55 个包目录备份到 `/tmp/sk-own44/backup-undeployed-20261216/`，再 `skills remove -y <名>`；重名的 `pdf` 按 id 或 central path 删。
- 候选：不动库，也不打标签（标签已用于领域分类，再塞生命周期会混轴）；本文件就是记录，复查日期 2027-01-15。

## 未证实

- 「无消费者」是按部署宽度与工作线推断的，没有读会话记录统计真实使用。
- 采用的三条要各自跑一个真实任务才算验过，现在还没有。
- 候选里的 ML 参考条目是否与本机 `local-ai-evals` 的既有做法重复，未逐条比对。
- 12-16 复核「同域取代」时，实测只做了三件：rss-feeds 的 `feed.py` 读本地 RSS 文件、grounded-citations 的 `sources.py --help`、以及各替代者二进制与文档能力实查。excalidraw、popular-web-designs、claude-design、meeting-action-items 四条是靠读正文判定的，没有各跑一个真实产物；其中 claude-design 的 deck 流程和 popular-web-designs 的语料用起来效果如何，还没有样张。
