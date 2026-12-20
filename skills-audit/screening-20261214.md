# 无人部署的 109 条：筛选结果（2026-12-14）

判据只有一条可用的：`deployed_to` 为空。Skills Manager 不记使用次数，本机也没有可信的调用遥测，所以“三个月没人用”在这里只能读成“当前没有任何 agent 部署它”。

## 一、按发布者分组

| 条数 | 发布者 | 上游状态（2026-12-14 查 `gh api repos/<owner>/<repo>`） |
| --- | --- | --- |
| 69 | `NousResearch/hermes-agent` | 活跃，最近推送 2026-12-14 |
| 15 | `Orchestra-Research/AI-Research-SKILLs` | 活跃，最近推送 2026-10-11 |
| 10 | `rlaope/oh-my-hermes` | 活跃 |
| 3 | `gsd-build/get-shit-done` 等 | 该仓已归档，但这 3 条的发布者同为 `hermes-agent`，所以不算停更 |
| 2 + 2 | `openai/plugins`、`openai/skills` | 活跃（2026-10-28 前后） |
| 2 | `obsidianmd/obsidian-skills` | 活跃，2026-11-26 |
| 各 1 | `cocoon-ai`、`jimliu/baoyu-skills`、`heng yangds/data-department-work-guidelines`、`huggingface/hf-mount`、`obra/superpowers` | 均活跃 |
| 1 | 无上游 | `communication-preferences`，从 `~/.hermes/skills/.archive/` 导入 |

**“上游已停”筛出 0 条。** 最初脚本报的 3 条归档、2 条一年多没提交，是把依赖库当成了发布仓；按 lineage 的发布者重判后都不成立。

## 二、站得住的下架候选：5 条

| ID | 名称 | 理由 |
| --- | --- | --- |
| `8957dd4d-86ec-4ea3-b605-8276a19578f4` | `requesting-code-review` | 已安装的 superpowers 插件提供同名同任务技能；库内这份是 Hermes 适配版（`SKILL.md` 与插件版不同，另有 `LICENSE.Hermes`/`LICENSE.Superpowers`），无人部署 |
| `1ee6cdf0-cf06-4989-803b-50dfa2c28bf5` | `subagent-driven-development` | 同上；库内 6 个文件、插件版 15 个，正文不同，无人部署 |
| `884c5c55-9627-42f5-9f50-ff5a9262f780` | `systematic-debugging` | 同上；插件版另有 5 个引用文件，无人部署 |
| `286d5460-6f29-4341-bd6a-c3bf864f89f7` | `writing-plans` | 来源已是 `obra/superpowers` 官方仓，但插件同样提供该技能，库内这份无人部署 |
| `da3db68a-1a78-4b09-9fe6-45e4888bd7ec` | `communication-preferences` | `source_type: import`，来源是 `~/.hermes/skills/.archive/` 的旧副本；内容与现在的 `reply-form.md` 规则重复，无人部署 |

回滚：前 4 条是 git 源，删除后可用 `skills install` 重装；第 5 条的源目录 `~/.hermes/skills/.archive/communication-preferences/` 仍在（已核对存在），可原样重导入。

## 三、没有动、需要整包取舍的三组

- `hermes-agent` 69 条：Hermes 自带的完整技能集，上游天天在推。
- `AI-Research-SKILLs` 15 条：模型训练/推理技能集，上游 2026-10-11 有提交。
- `oh-my-hermes` 10 条：OMH 工作流技能集，上游活跃。

这三组要么整组留、要么整组不留，逐条删没有意义；要动需要你先说用不用这套工作流。

## 处置（owner 2026-12-14 定）

- 这 5 条已从中心库删除：`skills remove` 先 `--dry-run` 报 `{"deleted":5,"failed":[]}`，再实际执行同样的 5 个 ID，回执 `{"deleted":5,"failed":[]}`。删除后中心库 273→268 条，五个 ID 与对应目录都不在了，四个 agent 的 Skill 目录里也没有它们的链接（原本就没有部署）。
- Hermes 69、Orchestra 15、OMH 10 三组按 owner 的话**整体保留**，不逐条动。
- 回滚路径：`requesting-code-review`、`subagent-driven-development`、`systematic-debugging` 仍在 `personal-agent-skills/skills/`；`writing-plans` 来自 `obra/superpowers`；`communication-preferences` 的源目录 `~/.hermes/skills/.archive/communication-preferences/` 仍在。
- `deployment-targets.json`（2026-12-04 的恢复快照）仍列着这 5 个 ID。它是恢复数据不是运行权威，快照本身有日期，没有随之改写；与 pdf-ocr 改名时同样处理。

## 未证实

- “没人用”只等于“没有部署”，不等于历史上没被调用过；本机没有使用遥测。
- 5 条候选的插件版本与库内版本内容不同（`SKILL.md` 有差异），所以“重复”指同名同任务，不是逐字节相同。
