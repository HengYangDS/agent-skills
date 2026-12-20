# Skills 体系整理：盘点、判定与方案

最近更新：2026-12-14，第二批：11 份漏记的 provenance 补齐，来源契约写成仓库检查。

## 一、先说结论

1. 中心库 273 条，其中 **109 条当前没有任何 agent 在用**，占四成。
2. 指向发布者自己仓库的条目从 66 条增加到 **125 条**；仍指你自己的分发仓 `HengYangDS/personal-agent-skills` 的从 198 条减到 **135 条**；另 13 条是非 git 来源。上游可追溯比例 260/273。
3. 第一批共改指向 **63 条**，全部 `skills check` 报 `up_to_date`，部署关系逐条核对过，一条没变。其中 60 条正文与上游逐字节相同，本地只多一份截断的许可证副本；3 条是本地停在上游旧版、上游已经前进。
4. 第二批补了 **11 份 lineage**（`omh-*` 十个、`hf-cli`），把“每个包都有来源记录”变成仓库里可执行的检查：`deno task test` 里新增两条，查每个包有可解析的 lineage、名字不重复。22 项测试全过。
4. 没有改指向的，是有理由的：本地改了正文、本地补了调用策略文件、包里带第三方通知、上游目录名与本地不同名，或者 lineage 里根本没有上游记录。逐类见第六节。
5. 教训一条：`content_changed: true` 多数时候不等于“正文被改”，只等于“整包字节不同”。判它必须逐文件比，不能看布尔值。

## 二、盘点（只读证据）

| 项 | 值 | 证据 |
| --- | --- | --- |
| 真实库根 | `~/.skills-manager/external/library-0e7f75ac1f/skills` | `repo status --json` 的 `skills_dir`；`~/.skills-manager/skills/` 是空目录，不是库 |
| 中心库条数 | 273（12-14 删除 5 条后为 268） | 同上 `skill_count` |
| 库自身 | git 仓，远端 `HengYangDS/personal-agent-skills-library`，30+ 个 `sm-v-*` 备份标签 | `git status` / `git versions` |
| 来源类型 | git 260、skillssh 5、import 5、local 3 | `skills list --json` |
| 部署 | 164 条至少一个 agent，109 条无人用 | `deployed_to` 字段；物理链接：claude_code 65、codex 126、opencode 51、hermes 131 链接 + 35 目录 |
| preset | 只有 1 个 `default`，`skill_count: 0` | `presets list --json`；部署是逐条直挂，没有走 preset |
| 名与目录不一致 | 5 条：`agent-merge-conflict-arbiter`→`merge-reconciler`、`creative-ideation`→`ideation`、`hf-cli`→`huggingface-hub`、`microsoft-office`→`docx`、`pdf`→`ocr-and-documents` | 比对 `name` 与 path 末段 |
| 重名 | 1 组：两个 `pdf`。一个指 openai/skills，一个指 Hermes 的 OCR 包（目录 `ocr-and-documents`），内容并不相同 | `skills list --json`；两者 path 不同 |
| 来源自指 | 4 条：`nano-pdf`、`petdex`、`plan`、`session-librarian`，`source_type: import`，`source_ref` 指向库内自己的目录 | `skills list --json` |
| 残留库目录 | `external/` 下另有 5 个旧根，其中 `library-2c8e4bf549` 占 149 MB，其余为 KB～MB 级 | `du -sh` |

分类结果（完整逐条表见 `classification.csv`，该表是改指向之前的快照）：

| 类 | 条数 | 含义 |
| --- | --- | --- |
| A | 66 | 已指向发布者自己的仓库，无需改 |
| B | 180 | 上游存在且已记录，库里是宿主适配版 |
| C | 27 | 无官方可指向：本机自著、已安装工具自带、或第三方无分发 |

## 三、“官方来源”按生态怎么定

1. **发布者自己的仓库。** `anthropics/skills`、`openai/skills`、`emilkowalski/skills`、`mattpocock/skills`、`NousResearch/hermes-agent`、`HKUDS/CLI-Anything`、`obsidianmd/obsidian-skills` 等。指向它，`skills update` 直接拉发布者的新版本。
2. **你维护并签发的 `HengYangDS/personal-agent-skills` 只在一种情况下是官方来源**：包里确实有本地改动，或上游没有可指向的发布仓库。这时 lineage 是溯源地，`source_ref` 指分发仓只是载体。**凡是正文与上游一致、只多一份许可证副本的，都不该走这一道**（owner 2026-12-14：「如非必要，勿增实体」「本地补那份许可干嘛，中转干嘛」）。
3. **marketplace（skillssh）条目**只有能解析回项目自身仓库时才算官方来源（`obsidianmd/obsidian-skills`、`tt-a1i/archify` 属于此类）；解析不到的一律按策展入口处理。
4. **`import` 与 `local` 不是来源，只是收录方式。** 必须有 lineage 记录或明确标“本机维护”。

## 四、改指向的判定方法

`set-source` 的语义是“原地换源，保留 id、标签、preset 和部署”。它按整包字节比对：内容相同 → `content_changed: false`；不同 → 无 `--force` 拒绝，`--force` 用上游包覆盖中心副本（本地多出的文件会被删掉）。

所以判定不能只看布尔值，要三步：

1. 从 `provenance/<name>/lineage.json` 取发布者仓库、`package_path`、提交。
2. 用 GitHub 树接口取上游当前包的文件清单，与本机目录逐文件比 sha256。
3. 对不同的文件，再按 lineage 记的那个提交取一次：与本机相同 → 本地没动、上游前进了；不同 → 本地真的改过。

只有“本地没动”且“没有会被覆盖掉的本地策略文件/通知文件”的，才改指向。

## 五、准入与维护规则（从今往后）

**新 skill 入库只有三条路**，每条都要落到一个可查的来源：

1. **官方原样**：`skills install <owner>/<repo>/<skill>` 直接装，`source_ref` 就是发布者仓库。装完 `skills check` 确认 `up_to_date`。
2. **官方 + 宿主适配**：先在 `personal-agent-skills` 里发布（含 `provenance/<name>/lineage.json`、许可证与 notice、适配补丁），再从该仓安装。lineage 必须写全：发布者仓库、版本/提交、子路径、许可证、改了哪些文件。
3. **本机自著**：lineage 的 `source_class` 写明“本地自著/维护”，`publisher` 留空并注明所有者。不要用 `import` 把库内目录指成自己的来源。

**每次变更的顺序**（照 `skill-stack-doctor` 的“部署即消费者事务”）：读完整包 → `deploy --dry-run` 看精确效果 → 执行 → 用真实消费者核对能读到完整包 → 撤回使同一条目不可用 → 恢复后文件与原来一致。CLI 状态通过不算验收。

**去重判定**：
- 同名即冲突，必须先解决（改 `name` 或合并），否则 CLI 无法按名寻址。
- 行为重复看三件事：任务相同、产出相同、触发词重叠。保留“更近官方来源 + 职责更窄”的一条，另一条下架但要写明去向。

**一致性如何保持**（不新增并行权威）：`personal-agent-skills` 已经是 provenance 的所有者。把“Manager 的 `source_ref` 与 lineage 的发布者是否一致”做成该仓 `deno task check` 里的一个只读比对任务，定期跑一次，只报告不自动改。现在**没有**这个检查，所以库会慢慢漂。

## 六、处置结果

| 批次 | 内容 | 条数 | 状态 |
| --- | --- | --- | --- |
| 1 | 只读盘点、逐条分类、dry-run 实测 | 273 | 已完成 |
| 2 | 改指向：正文与上游一致、只多截断许可证副本 | 60 | 已完成，全部 `up_to_date` |
| 3 | 改指向：本地停在上游旧版，按上游当前内容更新 | 3 | 已完成（`arxiv`、`pretext`、`teams-meeting-pipeline`） |
| 4 | 保留本地，原因明确 | 75 | 见下 |
| 5 | 补记漏掉的上游（改 `personal-agent-skills` 的 lineage） | 11 | 已完成：`omh-*` 十个绑到已有完整记录（提交 `e41b2669` 的 `/publisher_content`、`/notice`），`hf-cli` 记为 CLI 生成物（`hf skills add`，huggingface_hub v2.4.0） |
| 6 | 结构性问题（重名、未部署、旧库目录） | 待 owner 决定 | 部分完成：两个旧库目录已删；104 条未部署与 9 条插件重名仍待 owner 决定，实测见 `deep-inventory-20261214.md` 第六、八节 |
| 7 | 把来源契约写进仓库并做成检查 | 2 项测试 | 已完成：`AGENTS.md` 新增「Keep one source class per package」，`tests/source-contract_test.ts` 查 lineage 存在与可解析、名字唯一 |
| 8 | 旧库目录、4 条自指、5 条名≠目录的实测 | 11 个目录、9 条技能 | 已完成（12-14 22:30）：结论见第七节第 3、5 条，未删未改 |

第 4 类保留的具体原因：

| 原因 | 条数 | 例子 |
| --- | --- | --- |
| 包里带第三方通知（不是上游根许可证） | 8 | `claude-code`、`sketch`、`subagent-driven-development` |
| 本地多了上游没有的资源文件 | 8 | `architecture-diagram`、`llama-cpp`、`pytorch-fsdp` |
| 本地补了 Codex 调用策略文件（`allow_implicit_invocation: false`） | 2 | `pick-ui-library`、`prototype` |
| 本地改了正文 | 5 | `ci-cd-and-automation`、`spec-driven-development` |
| 上游目录名与本地不同名，改指向等于改身份 | 4 | `context-pack`、`manual-csv-lane` |
| lineage 没有仓库记录（本机自著或工具自带） | 32 | `capability-admission`、`terminal-sense` |
| 没有 lineage 文件 | 13 | 10 个 `omh-*` |
| 其余正文不同、需要逐条判断 | 3 | `llm-wiki`、`remotion-best-practices`、`ui-ux-pro-max` |

## 七、留给你决定的事

1. ~~**109 条未部署的是否下架？**~~ 已按「先筛一批」处理（12-14）：按上游状态筛，停更的其实是 0 条——最初报的归档/停更条目是把依赖库当成了发布仓。站得住的候选 5 条已删：`requesting-code-review`、`subagent-driven-development`、`systematic-debugging`、`writing-plans`（与已安装 superpowers 插件同名同任务）、`communication-preferences`（旧归档导入）。Hermes 69、Orchestra 15、OMH 10 三组按 owner 的话整体保留。筛选依据与回滚路径见 `screening-20261214.md`。
2. ~~**两个 `pdf` 怎么办？**~~ 已按你 12-14 的「改名 pdf-ocr」处理：Hermes 那条（ID `0168c835`）名字改为 `pdf-ocr`，openai 的 `pdf`（`cada786b`）保持唯一 `pdf`。改名只动包里 frontmatter 的 `name` 与包内引用，目录、ID、标签、部署链接、`skills.external_dirs` 都不变；`skills update` same-ID 拉取后 `skills check` 为 `up_to_date`，Hermes 原生目录扫描解析出 `/pdf-ocr`、旧的 `/pdf` 消失。细节见 lineage 的 `rename_20261214`。
3. **旧库目录是否清理？** 已实测（12-14 22:30 前，`~/.skills-manager/external/` 共 11 个条目）：
   - `skills-f329e13aba` 是指向当前库 `library-0e7f75ac1f` 的**符号链接**（`readlink` 已核），不是副本，0 字节，不能删。
   - 真正可删的两个：`library-0e7f75ac1f-9a915f42c4`（248K，库内 0 条技能，空 DB）、`library-2c8e4bf549`（149M，只有 `morluto/rea` 的旧缓存克隆，无 `skills/` 目录，DB 里 270 行是切库前的快照；当前库没有这个源，要用时 Manager 会重新克隆）。合计约 150 MB。
   - 其余七个 `skills-<hash>` 是应用按单个技能建的**独立库位**，各有自己的 DB 与 `custom_tools`（如 `omh-fixture`、`film-review-reader`），装 1–2 条技能，技能在中心库都有同名项（`pdf` 原地保留、`pdf-ocr` 是改名后的同名新条），只有 `omh-fixture` 库位是 0 条。删它们等于改应用自己的库位清单，不是清残留，我不动。
   - 没有任何部署链接指向这些旧目录：四个 agent 技能根下只有三条非库链接（`orca-cli`、`orchestration`、`orca-computer-use` → `~/.agents/skills/`），无断链。
   - 22:18 那两个目录的 mtime 是我用 `sqlite3` 只读查询更新了 WAL 文件造成，没有进程在写（`lsof +D` 为空，`pgrep` 无 Manager 进程）。
4. ~~**要不要把第五节的规则写进 `personal-agent-skills/AGENTS.md`？**~~ 已写入（2026-12-14，提交 `6f0040b2`）：新增「Keep one source class per package」一节，并配 `tests/source-contract_test.ts` 两条检查，随 `deno task test` 跑。规则现在在仓库里，不只在会话笔记里。
5. **那 4 条来源自指要不要改？** 实测（12-14 22:30 读 DB）：`nano-pdf`、`petdex`、`plan`、`session-librarian` 都是 `source_type=import`，`source_ref` 就是中心库内自己的目录（自环），`status=ok`、`update_status=up_to_date`，没有更新动作会走到它。三个上游子路径（`skills/productivity/petdex`、`skills/software-development/plan`、`skills/productivity/session-librarian`）在 `hermes-agent` 已删，`set-source --dry-run` 三条都返回 `Subpath ... does not exist in the repository`；`personal-agent-skills` 仓库里也没有这四条（`skills/` 下无对应目录）。所以既不能改成发布者直连，也没有可对齐的仓库来源，只能保持 `import`。建议不动；stale 的只是 `source_ref` 的写法，不影响部署与加载。
   - 顺带核清 **5 条名≠目录**：目录由 DB 的 `central_path` 记录，与 frontmatter `name` 不一致不影响部署、更新、加载。对应关系：`agent-merge-conflict-arbiter`→`merge-reconciler`、`creative-ideation`→`ideation`、`hf-cli`→`huggingface-hub`、`microsoft-office`→`docx`、`pdf-ocr`→`ocr-and-documents`。改目录要动中心库存储，收益只是路径好看，建议不动。

## 八、未证实

- 历史来源：多数 lineage 自己写着“historical publisher ancestry unresolved”，指更早的本地卡片血缘无法证明。本次只核到 lineage 记了仓库的那些。
- 部署未做撤回/恢复演练：63 条只改了来源，`deployed_to` 与符号链接未动，逐条核对过没有变化；但按 `skill-stack-doctor` 的完整事务，撤回与恢复仍需在真正变更部署时做。
- 剩余 135 条里还能直连上游的，这一轮只核出 6 条正文与上游当前版本逐字节相同（`claude-code`、`hindsight-coding-agent`、`inspecting-hermes-desktop-dom`、`node-inspect-debugger`、`popular-web-designs`、`research-paper-writing`），其中 5 条当前无人部署。它们的本地差异只有一份 `LICENSE*` 通知文件；没改指向，因为删掉通知要逐个确认归属，而且未部署条目改来源没有消费者收益。要改，说一声。
- 135 条里另有 31 条上游目录名与本机目录名不同（改指向等于改身份）、18 条 lineage 无仓库记录、40 条上游树拉取失败（`hermes-agent` 这类巨型仓库的递归树会被 GitHub 截断），这几类没有逐条证完，所以“都不能再改指向”只对已比过的那 46 条成立。
