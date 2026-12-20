# 268 条技能从哪来：逐条归因（2026-12-14 夜）

只读证据。命令与中间文件都在本目录：`origin-20261214.tsv`、`ledger-20261214.tsv`、`ledger2-20261214.tsv`、`upstream-path-20261214.tsv`、`publisher-paths-20261214.tsv`、`repoint-dryrun-20261214.tsv`。脚本在 `/tmp/origin_audit.py`、`/tmp/ledger2.py`、`/tmp/pubpath.py`、`/tmp/blobmatch.py`、`/tmp/pathmap.py`、`/tmp/drycmp.py`（临时件，结论已落在本文件）。

## 一、「这么多」是怎么来的：四批批量入库

库自身是 git 仓——`external/library-0e7f75ac1f/skills/.git`（注意 `.git` 在 `skills/` 下，不在库根），547 个提交，作者只有两个签名（`HengYang` 344 次、`Yang HENG` 203 次，同一人的两种拼法）。按「某技能在哪个提交里第一次出现」回溯（`git log --reverse --diff-filter=A --name-only`），现存 268 条里 224 条来自四批：

| 批次 | 时间 | 提交 | 现存 | 内容 | lineage 记的发布者 |
| --- | --- | --- | --- | --- | --- |
| 1 | 09-27 04:04 | `58d98da` | 81 | 把当时 Codex 的技能目录整盘搬进库（提交说明：Stage existing Codex portfolio as byte-preserving library snapshot） | 32 条无发布者，其余散在 openai/skills 等 |
| 2 | 10-02 00:11 | `3808959` | 39 | 自动备份；带进 addyosmani/agent-skills 25 条、emilkowalski/skills 12 条 | 清晰 |
| 3 | 10-12 11:04 | `7e67967` | 94 | 同步；带进 NousResearch/hermes-agent 58 条、Orchestra-Research 10 条 | 清晰 |
| 4 | 10-23 04:21 | `3cddd24` | 10 | rlaope/oh-my-hermes 十个 `omh-*` | 清晰 |

余下 45 条是零散入库（逐条有提交说明的居多）。所以体量不是一条条加出来的，是「把当时整机技能目录搬进库」加三次同步。第 1 批正是「不知道哪里来的」那部分的主要来源：32 条当时就没有发布者记录。

## 二、按来源归位（268 条 + 1 个非技能目录）

库里有 269 个目录，`shared-resources` 没有 `SKILL.md`，是 Manager 自己的共享资源目录，不算技能。

| 类别 | 条数 | 已部署 | 含义 |
| --- | --- | --- | --- |
| 1 直指发布者 | 128 | 64 | `source_ref` 就是发布者 Git 仓或 skillssh 目录，Manager 能跟上游更新 |
| 2 本仓库·有发布者·无补丁 | 41 | 12 | 记了发布者仓库与路径，库里正文与上游有差但没留补丁 |
| 3 本仓库·发布者改编 | 83 | 69 | 记了发布者，并留了 `.patch`，属「本机维护的分发版」 |
| 4 本仓库·无发布者 | 9 | 9 | 只在 `personal-agent-skills` 有，任何 lineage 都没外部仓库 |
| 5 本机路径/收录 | 7 | 7 | `source_type` 为 `local` 或 `import`（工具自带的 `reverse-engineer-anything`、`openmontage`，本机仓库的 `owner-intent`，以及 4 条自环 `import`） |

来源类型：git 256、skillssh 5、import 4、local 3。

## 三、按发布者可信度分层

「官方原版」不是二元。按仓库所有者类型与公开热度分五层（星数 12-14 用 GitHub API 读，`/tmp/repometa.tsv`）：

| 层 | 条数 | 已部署 | 代表 |
| --- | --- | --- | --- |
| A 厂商/项目官方 | 116 | 36 | NousResearch/hermes-agent 78、openai/skills 15、anthropics/skills 4、openai/codex、vercel/ai、getsentry/skills、huggingface/skills |
| B 工具或作者自带 | 33 | 22 | emilkowalski、vectorize-io/hindsight、alibaba/open-code-review、trycua/cua、rlaope/oh-my-hermes、tt-a1i/archify |
| C 知名第三方合集（★≥1000） | 73 | 57 | addyosmani/agent-skills 27、Orchestra-Research 15、emilkowalski 13、mattpocock 4、wshobson/agents 3 |
| D 冷门第三方（★<1000） | 35 | 35 | riekelt/technical-writer 4（★54）、soumyaRauth/skills-hub 2（★10）、e-eight/scicomp-skills 2（★0）、andreaswasita/copilot-cowork-dojo 2（★40）等 29 个仓库 |
| E 无发布者 | 11 | 11 | 见第五节 |

共 81 个发布者仓库。D 层 35 条全部已部署，这是「不知道哪里来的」观感里最实的一层：它们的正文来自星数 0–54 的个人仓库，本机又做了改编，所以读起来既不像官方也不像自著。

## 四、字节证据：哪些真的还是上游原样

用本地 15 个缓存克隆（`library-0e7f75ac1f/cache/repos`，共 25 万个 blob）做 git blob sha1 比对：

- 221 条全部文件都能在某个缓存 HEAD 里找到同一路径（含本仓库自己），即「本机版本在某个仓库里存在且路径一致」。
- 117 条一个匹配都没有——这些是本地改编或缓存未覆盖的发布者。
- 23 条部分匹配。

对 41 条「有发布者·无补丁」逐条跑了 `set-source --dry-run`（不动库，只让 Manager 拉上游比对），按整包字节判四类：`identical`（与上游当前版本一致）、`notice-only`（只多一份 LICENSE/NOTICE）、`older-upstream`（本地停在上游旧版，上游能追）、`local-edits`（本地改过正文）。结果见 `repoint-dryrun-20261214.tsv`。这几类的差别就是「能不能直接改指向上游」的分界：前三类可以，第四类不能。

但 `notice-only` 要打折看：多出来的那份是真实的第三方许可证，不是空文件——`architecture-diagram` 有 `LICENSE.Cocoon`（Cocoon AI，MIT），`evaluating-llms-harness` 有 `LICENSE.Orchestra`（Claude AI Research Skills Contributors，MIT）。`set-source` 只在整包字节一致时才原地换源，否则要 `--force`，而 `--force` 会删掉本地独有的文件，即这两份许可证。仓库 `AGENTS.md` 写着保留随包通知，所以这类实际只能留在本仓库，除非接受丢通知。


## 五、9 条无发布者 + 7 条本机路径

9 条无发布者（都在本仓库、都已部署）：`agent-workstation-status`、`cli-anything`、`cli-hub-meta-skill`、`codex-thread-messaging`、`knowledge-base`、`mermaid-design-review`、`productivity-first-resource-governance`、`risk-aging-review`、`terminal-sense`。lineage 里写的是「本机维护」「本机自著」「工具自带但无仓库记录」之类，没有外部仓库可指。

7 条本机路径：`openmontage`（OpenMontage 运行时目录）、`reverse-engineer-anything`（Homebrew 全局 npm 包 `rea-agents`）、`owner-intent`（`agentic-workstation-notes` 仓库里的源）、`nano-pdf`/`petdex`/`plan`/`session-librarian`（自环 `import`）。

## 六、重复：9 条与已启用插件的同名技能并存

按 frontmatter `name` 与当前已安装、已启用插件的技能比对（`installed_plugins.json` 的 `installPath` 实读）：

| 库内技能 | 插件 | 库内部署目标 |
| --- | --- | --- |
| code-review | mattpocock-skills@claude-plugins-official 1.3.1 | claude_code, codex, hermes |
| codebase-design | 同上 | claude_code, codex, hermes, opencode |
| domain-modeling | 同上 | claude_code, codex, hermes, opencode |
| grill-me | 同上 | claude_code, hermes, opencode |
| improve-codebase-architecture | 同上 | claude_code, codex |
| knowledge-base | desktop-commander@claude-plugins-official 0.2.0 | codex |
| prototype | mattpocock-skills 1.3.1 | claude_code, codex, opencode |
| test-driven-development | superpowers@superpowers-marketplace 7.0.2 | codex, hermes, opencode |
| writing-clearly-and-concisely | elements-of-style@superpowers-marketplace 1.0.0 | claude_code, codex, hermes |

这九条里有五条库内版本不是上游最新（4 条改编、1 条直指 `obra/the-elements-of-style`）。Claude Code 侧同名两条会同时出现，占上下文。是否下架，用不用插件里的那份，得由 owner 定。

## 七、lineage 本身的病：221 种结构

327 份 `provenance/*/lineage.json` 有 14 个不同的 `schema_version`，128 份根本没有这个字段，**键集合有 221 种不同组合**。`publisher_original_proven` 只在 9 份记录里是 `true`，80 份是 `false`，238 份没有这个键。也就是说「发布者是否证过」这个字段实际上读不出结论，只能读 `source_class` 的自由文本。这是「不知道哪里来的」的制度性原因：记录是逐任务写的，每次一个形状，没有统一契约。

## 八、部署面：104 条一个 agent 都没部署

从库根数据库（`external/library-0e7f75ac1f/skills-manager.db`）读 `skills` 与 `skill_targets`，`source_type` 为 git 256、skillssh 5、import 4、local 3；部署链接共 376 条（hermes 137、codex 126、claude_code 62、opencode 51）。

按每个技能的有效部署数分组：0 条 104、1 条 39、2 条 50、3 条 63、4 条 12。**104 条（39%）一个 agent 都没部署**，分布：直指发布者仓库 58、本仓库副本 39、skillssh 2、其他 5。这是「怎么会这么多」最直接的来源——不是它们都在用，而是四批批量入库把整个收藏搬进来，其中四成从未被选中。

注：`~/.skills-manager/skills-manager.db` 是一份 9-27 的空库（147 KB，`skills` 表 0 行），不是活动库；活动库在库根，1.8 MB。

## 九、改指向上游：dry-run 的最终结果

41 条有发布者、无补丁的逐条跑了 `set-source --dry-run`，结果：

| 判定 | 条数 | 含义 |
| --- | --- | --- |
| `identical` | 1 | 整包与上游一致，可直接换源 |
| `notice-only` | 10 | 只多 `LICENSE`/`LICENSE.<层>` 等通知文件 |
| `older-upstream` | 18 | 本地停在上游旧版，上游能追 |
| `local-edits` | 3 | 本机改过正文 |
| 上游子路径已不存在 | 6 | lineage 记的 subpath 已删 |
| dry-run 失败 | 4 | subpath 不是技能目录或已删 |

`identical` 那 1 条（`open-code-review`，上游 `alibaba/open-code-review` 的 `plugins/open-code-review/skills/open-code-review`）已改指向上游：revision `868682e1…`、`content_changed: true`，改后 `check` 为 `up_to_date`，codex/hermes/opencode 三条部署链接仍解析到中央包，新 `SKILL.md` 正文在位。

其余 28 条全部带一份上游在同一 subpath 没有的通知文件，`--force` 会删掉它；按仓库 `AGENTS.md`「保留随包通知」留在本仓库。其中 20 条的部署数为 0。

## 十、下一步（按收益排序）

1. **28 条带通知的，留在本仓库并延长线记录**：lineage 里补 publisher repo + subpath + commit + `distribution_reason: added_notice`，不做 `--force`。另 6 条 subpath 已删、4 条 dry-run 失败的要各自查新路径或认定为本机维护（`ideation`、`merge-reconciler` 已用 blob 比对找到新 subpath，见下一步）。
2. **9 条与插件重复的**：owner 选保留哪一份；下架库内那份或撤掉 Claude Code 侧的部署。
3. **统一 lineage 契约**：定一个 `schema_version`，必填字段（package、source_class、publisher.repo/subpath/commit 或 local_authorship、distribution_reason、retirement_condition、limits），把 221 种结构收敛；再把「有发布者必须有 subpath + commit」「改编必须有 patch + 退出条件」做成仓库测试。
4. **D 层 35 条**：要么找到更权威的同任务上游，要么在 lineage 里明确写成本机维护并给退出条件；现在它们既不是官方也没写清楚。

## 十一、12-15 改指向上游（owner 12-15：「保持与上游一致即可」「优先上游最权威的来源啊，本地修改或者落后需要评判处理啊」）

规则：每条取最权威的上游（原作者或原发布者的仓库，而非转载者或本仓库）；落后的追上游；本地修改只在「上游原样在本机会坏或误导、通用规则又兜不住」时保留，通用修复走上游 PR 而不是留在本地副本。

两项事实推翻了 12-14 的判断：

- 「改指向会丢随包许可证」不成立：`personal-agent-skills` 与库备份仓 `personal-agent-skills-library` 都是私有仓（12-15 `gh api` 读 `visibility: private`），库不构成再分发；库里 128 条直指发布者的条目本来就不带这份副本。
- Manager 的缓存克隆都是深度 1（`rev-parse --is-shallow-repository` 全为 true），据它判断「本地版本是否在上游历史里」无效。改用无内容的完整历史克隆（`/tmp/sk-hist/`，`--filter=blob:none`），每个仓库走一遍历史收集该路径下出现过的全部 blob 再比对。

已改指向（每批先把原目录打包存档，`apply-batch*-20261215.tsv` 记原 `source_ref`/`subpath`，可逐条指回）：

| 批 | 条数 | 内容 | 存档 |
| --- | --- | --- | --- |
| 1 | 34 | 12-14 dry-run 判为可改的 + 新找到路径的 + 改判作者源的 | `rollback-batch1-20261215.tgz` |
| 2 | 13 | hermes-agent 落后副本（6 条上游已搬到 `optional-skills/`，`docx` 上游改名 `microsoft-office`） | `rollback-batch2-20261215.tgz` |
| 3 | 16 | 判为「同名、本地改动不必要」的回上游 | `rollback-batch3-20261215.tgz` |

逐条判断里值得记的：`ship-checklist` 的发布者是 `solvemotive/claude-project-kit`（12-14 误抽成 alfred-lau）；`pytorch-fsdp` 上游 Orchestra 已在 2026-01-30 换成 `pytorch-fsdp2`；`architecture-diagram` 原作是 `Cocoon-AI/architecture-diagram-generator`（★7746）；Orchestra 原作的四条从 Hermes 改编版改回 Orchestra，`research-paper-writing` 已被 Hermes 扩成自己的包，留在 hermes-agent；`planning-with-files`、`ponytail-review` 取仓库里的中立版本 `skills/` 而非 `.codex`/`.openclaw` 变体。批 1 里「本地改动」的两条已逐条判过：`frontend-ui-engineering` 只有 WCAG 2.1→2.2 一行（列为上游 PR 候选），`ship-checklist` 只多 Codex 界面元数据。

不动的：`godmode`（越狱提示集，未部署）、`yuanbao`（上游 2026-11-05 删除，改成 `plugin-catalog/yuanbao.yaml`）、`xurl`（官方 `SKILL.md` 在 7.9 MB Go 仓库根目录，指过去会把整套 CLI 源码当技能包）、`agent-reach`（上游 `SKILL.md` 是未渲染模板，只能由它自己的工具生成）、`cua-driver` 跟上游默认分支而非版本标签（本机 0.73.7，上游已到 0.75.5 nightly，技能可能描述本机没有的功能，未核）。

69 条改编的逐条判定在 `judge-all-20261215.tsv`（四个只读子代理按同一标准判，原表 `judge-[ABCD]-20261215.tsv`）。

补充（12-15 上午）：`birdview` 本地 220 个文件与上游 `Qiuner/birdview` HEAD 一一对应，只有 4 个文档文件落后，已改指向上游根目录（存档 `rollback-birdview-20261215.tgz`），三条部署在位；`data-cleaner` 我方给 `xcrrr/claude-skills` 的修复 PR #6 仍未合并，按官方源规则先留本地；`agent-swarm`、`convergence-engine` 的 lineage 写明发布者未证，按本机自著处理。全库真实检查（`skills check --all`，结果 `check-all-20261215.json`）：265 条最新、3 条有更新（`improve-codebase-architecture`、`obsidian-cli`、`obsidian-markdown`），已 `skills update`，之后 268 条全部 `up_to_date`。今天合计改指向上游 64 条；库里仍指本仓库 68 条。Manager 的自动更新现为关闭（`auto_update_check_interval=off`）；应用另有 `auto_update_apply` 开关，更新会删掉本地独有文件时会自动暂停、要求手动审阅。

## 十二、12-15 换回上游原名（owner 12-15 选「1 换回上游原名」）

24 条改名或包装的本地技能换成它们包住的上游技能本身，映射见 `rename-plan-20261215.tsv`（30 个目标）：新装 26 条上游技能（目录名即上游名，`source_ref` 带仓库、子路径、分支），复用库里已有的 4 条（`ci-cd-and-automation`、`code-simplification`、`data-lineage`、`weekly-review-planning`），删掉 24 条旧条目（目录存档 `rollback-rename24-20261215.tgz`，部署快照 `targets-before-rename-20261215.tsv`，Hermes 配置备份 `hermes-config-before-rename-20261215.yaml`，权限 600）。按「最权威」原则，`prompt-harness`、`router-benchmark-curator` 包的第三方 `daymade/promptfoo-evaluation` 改用 promptfoo 官方的 `promptfoo-evals`；`verification-before-completion`、`convert-file` 不部署到 Claude Code（插件已提供）。

部署：先部署新的（Claude Code 9、Codex 19、Hermes 27 条新链接），再撤旧的（9、17、24），每步先跑 `--dry-run`。之后用 `hermes config set skills.external_dirs` 把 Manager 里部署到 Hermes 的完整集合连同两个非 Manager 目录（`~/.agents/skills`、`~/.omh/skills`）一次写回：读回 142 项与预期一致，配置其余字节不变，权限仍 600；顺带补上了此前就缺的 `archify-pr`、`archify-review`。核对：部署链接 381 条全部解析到中央包，旧名链接在磁盘上 0 条；`hermes skills list`（加宽表格）里 30 个新名全在、24 个旧名全无；Claude Code 技能清单已出现 9 个新名。

引用：规则仓里旧名的命中全部是带日期的研究、委员会草稿、`owner-words.md` 历史条目和 `supply-chain.md` 证据记录，没有一处是活的路由引用，按规则不改历史文本；四个 agent 的入口指令文件、`~/.claude/agents/` 和库内其他技能里旧名 0 处。

暂缓 7 条（带真修复，等上游 PR 的决定）：`api-stitcher`、`config-doctor`、`knowledge-distillation-writer`、`memory-curator`、`onboarding-map`、`migration-buddy`、`local-provenance-index`。`agent-reach` 不在本轮（上游是生成模板）。

## 十三、自有仓 44 条的出处复核与处理表（12-15 09:10）

owner 问「找不到上游的，是暂时找不到，还是真的没有」。复核结果和逐条处理方案写在 `own44-handling-20261215.md`：24 条里 2 条有上游（HKUDS/CLI-Anything，之前判错），21 条有本机写入记录（17 条见 7 月 3–4 日 Codex 会话原始记录），convergence-engine 出处与写入记录都没找到。处理表把 44 条分成：改指上游 18、自有·本机创建 20、自有·上游在本机出错 5、出处待查 1。上节「暂缓 7 条」的去向也在表里：上游 PR 已取消，改按「本机修改是否必要」判。库里尚未改动，等 owner 批。

## 十四、处理表执行结果（12-15 09:15–10:00，owner 说「全部按表执行」）

- 存档：`rollback-own44-A-20261215.tgz`（A 组 18 个目录）、`own44-A-before-20261215.tsv`（原来源与部署）、`hermes-config-before-own44-20261215.yaml`（600）、`apply-own44-same-20261215.jsonl`。
- 同名 12 条用 `set-source --force` 原地改源，全部成功；另装 mattpocock 的 `grilling`，部署到 hermes、opencode。
- 改名 5 条：新装 architecture-decision-records、api-integration-specialist、codebase-onboarding、codex-memory-curator 并带上原标签；run-provenance 库里原本就有且已部署到 codex、hermes。部署 cc +1、codex +3、hermes +3，撤下 cc −1、codex −4、hermes −4，移除旧的 5 条；四个 agent 目录里旧名链接 0 个。
- agent-reach：与已装 Agent Reach 1.6.1 的 `render_skill`（中英两版）和三个 references 逐字节相同，无需改动。
- Hermes `external_dirs`：用 `hermes config set` 写回 142 项，配置文件只变 8 行，读回一致，权限 600；`hermes skills list` 有新名、无旧名，ocr-and-documents 显示为 `pdf`。
- lineage：27 条补记 `source_state_2026_12_15`，personal-agent-skills 本地提交 `9361d826`（已签名，未推送），`deno task check` 与 `test`（22 通过）通过。
- 规则仓：监控默认值并入「Quiet unattended execution」，Remotion 导出另立一条，本地提交 `d52317e`（已签名，未推送）；Hermes 读取的规则正文 59,198 字节，低于钩子上限 65,536。

## 十五、4 条自有 Skill 评估后的处理（12-15 10:20–10:40，owner 说「按评估处理」）

- 保留：codex-thread-messaging、mermaid-design-review，内容不动。
- productivity-first-resource-governance：方针写进 `rules/AGENTS.md` 的「Resource governance」，并注明主机排队的负载上限是它自己的声明、不与此冲突（规则仓提交 `1e79028`，已签名，未推送；Hermes 读的规则正文 60,168 字节，低于上限）。随后从 cc、codex、hermes 撤下并从库移除。
- agent-workstation-status：从 codex、hermes 撤下并从库移除；独有的两条经验交给软件供应链会话写进 `upgrade-runbook.md`。
- 存档 `rollback-own44-retire2-20261215.tgz`；lineage 记 `retired_2026_12_15`（提交 `e648231a`）；Hermes 清单写回 140 项，只变 2 行，读回一致。两条例目在 `hermes skills list` 里已不见。
- 来源仍是本仓库的条目现为 25 条（B 19、C 5、agent-reach 1）。

## 十六、4 条本地导入已移除（12-15，owner 说「移除这四条」）

四条的上游都已不再单独发布：nano-pdf、petdex 并入已跟踪条目的 references（正文除标题行外相同），plan 改内建，session-librarian 只是 `hermes sessions` 的速查。Manager 不支持把来源钉在提交（`set-source --branch <提交号>` 报 Unable to resolve remote revision），所以改指上游做不到。四条只部署到 hermes，Hermes 里 pdf、hermes-agent 是 builtin。

处理：存档 `rollback-own44-imports-20261215.tgz`、原状态 `imports-before-20261215.tsv`；从 hermes 撤下并移除；Hermes 清单写回 136 项（4 行变化，读回一致）；lineage 记 `retired_2026_12_15`（提交 `0b742a91`）。库现 264 条、部署链接 372 个、import/local 剩 3 条（openmontage、owner-intent、reverse-engineer-anything）。
