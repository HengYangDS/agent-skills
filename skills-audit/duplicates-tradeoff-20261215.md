# 同一 agent 内功能重复的取舍清单（2026-12-15）

## 范围与依据

只看一种重复：同一个 agent 的模型同时看得到两条或多条技能，做的是同一件事。不同 agent 各装一份不算重复。本清单只读核对，没有改动任何部署。

- Claude Code：本会话加载的技能目录；`~/.claude/settings.json` 里已启用的插件（superpowers、elements-of-style、mattpocock-skills、duckdb-skills、desktop-commander 等）；mattpocock-skills 1.3.1 的 `plugin.json`。使用次数取自 `~/.claude.json` 的 `skillUsage`，这是 Claude Code 自己记的计数，12-15 11:00 读。
- Codex：`codex debug prompt-input "probe"` 的技能目录，12-15 10:58 读，共 173 条：库部署 122 条，superpowers 7.1.0 插件 15 条，codex-security 20 条，其余为系统和 OpenAI 自带插件。openai-curated 的 remotion、coderabbit 两个插件不在目录里，所以早先列的 Codex `code-review`、`remotion-best-practices` 同名并不构成重复。Codex 近 60 天的会话记录只有 9 份，而且每份会话开头都带着整份技能目录和各技能的路径，按路径计数分不清是读过还是只列出，所以 Codex 没有可用的使用次数。
- Hermes：`hermes skills list` 共 198 条，同名只留一份。除 Orca 的 `computer-use` 歧义（属 Orca，早先已报）外，没有同名重复。
- opencode：`permission.skill` 只放行 7 条技能。它的重复出在部署层面，见第五节。
- 内容重合度：把两份正文切成每 8 个词一段，看相同的段占多少；1.00 表示正文相同。早先已核对过，记录在 `sync-collisions-20261215.md`。
- 裸名：不带插件前缀的技能名。插件里的技能在 Claude、Codex 里一律带前缀（如 `mattpocock-skills:grill-me`），所以表中「用量（裸名）」记的是库副本的使用次数。
- 对模型隐藏：技能头部写了 `disable-model-invocation: true`，模型的技能目录里不列出它，只能由你输入 `/名字` 调用。

## 一、同一技能装了两份（6 条）

两份正文相同或基本相同（重合度 0.95 以上），插件那份本来就开着。建议撤掉库副本在这个 agent 上的部署；库里保留，其他 agent 不动。

| #   | 技能                           | agent  | 库来源                     | 同时开着的插件                        | 重合度    | 用量（裸名）           |
| --- | ------------------------------ | ------ | -------------------------- | ------------------------------------- | --------- | ---------------------- |
| 1   | codebase-design                | Claude | mattpocock/skills          | mattpocock-skills 1.3.1               | 1.00      | 13 次                  |
| 2   | domain-modeling                | Claude | mattpocock/skills          | mattpocock-skills 1.3.1               | 0.96–0.98 | 2 次                   |
| 3   | improve-codebase-architecture  | Claude | mattpocock/skills          | mattpocock-skills 1.3.1               | 0.95      | 0 次，两份都对模型隐藏 |
| 4   | grill-me                       | Claude | mattpocock/skills          | mattpocock-skills 1.3.1               | 1.00      | 3 次，两份都对模型隐藏 |
| 5   | writing-clearly-and-concisely  | Claude | obra/the-elements-of-style | elements-of-style 1.0.0（只含这一条） | 1.00      | 5 次                   |
| 6   | verification-before-completion | Codex  | obra/superpowers           | superpowers 7.1.0                     | 1.00      | 无记录                 |

撤掉以后，Claude 里这几条改用带前缀的插件名，例如 `/mattpocock-skills:grill-me`。第 5 条也可以反过来处理：停用只含这一条的 elements-of-style 插件，保留库副本。两种做法都只剩一份。我建议撤库副本，因为这样不用改 `settings.json`。

## 二、插件已覆盖，库里另有一个版本（3 条）

两份内容不同，但这个 agent 上已经开着同一用途的插件或应用自带版本。第 8、9 条的 superpowers 版本在 Claude 上一直在用，用量见表。建议同样撤掉库副本在这个 agent 上的部署。

| #   | 技能                         | agent  | 库版本                  | 留下的版本                                                | 依据                                                                |
| --- | ---------------------------- | ------ | ----------------------- | --------------------------------------------------------- | ------------------------------------------------------------------- |
| 7   | pdf                          | Claude | openai/skills 的 pdf    | Claude 应用自带的 `anthropic-skills:pdf` 与 `pdf-reading` | 库版本用量 0；应用自带的两条无法移除                                |
| 8   | test-driven-development      | Codex  | addyosmani/agent-skills | `superpowers:test-driven-development`                     | Claude 上 superpowers 版用过 31 次；Hermes、opencode 上的库版本不动 |
| 9   | debugging-and-error-recovery | Codex  | addyosmani/agent-skills | `superpowers:systematic-debugging`                        | Claude 上 superpowers 版用过 40 次；Hermes、opencode 上的库版本不动 |

## 三、两条技能抢同一个触发（1 组，需要选）

| 技能                            | agent                 | 遇到「做成一页讲解」时怎么做 | Claude 用量                          |
| ------------------------------- | --------------------- | ---------------------------- | ------------------------------------ |
| answer-me-with-html（QingYunA） | Claude、Codex         | 主动做，多做，拿不准也做     | 15 次，它只做讲解页和讲解视频        |
| archify 的 Explainer（tt-a1i）  | Claude、Codex、Hermes | 先简短提议，用户要了才做     | 7 次，含画图，其中讲解页几次分不出来 |

两条指示互相矛盾，模型每次得自己挑。可选做法：

1. 撤掉 answer-me-with-html 在 Claude、Codex 上的部署，讲解页由 archify 负责，默认先提议再做。少一份要维护的技能，archify 还能画图。
2. 保留 answer-me-with-html，在共用规则里加 `[archify explainer: on-demand]`，让 archify 不再提议讲解页。技能数不减，规则多一行。
3. 不动，接受两条指示并存。

我倾向第 1 种：它少一份技能，也不用多写规则。但 answer-me-with-html 用得更多，这 15 次里有多少是你要的、多少是模型按「多做」自己触发的，我分不出来。

## 四、相近但各有分工或都有人在用（保留，不动）

下面这些组的成员职能相近，但都不满足撤除条件：内容各有侧重，或有使用记录，或属于插件、应用自带，库这一层管不到。列出来是为了让清单完整。

| 组                 | agent                 | 成员                                                                                                                                                        | 不动的理由                                                                             |
| ------------------ | --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| 通用代码评审       | Claude                | code-review（getsentry，38 次）、ponytail-review（15 次）、`mattpocock-skills:code-review`、`code-review:code-review`、`superpowers:requesting-code-review` | 两条库技能都有人在用；其余是插件。共用规则规定先用仓库自己的评审角色，这些只当第二读者 |
| 通用代码评审       | Codex、Hermes         | code-review、code-review-and-quality、ponytail-review、open-code-review 与 open-code-review-delegate                                                        | 后两条配 ocr 评审工具，共用规则点名用它；其余既没有使用证据，也没有证据表明有坏处      |
| 计划               | Claude、Codex         | planning-and-task-breakdown（14 次）、`superpowers:writing-plans`（7 次）、planning-with-files（仅 Codex）                                                  | 都有人在用，一个拆任务、一个写计划文档                                                 |
| 调研               | Claude                | source-grounded-research（75 次）、`mattpocock-skills:research`（1 次）                                                                                     | 插件那条管不到；库那条是主力                                                           |
| TDD、调试          | Claude                | `superpowers:*` 与 `mattpocock-skills:tdd`、`diagnosing-bugs`                                                                                               | 都是插件，只能整个插件启停                                                             |
| 原型               | Claude                | prototype（emilkowalski，偏界面）、`mattpocock-skills:prototype`（偏状态模型）                                                                              | 内容不同，用量都是 0，没有依据取舍                                                     |
| PR 描述            | Claude                | write-pr-description（warpdotdev）、`mattpocock-skills:pr`                                                                                                  | 用量都是 0，没有依据取舍                                                               |
| 写技能             | Claude、Codex         | `superpowers:writing-skills`、`mattpocock-skills:writing-for-agents`、`skill-creator`、`plugin-dev:skill-development`                                       | 全是插件或系统自带                                                                     |
| ADR                | Claude、Codex、Hermes | architecture-decision-records（wshobson）、documentation-and-adrs（addyosmani）、domain-modeling 里的 ADR 部分                                              | 侧重不同，没有使用证据                                                                 |
| 发布说明、上线检查 | Codex、Hermes         | writing-changelogs 与 release-notes；ship-checklist 与 shipping-and-launch                                                                                  | 没有使用证据                                                                           |
| 读懂仓库           | Codex、Hermes         | repo-cartographer、birdview、documenting-legacy-codebases、codebase-onboarding（仅 Hermes）                                                                 | 产出不同：地图、概览、文档                                                             |
| 威胁建模           | Codex                 | `codex-security:threat-model` 与 stride-analysis-patterns、threat-mitigation-mapping（wshobson）                                                            | 后两条是参考资料型，没有使用证据                                                       |
| 界面设计           | 各 agent              | ui-ux-pro-max、hallmark、frontend-ui-engineering、emil-design-eng、web-design-reviewer 等                                                                   | 各管一段（设计数据、新页面、实现、评审），没有使用证据                                 |
| 图形界面操控       | Claude、Codex、Hermes | cua-driver（Claude 7 次）、Orca 的 orca-computer-use                                                                                                        | 各属一个工具，由各自的所有者维护                                                       |

这一节的处理原则：既没有使用证据、也没有证据表明有坏处的，不凭印象删。以后若要收紧，先定每个 agent 的总数上限，再按用量从低往高删。

## 五、opencode：重复出在部署层面（交给同步规范）

opencode 同时读 `~/.config/opencode/skills`（Manager 的 opencode 目标）、`~/.claude/skills` 和 `~/.agents/skills`，按目录名认技能，同名时后读到的覆盖先读到的。所以凡是同时部署给 claude_code 和 opencode 的技能，opencode 都能从两处读到。内容相同，覆盖不出错，但部署记录多了一倍。另外 `permission.skill` 只放行 7 条，Manager 给 opencode 部署的 52 条里，大多数可能根本用不上。这件事属于同步规范第五节，不在本清单里处理。

## 执行方式与回退

- 已预演（未执行，11:03），三条命令都带 `--dry-run`：`skills undeploy --agent claude_code` 第 1–5 条，列出 5 项待撤的部署；`--agent codex` 第 6、8、9 条，列出 3 项；第 7 条用条目 ID `cada786b-…` 指定（库里有两条都叫 pdf），列出 1 项。
- 执行：去掉 `--dry-run` 再跑同样三条命令。执行后核对：`~/.claude/skills` 少了 Claude 那 6 条（第 1–5、7 条）的链接，Codex 的技能目录少了那 3 条（第 6、8、9 条），插件版本仍在。
- 回退：对同一 agent 跑 `skills deploy --agent <agent> <名字或 ID>`，链接即恢复，库里的文件始终没动。

## 未证实

- Claude 里输入不带前缀的 `/grill-me` 时，会不会自动落到 `mattpocock-skills:grill-me`。撤掉之后在 Claude 里输一次就能确认。
- Codex 的使用次数（见「范围与依据」）。
- 第三节两条指示的冲突是否真的让模型摇摆，我只读了两条技能的说明，没有查会话记录。

## 执行结果（12-15 11:15）

owner 11:14 回复「撤全部 9 条」，按第一、二节执行。

- 撤前的 9 个链接记在 `/tmp/sk-own44/undeploy9-before-111402.txt`，全部指向库里的中央目录。
- `skills undeploy --agent claude_code` 撤 6 项（第 1–5 条和 ID `cada786b` 的 pdf），`--agent codex` 撤 3 项（第 6、8、9 条），两条命令都返回 `ok`。
- 核对：`~/.claude/skills` 与 Codex 技能目录里这 9 个链接都已不在；库里 9 个目录都在。Manager 的部署记录从 372 项降到 363 项，这几条在 Hermes、opencode 以及 Codex 其余技能上的部署都没变（`skills list --json`）。
- Codex 新跑 `codex debug prompt-input`：技能目录从 173 条降到 170 条，三条裸名不再出现，`superpowers:` 下的三条仍在。
- Claude：mattpocock-skills 与 elements-of-style 两个插件仍启用，插件里对应的 5 条技能文件都在。
- 回退：`skills deploy --agent claude_code <名字或 ID>`、`skills deploy --agent codex <名字>`。

未核对：正在运行的 Claude 会话要开新会话才会看到目录变化；不带前缀的 `/grill-me` 能否落到插件那一条，仍待在新会话里输一次确认。

## 第三节执行结果（12-15 11:17）

owner 回复「撤 answer-me-with-html」，即第三节第 1 种做法。

- 撤前两个链接（Claude、Codex）都指向库里的中央目录，记在 `/tmp/sk-own44/undeploy-amwh-before.txt`。规则仓、Claude 与 Codex 的设置文件里都没有引用这个技能名。
- 预演后执行 `skills undeploy --agent claude_code --agent codex answer-me-with-html`，撤 2 项，返回 `ok`。
- 核对：两个链接已不在，库里的目录还在，这条技能现在没有部署到任何 agent。部署记录从 363 项降到 361 项。Codex 技能目录从 170 条降到 169 条，archify 仍在。archify 在 Claude、Codex、Hermes 上的部署未变。
- 回退：`skills deploy --agent claude_code --agent codex answer-me-with-html`。

## 按「跨 agent 有效、选中立官方源」复核（12-15 11:21）

owner 在 answer-me-with-html 撤除后指出：「要注意，本质上要求跨 agents 部署的有效性，skills 应该尽量选取中立的官方源头」「answer-me-with-html 与 archify 的定位不是完全相同吧」。第一、二节用的规则是「谁在这个 agent 上开着插件，就留插件那份」，它只顾单个 agent 去重，方向与这条原则相反。修正后的选源规则：

1. 发布者只发技能：库从发布者仓库装，同一份部署到需要的 agent。同一发布者在某个 agent 上的插件包装是重复通道，停用插件。适用于 mattpocock/skills、obra/the-elements-of-style。elements-of-style 插件的 `repository` 写的是 obra/elements-of-style，GitHub 上已不存在（12-15 用 `gh api` 查询返回 404），库跟的是现存的 obra/the-elements-of-style。
2. 发布者发的是跨 agent 插件，而且带技能以外的部分：各 agent 装官方插件，库不再把它的技能部署到这些 agent。适用于 superpowers，它带会话启动钩子，官方支持 Claude、Codex、Hermes、opencode 等。
3. agent 厂商自带、无法移除的技能：不再用库副本叠加。适用于 Claude 应用的 `anthropic-skills:pdf`、Codex 的 `pdf:pdf`。

按这条规则复核今天的 10 项撤除：

- 第 1–5 条（Claude 上 mattpocock 四条、writing-clearly-and-concisely）方向反了，应恢复库部署，并停用 Claude 上的 mattpocock-skills、elements-of-style 两个插件。grill-me 的正文只有一句「调用 grilling」，所以 Claude 还要补部署库里的 grilling。
- 第 6、8、9 条（Codex 上让给 superpowers）符合第 2 条，保留。
- 第 7 条（Claude 上让给应用自带的 pdf）符合第 3 条，保留。
- answer-me-with-html：两条定位不同。answer-me-with-html 把任何复杂回答写成 Markdown 草稿、由它的 CLI 排成一页，也做讲解视频；archify 的本职是十类经过校验的图、代码结构分析和图的讲解视频，讲解页只是它的一个子模式。真正冲突的只有「要不要主动做讲解页」这一点。archify 支持在规则文件里写一行 `[archify explainer: on-demand]` 关掉这个子模式的主动提议。这一行写进共用规则 `rules/AGENTS.md`，Claude（导入）、Codex（会话启动钩子注入）、Hermes（共享指引）都会读到。应恢复 answer-me-with-html，并加这一行。

复核中看到的跨 agent 缺口，本节不处理：superpowers 在 Claude 是 7.0.2、Codex 是 7.1.0，版本不一；Hermes、opencode 没装 superpowers，测试驱动开发和调试用的是 addyosmani 的版本，同一件事在不同 agent 上走的是不同技能。

## 复核后的纠正（12-15 11:24–11:31）

owner 选「1 两处都纠正」。

- 部署：先预演，再给 Claude 恢复库里的 codebase-design、domain-modeling、improve-codebase-architecture、grill-me、writing-clearly-and-concisely，补部署 grilling；给 Claude、Codex 恢复 answer-me-with-html。共加 8 项部署，部署记录从 361 项升到 369 项，各链接都指向库里的中央目录。Codex 技能目录从 169 条升到 170 条。
- 插件：`claude plugin disable --scope user` 停用 mattpocock-skills 与 elements-of-style，superpowers 仍启用。停用前的设置备份在 `/tmp/sk-own44/claude-settings-before-plugin-disable.json`。比对结果：内容上只有这两个插件的开关由 true 变为 false；Claude 的命令在写回时调整了顶层键的顺序，内容不变。回退：`claude plugin enable <插件>`，新会话生效。
- 规则：共用规则 `rules/AGENTS.md` 在「Skill deployment acceptance」之后加了一条「Skill modes set here」，写明 `[archify explainer: on-demand]`。规则仓提交 `51c8cde`，只含这一个文件，12-15 已推送，远端与本地一致。`hermes-shared-guidance.py --plain` 的输出带上了这一行，共 60,388 字节，未超过上限 65,536；Codex 和 Hermes 都经它读到这份规则。
- 未核对：正在运行的 Claude 会话要开新会话（或 `/reload-plugins`），插件停用才生效；Codex 的会话启动钩子在真实会话里是否注入这一行，只验证了钩子脚本的输出。
