# skills.md 需要更新的地方（2026-12-16 22:4x，SKILLS 管理会话整理）

下面是 `agentic-workstation-notes/skills.md`（最近提交 d2864bb）里因 12-16 的改动而过期或缺失的内容。每条附当前读数和复核命令；请以你自己读到的为准，不要照抄这里的数字。改动经过见本文件夹 `handover.md` 第 50–61 条，按场景的总报告是 `skills-audit/scenario-inventory-20261216.md`。

## 已经不对的

1. **opencode 白名单的条数和推导规则**（「Each harness's second list」里 opencode 那一项）。原文写 60 项，等于部署数加 `customize-opencode` 加 ponytail 7 条。现在是 100 项放行加一条 `"*": "deny"`：75 条库部署 + `customize-opencode` + ponytail 7 条 + superpowers 插件 15 条（12-16 owner「补」以后加入）+ Hindsight 安装器写进 `~/.agents/skills` 的 2 条。推导规则需要写明「含已启用插件的技能和 Hindsight 安装器的技能」。复核：`skills-manager-cli skills list --json` 里 `deployed_to` 含 opencode 的条目，与 `~/.config/opencode/opencode.json` 的 `permission.skill` 求差；`opencode debug agents`。
2. **库快照**（Registry 的「Library snapshot of 2026-12-15」）：现在库里 261 条，部署 483 处（claude_code 92、codex 156、hermes 160、opencode 75）。
3. **openclaw 12 条那一句**：`github` 仍是 openclaw 来源，部署在 Claude、Codex、opencode；另加了 cli/cli 官方的 `gh`（`skills/gh`，MIT），四端都已部署，两份并存。`polymarket → web3-polymarket` 已在 12-16 移出库（owner「全按建议」）。
4. **Open items 里 `name: pdf` 重名**：openai 的 `skills/pdf` 已在 12-16 移出库，这个重名问题已经不存在。
5. **插件渠道**：superpowers 四端仍是 7.1.0，但 Claude 的 superpowers-marketplace 钉点 12-16 从 5c907287 移到 1657301b（handover 第 56 条）。Hermes 的 ponytail 12-16 用 `hermes plugins adopt ponytail` 纳入跟踪，`check-updates` 显示 git c01848810e99、up to date；原文「manual git clone」后面应补上这一句。
6. **分类计数**（Classification at audit time）：多了 3 个 Owned 可移植包，都在 personal-agent-skills 里（提交 7495079a、cd54ed6f、2a6bba21，已推送）：hermes-local-maintenance（Hermes 后台写进 hermes-agent 的本机内容）、git-history-backup、backup-and-restore-verification（Hermes 12-10 自建）。skills.md 的「Per-entry class is derived at audit time」一条说分类在审计时推导，所以这里只需要改快照数字，或注明在哪天以后变了。

## 12-16 新发生、应该登记的

- 新入库的上游包（都与上游逐文件比对过、相同）：cli/cli `gh`；microsoft/playwright `playwright-cli`（替代 openai 转包 `playwright`，后者已从 Codex、Hermes 撤部署，仍在库里）；trailofbits 的 differential-review、supply-chain-risk-auditor、agentic-actions-auditor；duckdb/duckdb-skills 7 条（attach-db、duckdb-docs、install-duckdb、query、read-file、s3-explore、spatial）；anthropics 的 docx、pptx、xlsx、frontend-design；12-16 早些时候还有 Notion 官方 4 条、obsidian-bases、literature-search-arxiv（已部署）、hermes-agent 库版 3.3.0（部署 Claude、Codex、opencode；Hermes 用自带的那份，已还原为原样）。
- 移出库 17 条：architecture-diagram、modal-serverless-gpu、pytorch-fsdp2、serving-llms-vllm、whisper、openai `pdf`、web3-polymarket、omh 10 条（Hermes 从 `~/.omh/skills` 读 omh 自带的新版本）。
- 重名：anthropics 的 docx 在库里的目录是 `docx-2`，因为 `docx` 目录已被 Hermes 来源的 microsoft-office 占用；按名字 `docx` 部署会报歧义，要按 id 部署。
- Hindsight 两条：归安装器 `npx @vectorize-io/hindsight-coding-agents`（0.9.1）所有，它写 `~/.claude/skills` 和 `~/.agents/skills` 并每天自动更新；库里那两条已不在任何一端部署。
- Hermes 商店：卸掉了失效的 touchdesigner-mcp、yuanbao、weights-and-biases。

## 与标准本身有出入、要 owner 定的（不是登记问题）

- **duckdb**：skills.md 渠道表的「Publisher distributes the same content as both a plain Skill directory and a plugin」一行说，同一发布者同时发普通技能目录和插件时，库里那份为准，那一端的同名插件算重复渠道，要停用。duckdb 七条现在进了库，部署在 Hermes、Codex；Claude 仍用 `duckdb-skills@claude-plugins-official` 0.2.4 插件，没停。插件里多一条 Claude 专用的 `read-memories`。
- **trailofbits differential-review**：它的插件除技能外还带一个子代理 `adversarial-modeler` 和一个命令；第 5 阶段（对抗建模）正文给两条路：读随包的 `adversarial.md`，或派插件里的子代理 `differential-review:adversarial-modeler`。库副本不带子代理，派发这条路在各端会失败；读 `adversarial.md` 这条路可用，两者是同样的五步方法（22:5x 对照两份的标题）。按渠道表「Publisher ships a cross-harness plugin」一行，带技能以外内容的插件应走插件渠道；可它只有 Claude 插件，Codex 能直接读技能目录（技能里带 `agents/openai.yaml`）。

这两条由 SKILLS 管理会话报给 owner，等 owner 定；登记时可以先记为未决事项。

## 补记（12-16 22:5x）

- duckdb：owner 选了「Claude 上停用插件、改用库版」。`duckdb-skills@claude-plugins-official` 已停用（没卸载），库里 8 条已部署到 Claude；duckdb 现在部署在 Claude、Codex、Hermes 三端，opencode 没有（场景盘点的建议里本来就不含 opencode）。插件独有的 `read-memories` 在 Claude 上不再可用。登记表上这一条不再是未决事项。
- differential-review：不需要 owner 定。第 5 阶段正文给两条路，读随包的 `adversarial.md` 这条路可用，与插件子代理是同一套方法；登记成已知限制「不能交给单独的子代理去做」即可。
- read-memories（23:0x）：owner 让我把它也装进库，已装，只部署到 Claude（它读 Claude 的会话记录）。上一条说「在 Claude 上不再可用」已不成立。
- 更正（23:3x，经 agentic-workstation-notes 复核指出）：duckdb 不是「四端都走库」。八条部署在 Claude、Codex、Hermes，opencode 一条都没有，`permission.skill` 里也没有；read-memories 只在 Claude。12-16 晚上新入库的上游包确切是 17 条（1+1+3+8+4）：gh、playwright-cli、trailofbits 3 条、duckdb 8 条（attach-db、duckdb-docs、install-duckdb、query、read-file、s3-explore、spatial、read-memories）、anthropics 4 条（docx、pptx、xlsx、frontend-design），外加 14:52 的 obsidian-bases（skills.sh 来源），12-16 全天合计 18 条上游；convert-file 是 12-15 08:11 入库的，不算。依据：库数据库 `skills.created_at`（只读查询）。
