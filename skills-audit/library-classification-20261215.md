# Skills 库完整分类清单（2026-12-15）

库：`~/.skills-manager/external/library-0e7f75ac1f/skills`，条目 264 条，部署链接 372 个。分类按已批准的两种状态：跟上游原样，或自有（写明理由）。

| 类别 | 条数 | 能否自动跟上游更新 |
| --- | --- | --- |
| 上游·Git 直接跟踪 | 231 | 能 |
| 上游·经 skills.sh 注册表 | 5 | 能 |
| 上游·本地导入 | 0 | （12-15 移除，见第三节） |
| 上游·随安装的工具分发 | 3 | 跟工具升级，不是 Git |
| 自有·本机创建 | 20 | 不适用 |
| 自有·上游在本机出错 | 5 | 不适用 |
| 合计 | 264 | |

## 一、上游·Git 直接跟踪（231）

按发布者分组。同一发布者下的条目都从这一个仓库跟踪，能收到它的更新。

| 发布者 | 条数 | 条目 |
| --- | --- | --- |
| NousResearch/hermes-agent | 67 | `apple-notes`、`apple-reminders`、`arxiv`、`ascii-art`、`ascii-video`、`blocked-page-recovery`、`blogwatcher`、`box`、`claude-code`、`claude-design`、`codebase-inspection`、`codex`、`comfyui`、`competitor-news-monitor`、`computer-use`、`design-md`、`document-to-action-items`、`docx`、`dogfood`、`email-inbox-triage`、`excalidraw`、`findmy`、`gif-search`、`github`、`godmode`、`google-workspace`、`grounded-citations`、`heartmula`、`hermes-agent`、`hermes-agent-skill-authoring`、`himalaya`、`ideation`、`imessage`、`inspecting-hermes-desktop-dom`、`llm-wiki`、`manim-video`、`maps`、`mcporter`、`meeting-action-items`、`merge-reconciler`、`minecraft-modpack-server`、`node-inspect-debugger`、`obliteratus`、`obsidian`、`ocr-and-documents`、`opencode`、`openhue`、`p5js`、`pokemon-player`、`polymarket`、`popular-web-designs`、`pretext`、`product-price-monitor`、`python-debugpy`、`reddit-reading`、`research-paper-writing`、`rss-feeds`、`sdlc-review`、`simplify-code`、`sketch`、`songsee`、`songwriting-and-ai-music`、`spike`、`teams-meeting-pipeline`、`weekly-review-planning`、`xurl`、`youtube-content` |
| addyosmani/agent-skills | 25 | `api-and-interface-design`、`browser-testing-with-devtools`、`ci-cd-and-automation`、`code-review-and-quality`、`code-simplification`、`constraint-driven-development`、`context-engineering`、`debugging-and-error-recovery`、`deprecation-and-migration`、`documentation-and-adrs`、`doubt-driven-development`、`frontend-ui-engineering`、`git-workflow-and-versioning`、`idea-refine`、`incremental-implementation`、`interview-me`、`observability-and-instrumentation`、`performance-optimization`、`planning-and-task-breakdown`、`security-and-hardening`、`shipping-and-launch`、`source-driven-development`、`spec-driven-development`、`test-driven-development`、`using-agent-skills` |
| Orchestra-Research/AI-Research-SKILLs | 19 | `audiocraft-audio-generation`、`axolotl`、`clip`、`dspy`、`evaluating-llms-harness`、`fine-tuning-with-trl`、`gguf-quantization`、`grpo-rl-training`、`guidance`、`llama-cpp`、`modal-serverless-gpu`、`outlines`、`peft-fine-tuning`、`pytorch-fsdp`、`segment-anything-model`、`serving-llms-vllm`、`stable-diffusion-image-generation`、`unsloth`、`whisper` |
| openai/skills | 14 | `cli-creator`、`define-goal`、`gh-address-comments`、`jupyter-notebook`、`migrate-to-codex`、`notion-knowledge-capture`、`notion-meeting-intelligence`、`notion-research-documentation`、`notion-spec-to-implementation`、`pdf`、`playwright`、`screenshot`、`security-best-practices`、`security-ownership-map` |
| emilkowalski/skills | 13 | `animate`、`animate-expo`、`animation-vocabulary`、`apple-design`、`ask-sonner`、`emil-design-eng`、`find-animation-opportunities`、`improve-animations`、`mobile-native`、`pick-ui-library`、`prototype`、`review-animations`、`write-swift` |
| rlaope/oh-my-hermes | 10 | `omh-agent-ops-review`、`omh-buzz`、`omh-cancel`、`omh-doctor`、`omh-executor-runtime-readiness`、`omh-gateway-intent-card`、`omh-ops-observability-card`、`omh-plan`、`omh-routing`、`omh-skill` |
| riekelt/technical-writer | 6 | `documenting-legacy-codebases`、`technical-writing`、`writing-changelogs`、`writing-issues`、`writing-postmortems`、`writing-runbooks` |
| mattpocock/skills | 5 | `codebase-design`、`domain-modeling`、`grill-me`、`grilling`、`improve-codebase-architecture` |
| anthropics/skills | 4 | `canvas-design`、`internal-comms`、`mcp-builder`、`theme-factory` |
| promptfoo/promptfoo | 4 | `promptfoo-evals`、`promptfoo-provider-setup`、`promptfoo-redteam-run`、`promptfoo-redteam-setup` |
| wshobson/agents | 4 | `architecture-decision-records`、`evaluation-methodology`、`stride-analysis-patterns`、`threat-mitigation-mapping` |
| HKUDS/CLI-Anything | 2 | `cli-anything`、`cli-hub-meta-skill` |
| alibaba/open-code-review | 2 | `open-code-review`、`open-code-review-delegate` |
| andreaswasita/copilot-cowork-dojo | 2 | `meeting-recap`、`research-synthesis` |
| github/awesome-copilot | 2 | `refactor-plan`、`web-design-reviewer` |
| soumyaRauth/skills-hub | 2 | `api-contract-guard`、`dependency-guard` |
| vectorize-io/hindsight | 2 | `hindsight-coding-agent`、`hindsight-coding-agent-setup` |
| warpdotdev/common-skills | 2 | `diagnose-ci-failures`、`write-pr-description` |
| Cocoon-AI/architecture-diagram-generator | 1 | `architecture-diagram` |
| DietrichGebert/ponytail | 1 | `ponytail-review` |
| EgoistDeveloper/codex-skills-foundation | 1 | `source-grounded-research` |
| EveryInc/compound-engineering-plugin | 1 | `ce-handoff` |
| HengYangDS/data-department-work-guidelines | 1 | `data-department-work` |
| Henrique-All/skills | 1 | `repo-cartographer` |
| JimLiu/baoyu-skills | 1 | `baoyu-infographic` |
| MiniMax-AI/skills | 1 | `pptx-generator` |
| NousResearch/hermes-labs-plugins | 1 | `yuanbao` |
| Nutlope/hallmark | 1 | `hallmark` |
| OthmanAdi/planning-with-files | 1 | `planning-with-files` |
| QingYunA/answer-me-with-html | 1 | `answer-me-with-html` |
| Qiuner/birdview | 1 | `birdview` |
| alirezarezvani/claude-skills | 1 | `codebase-onboarding` |
| ayghri/i-have-adhd | 1 | `i-have-adhd` |
| blader/humanizer | 1 | `humanizer` |
| cathrynlavery/diagram-design | 1 | `diagram-design` |
| davila7/claude-code-templates | 1 | `api-integration-specialist` |
| duckdb/duckdb-skills | 1 | `convert-file` |
| e-eight/scicomp-skills | 1 | `run-provenance` |
| forketyfork/agentic-skills | 1 | `managing-youtrack` |
| framework-creator/framework-builder | 1 | `framework-builder` |
| freestylefly/awesome-gpt-image-2 | 1 | `gpt-image-2-style-library` |
| getsentry/skills | 1 | `code-review` |
| huggingface/skills | 1 | `huggingface-hub` |
| humanlayer/skills | 1 | `show-me` |
| imtiazrayhan/agentscamp-library | 1 | `analysis-memo-writer` |
| j4flmao/agent-skills | 1 | `data-lineage` |
| mohitagw15856/pm-claude-skills | 1 | `risk-register` |
| monoes/monomind | 1 | `automation-governance` |
| nextlevelbuilder/ui-ux-pro-max-skill | 1 | `ui-ux-pro-max` |
| nimrodfisher/data-analytics-skills | 1 | `data-context-setup` |
| obra/superpowers | 1 | `verification-before-completion` |
| obra/the-elements-of-style | 1 | `writing-clearly-and-concisely` |
| op7418/Humanizer-zh | 1 | `humanizer-zh` |
| phuryn/pm-skills | 1 | `release-notes` |
| remotion-dev/skills | 1 | `remotion-best-practices` |
| solvemotive/claude-project-kit | 1 | `ship-checklist` |
| stark-ai-de/agent-skills | 1 | `codex-memory-curator` |
| trycua/cua | 1 | `cua-driver` |
| vercel-labs/skills | 1 | `find-skills` |
| vercel/ai | 1 | `ai-sdk` |
| xcrrr/claude-skills | 1 | `data-cleaner` |
| xingkongliang/skills-manager | 1 | `manage-skills` |
| yalishevant/kotlin-backend-agent-skills | 1 | `observability-integrator` |
| yizhiyanhua-ai/fireworks-tech-graph | 1 | `fireworks-tech-graph` |

## 二、上游·经 skills.sh 注册表（5）

| 条目 | 发布者 | 子路径 |
| --- | --- | --- |
| `archify` | tt-a1i/archify | archify |
| `archify-pr` | tt-a1i/archify | archify-pr |
| `archify-review` | tt-a1i/archify | .agents/skills/archify-review |
| `obsidian-cli` | obsidianmd/obsidian-skills | plugins/obsidian/skills/obsidian-cli |
| `obsidian-markdown` | obsidianmd/obsidian-skills | plugins/obsidian/skills/obsidian-markdown |

## 三、上游·本地导入（0，12-15 已移除）

原有 4 条（nano-pdf、petdex、plan、session-librarian）都已移除：前两条的上游已把它们并进本库跟踪条目的 references（正文只差标题行），plan 由上游内建取代，session-librarian 只是 `hermes sessions` 的速查。它们的上游都已不再单独发布，Manager 也无法把来源钉在某个提交，所以「改指上游」做不到。回退存档 `rollback-own44-imports-20261215.tgz`。

## 四、上游·随安装的工具分发（3）

| 条目 | 工具 | 部署 | 说明 |
| --- | --- | --- | --- |
| `agent-reach` | 本机 Agent Reach 1.6.1 | cc, codex, hermes, opencode | 与工具 `render_skill` 生成的两版正文和三个 references 逐字节相同；升级工具后重新生成 |
| `openmontage` | OpenMontage 运行时（`~/.local/share/openmontage/…`） | cc, codex, hermes, opencode | 指向运行时生成的 agent-skill |
| `reverse-engineer-anything` | Homebrew 装的 npm 包 `rea-agents` | cc, codex | 随包分发，跟包升级 |

## 五、自有·本机创建（20）

| 条目 | 部署 | 依据 |
| --- | --- | --- |
| `agent-swarm` | codex | 7 月 3 日 16:50 本机写出 |
| `capability-admission` | codex, hermes | 7 月 4 日 06:57 本机写出 |
| `codex-thread-messaging` | cc | 10 月 15 日新增提交 `94cf814d`，本机测试后写成 |
| `convergence-engine` | codex | 8 月 21 日 00:12–00:13 一个 Codex 线程里写出（`init_skill` 模板 00:12:34、正文 00:13:07） |
| `knowledge-base` | codex | 7 月 3 日 16:50 本机写出 |
| `market-data-contract-test` | codex, hermes | 7 月 4 日 06:57 本机写出 |
| `marketplace-inventory-router` | codex | 7 月 4 日 04:05 本机写出 |
| `mermaid-design-review` | cc, codex | 9 月 25 日首次创建与安装的原始记录 |
| `owner-intent` | cc | 规则仓自己的 `intent-and-communication/skill`，本机维护 |
| `public-market-data-ingestion` | codex, hermes | 7 月 4 日 06:57 本机写出 |
| `quant-experiment-admission` | cc, codex, hermes | 7 月 4 日 06:57 本机写出 |
| `quant-research-writer` | codex, hermes | 7 月 4 日 14:56 本机写出 |
| `review-router` | codex, hermes | 7 月 3 日 16:50 本机写出 |
| `risk-aging-review` | codex, hermes | 7 月 4 日 06:57 本机写出 |
| `screenshot-qa` | codex, hermes | 7 月 3 日 16:50 本机写出 |
| `skill-stack-doctor` | cc, codex, hermes | 7 月 4 日 05:15 本机写出 |
| `spec-aligner` | cc, codex, hermes | 7 月 3 日 15:57 本机写出 |
| `terminal-sense` | codex | 7 月 3 日 15:57 本机写出 |
| `test-pilot` | codex, hermes | 7 月 3 日 15:57 本机写出 |
| `worktree-guardian` | cc, codex, hermes | 7 月 3 日 17:26 本机写出 |

## 六、自有·上游在本机出错（5）

| 条目 | 部署 | 上游 | 缺陷 |
| --- | --- | --- | --- |
| `accessibility-audit` | cc, codex, hermes | mohitagw15856/pm-claude-skills `pm-design/skills/accessibility-audit` | 把 18px 当成大字号（WCAG 是 18pt，约 24px），对比度结论会悄悄判错；还让代理不经确认运行 `npx --yes notugly` |
| `config-doctor` | codex, hermes | aj-geddes/useful-ai-prompts `skills/configuration-management` | 自带的校验脚本报错后仍打印「校验完成」，假通过 |
| `improve-skill` | hermes | openai/plugins `plugins/plugin-eval/skills/improve-skill` | 依赖本机 PATH 上不存在的 `plugin-eval` 命令，在它唯一部署的 Hermes 上跑不起来 |
| `knowledge-distillation-writer` | codex, hermes | JaimeParker/stable-jarvis `skills/knowledge-distillation-from-discussion` | 写死要本机没有的 Obsidian MCP，还会自动移动用户的源笔记 |
| `migration-buddy` | hermes | alirezarezvani/claude-skills `engineering/skills/migration-architect` | 只查字段在不在、退出码 0 就放行迁移，假通过 |

## 七、说明

- 6 条的名字与库内目录不一致，清单按目录名写，括号内是 Manager 里显示的名字：`docx`（microsoft-office）、`huggingface-hub`（hf-cli）、`ideation`（creative-ideation）、`merge-reconciler`（agent-merge-conflict-arbiter）、`ocr-and-documents`（pdf）、`pytorch-fsdp`（pytorch-fsdp2）。
- 部署一栏：cc 是 Claude Code，其余为 agent 名；「无」表示没有部署到任何 agent。
- 上游一栏只表示 Manager 跟踪的仓库，不表示该仓库的条目都被用过或验证过。
- 逐条的原始依据（来源、提交、比对记录）在 `~/projects/personal-agent-skills/provenance/<目录名>/lineage.json`；这次复核的细节在 `own44-handling-20261215.md` 与 `deep-inventory-20261214.md`。
