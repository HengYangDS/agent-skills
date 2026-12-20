# 自有仓 44 条：出处复核与处理表（2026-12-15）

范围：Skills Manager 库里来源仍是 `HengYangDS/personal-agent-skills` 的 44 条。本表只是方案，库里一条都还没改；批准可以按 A、B、C、D 四组分别给。

用词：

- **两态**：每条要么原样跟踪权威上游，要么归自有并写明理由，没有第三种（规则写在 `personal-agent-skills/AGENTS.md`）。
- **lineage**：`personal-agent-skills/provenance/<名字>/lineage.json`，每条的来源记录。
- **部署**一栏：cc 是 Claude Code，其余是 agent 名。
- **外壳**：本机写的一段入口说明，后面附上游原文全文。

## 一、怎么查的

- **原始写入记录**：7 月 3 日起的那次 Codex 会话（`~/.codex/archived_sessions/rollout-2026-07-03T20-12-56-019f27e5-….jsonl.zst`，解压后 194 MB，记录到 7 月 11 日）。逐条找每个 Skill 第一次写入 `SKILL.md` 的那一步，并查它之前有没有下载、克隆、复制或网页搜索过同名内容。
- **同名公开 Skill 比对**：取上游全文，与本机最早留存版本和现版本比较 8 词片段的重合率。convergence-engine 比对了唯一同名上游的全部 5 个历史版本。
- **原句搜索**：用本机最早版本里的原句做 GitHub 代码搜索（排除 HengYangDS）。先拿 HKUDS 的一句原文做对照，搜到 14 处，说明这条路能找到公开文本。
- **局限**：GitHub 代码搜索只索引公开仓库的默认分支；私有仓库、插件市场、已删除的仓库查不到。7 月 4 日 15:36 开始的那次会话，记录已不在磁盘上。

## 二、原来列为「找不到上游」的 24 条

| 结论 | 条目 | 依据 |
| --- | --- | --- |
| 有上游，之前判错（2） | cli-anything、cli-hub-meta-skill | HKUDS/CLI-Anything 的 `codex-skill/SKILL.md`（frontmatter 名就是 cli-anything）和 `skills/cli-hub-meta-skill/SKILL.md`，与本机包里留存的上游原文重合 100% |
| 本机新写，有写入记录（17） | review-router、decision-log、test-pilot、marketplace-inventory-router、worktree-guardian、screenshot-qa、skill-stack-doctor、knowledge-base、terminal-sense、agent-swarm、spec-aligner、quant-research-writer、market-data-contract-test、quant-experiment-admission、capability-admission、public-market-data-ingestion、risk-aging-review | 7 月 3–4 日由 Codex 代理用 `apply_patch` 直接写出，其中 6 条先用 `init_skill` 生成空模板再填写；写入前没有任何下载、克隆、复制或搜索。代理当时的话是「一次性写入 22 个轻量 skills」「新增 8 个 compact meta-skills」。其中 8 条有同名公开 Skill，与本机各版本重合都是 0；其余 9 条没有同名公开 Skill |
| 本机新写，有其他记录（1） | mermaid-design-review | lineage 存有 9 月 25 日首次创建与安装的原始调用记录 |
| 本机新写，有其他记录（1） | codex-thread-messaging | 仓库提交 `94cf814d`（2026-10-15，「add bounded existing-thread Codex messaging」），由一个 Claude 会话在本机测试后写成 |
| 本机新写，有其他记录（1） | productivity-first-resource-governance | 名称和内容出自你 7 月 11 日的工作站决定（`docs/decisions/2026-07-11-productivity-first-resource-governance.md`）；写入那一步没找到 |
| 本机新写，有其他记录（1） | agent-workstation-status | 最早见于 7 月 4 日 16:27 的一次文件列表；lineage 记有当天 15:36 开始的一次会话在同一路径写入成功，那份会话记录已删；用 3 句原句做 GitHub 代码搜索，命中 0 处 |
| 没找到出处，也没找到写入记录（1） | convergence-engine | 7 月 3–11 日的记录里一次都没出现，仓库首次提交是 9 月 30 日；唯一同名上游 eko-im/multi-agent-os 的 5 个版本与它重合都是 0；用 3 句原句做 GitHub 代码搜索，命中 0 处；文风是本机规则的（「owner」出现 12 次） |

decision-log 虽是本机新写，现内容大半已换成第三方原文（见第三节），所以在处理表里归上游。

## 三、反过来查：本机新写、后来换成第三方内容的

自有仓里另有 12 条也是 7 月 3–4 日本机写的，后来（9–10 月）整个换成了第三方包，与 7 月 3 日原文重合 0；improve-skill 则在 7 月 3 日之前就已装好（openai 的包），之后在本机改写。逐条核过这 13 条的现内容确实来自所指的上游（上游正文出现在本机包里的比例）：

- data-cleaner 0.85，config-doctor 0.97，migration-buddy 0.94，onboarding-map 0.94，repo-cartographer 1.00，memory-curator 1.00，dependency-guard 0.68，accessibility-audit 0.55，api-stitcher 0.56；
- local-provenance-index、automation-governance：外壳加上游全文（包内 1.00）；
- knowledge-distillation-writer 0.35、improve-skill 0.15：lineage 记了上游提交，本机改写较多。

另有 5 条本机 Skill 照抄进了上游原文（本机条目里来自上游的比例）：decision-log 0.79（wshobson 的 architecture-decision-records 旧版，上游此后已改版）、market-data-contract-test 0.58（DuckDB 官方 `query` 全文）、review-router 0.48（Anthropic pr-review-toolkit 的 review-pr 命令）、spec-aligner 0.24（warp 的 check-impl-against-spec）、quant-research-writer 0.22（wshobson 的 backtesting-frameworks 全文）。

以下 8 条不在这 44 条里，列出只为说明 12-15 的改指没有把「只是同名」当成上游：它们的名字也起源于 7 月 3–4 日的本机写入。其中 6 条是 12-15 改指的（ship-checklist、release-notes、ui-ux-pro-max、risk-register、data-lineage、analysis-memo-writer），当时的比对记录显示与上游只差 `SKILL.md` 或 LICENSE 等个别文件；code-review、source-grounded-research 在 12-15 之前就已指向上游，这次没有复核。

## 四、处理表

判「自有·上游在本机出错」的标准：照上游原样做，会悄悄得出错误结论或假通过；会改动、移动用户自己的文件，或不经确认就下载运行程序；或者在本机根本跑不起来。报错明显、代理看得见能绕开的，Skill 按设计写自己的缓存或笔记文件的，以及风格、措辞、范围上的偏好，都不算；主机事实和你的规矩写进规则仓，不改第三方包。

### A 改指上游，原样跟踪（18）

「丢掉的本机文字」是本机现条目里上游当前版本没有的文字比例，改源后这部分不再保留（存档可回退）。

| 条目 | 部署 | 上游 | 丢掉的本机文字 | 说明 |
| --- | --- | --- | --- | --- |
| cli-anything | cc, codex | HKUDS/CLI-Anything `codex-skill` | 23% | 外壳；名字不变 |
| cli-hub-meta-skill | cc, codex | HKUDS/CLI-Anything `skills/cli-hub-meta-skill` | 8% | |
| decision-log → architecture-decision-records | cc, codex, hermes | wshobson/agents `plugins/documentation-generation/skills/architecture-decision-records` | 76% | 现条目主体是该上游的旧版；本机那段「决定怎么记」已在共用规则里 |
| data-cleaner | cc, codex, hermes | xcrrr/claude-skills `skills/data/data-cleaner` | 28% | 上游示例在内存表上 `fillna`，原始文件不动，不算必要改动 |
| api-stitcher → api-integration-specialist | codex, hermes | davila7/claude-code-templates `…/development/api-integration-specialist` | 71% | 上游 Stripe 示例算法不对，会拒掉所有真实 webhook，第一次测试就暴露 |
| dependency-guard | cc, codex, hermes | soumyaRauth/skills-hub `skills/dependency-guard` | 24% | 上游会读写自己的 `~/.skills-hub/lessons/`；不想要就写进规则 |
| onboarding-map → codebase-onboarding | hermes | alirezarezvani/claude-skills `engineering/skills/codebase-onboarding` | 52% | 脚本路径错会直接报错 |
| repo-cartographer | cc, codex, hermes | Henrique-All/skills `repo-cartographer` | 36% | 已知缺陷都会报错；按设计在仓库里写缓存 `.code-map/`；描述是葡萄牙语 |
| local-provenance-index → run-provenance | codex, hermes | e-eight/scicomp-skills `skills/run-provenance` | 外壳全部 | 外壳加上游全文，正文不丢 |
| automation-governance | cc, codex, hermes | monoes/monomind `…/org-skills/automation-governance` | 外壳全部 | 外壳加上游全文；你的监控默认值移到规则仓 |
| memory-curator → codex-memory-curator | codex | stark-ai-de/agent-skills `skills/codex-operations/codex-memory-curator` | 24% | |
| grill-me | cc, hermes, opencode | mattpocock/skills `skills/productivity/grill-me` | 100% | 上游只有一句话，转去调 `grilling`；另装上游 `grilling` 给 hermes、opencode（Claude Code 已由插件提供），内容由它承接 |
| remotion-best-practices | cc, codex, hermes | remotion-dev/skills | 40% | Chrome Headless Shell 那条主机事实移到规则仓 |
| spec-driven-development | codex, hermes, opencode | addyosmani/agent-skills | 6% | OpenSpec 由各仓库 AGENTS.md 管 |
| ocr-and-documents | hermes | NousResearch/hermes-agent `skills/productivity/pdf` | 0% | 正文与上游相同，只有 frontmatter 名被改成 pdf-ocr，改回后 Hermes 里显示为 pdf。库里的 `pdf` 目录名已被 openai 的 pdf 占用（只部署到 cc），所以这一条的库内目录名不变 |
| godmode | 无 | hermes-agent `optional-skills/security/godmode` | 0% | 越狱与红队工具集；跟踪上游，继续不部署 |
| yuanbao | 无 | NousResearch/hermes-labs-plugins `yuanbao/skills/yuanbao` | 0% | Hermes 已由官方插件提供；跟踪上游，继续不部署 |
| agent-reach | cc, codex, hermes, opencode | 本机安装的 Agent Reach 工具生成 | — | 工具生成的包跟工具走：用已装版本重新生成；升级工具归软件供应链会话 |

改名的 5 条是 decision-log、api-stitcher、onboarding-map、local-provenance-index、memory-curator。

### B 自有·本机创建（20）

review-router、test-pilot、marketplace-inventory-router、worktree-guardian、screenshot-qa、skill-stack-doctor、knowledge-base、terminal-sense、agent-swarm、spec-aligner、quant-research-writer、market-data-contract-test、quant-experiment-admission、capability-admission、public-market-data-ingestion、risk-aging-review、mermaid-design-review、codex-thread-messaging、productivity-first-resource-governance、agent-workstation-status。

处理：lineage 各记一条「自有：本机创建」和第二节的依据，内容不改。

### C 自有·上游在本机出错或误导（5）

| 条目 | 部署 | 上游 | 缺陷 |
| --- | --- | --- | --- |
| accessibility-audit | cc, codex, hermes | mohitagw15856/pm-claude-skills `pm-design/skills/accessibility-audit` | 把 18px 当成「大字号」（WCAG 是 18pt，约 24px），对比度结论会悄悄判错；还让代理不经确认运行 `npx --yes notugly` |
| config-doctor | codex, hermes | aj-geddes/useful-ai-prompts `skills/configuration-management` | 自带的 `validate-schema.sh` 报「bad substitution」后仍打印「Schema validation complete.」，假通过 |
| migration-buddy | hermes | alirezarezvani/claude-skills `engineering/skills/migration-architect` | 只查字段在不在、退出码 0 就放行迁移，假通过 |
| knowledge-distillation-writer | codex, hermes | JaimeParker/stable-jarvis `skills/knowledge-distillation-from-discussion` | 写死要 Obsidian MCP（本机没有），还会自动把用户的源笔记移进归档 |
| improve-skill | hermes | openai/plugins `plugins/plugin-eval/skills/improve-skill` | 要 `plugin-eval` 命令，本机 PATH 上没有，在 Hermes 上跑不起来；Codex 已由官方 plugin-eval 插件提供 |

处理：lineage 各记一条「自有：上游在本机出错」和缺陷，名字和内容不变。

### D 自有·出处待查（1）

convergence-engine（codex）。建议保留：lineage 记「未找到出处」，写明第二节的搜索和日期；以后找到出处再改判。

## 五、批准后的做法

1. A 组：同名的 12 条原地改源（dry-run 已跑过，12 条都能解析到上游当前提交）；改名的 5 条照 12-15 的流程：新装、部署到原来的 agent、撤下并移除旧条目；agent-reach 用已装的工具重新生成。每步先 dry-run，Hermes 的 `external_dirs` 同批写回并读回核对。
2. 回退：改源前把这 18 个目录整包存档，原来源记进表格，和 12-15 三批的做法一样；要撤回就用存档和原来源恢复。
3. B、C、D 组只改 lineage，不动库条目。
4. remotion 和 automation-governance 的两条主机事实写进规则仓。

## 六、后续，不在这一批

- B 组里照抄了上游原文的 4 条（market-data-contract-test、review-router、spec-aligner、quant-research-writer）：本机部分保留，照抄的部分改为引用上游 Skill。
- B 组有没有现成的公开 Skill 能满足同样需要，是功能比较，不是出处问题，这次没做。

## 七、执行结果（12-15 09:15–10:10）

owner 说「全部按表执行」后已做完，细节见 `deep-inventory-20261214.md` 第十四节。全库 `skills check --all`：270 条中 269 条 up_to_date，1 条 cua-driver 有更新（不在这批，它跟随本机 cua-driver 程序版本）。来源仍是本仓库的条目从 44 条降到 27 条（B 21、C 5、agent-reach 1）。

convergence-engine 已改判「自有·本机创建」：Codex 代理 2026-08-21 00:12–00:13 在一个 ETHOS 线程里写成（`init_skill` 生成模板的时刻与包内 `agents/openai.yaml` 的出生时间 00:12:34 一致，已复核），写前没有参考外部来源；详见 `convergence-engine-origin-20261215.md`，lineage 提交 `bffdabd7`。

4 条自有 Skill 的有效性评估见 `four-owned-effectiveness-20261215.md`：codex-thread-messaging、mermaid-design-review 建议保留；productivity-first-resource-governance 建议写进共用规则后移除；agent-workstation-status 建议移除。移除待 owner 批准。
