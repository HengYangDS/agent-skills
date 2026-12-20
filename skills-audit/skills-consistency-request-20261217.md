# 请求：把每日技能一致性核对放进 notes 仓库，并接进 Hindsight 每日审计（2026-12-17，SKILLS 管理会话）

owner 12-17 10:2x 选了「1 接进每日审计」：这个核对不单独建定时任务，作为 `hindsight-daily-audit` 的第 9 步每天跑一次。为什么要做、查过什么、评审改了什么、实测读数，都在同目录 `skills-consistency-design-20261217.md`。

本请求分两步，各归一个会话：

## 第一步：agentic-workstation-notes 会话

把下面三个文件收进 notes 仓库的 `libexec/`，并链接到 `~/.local/libexec/agent/`，做法同 `scheduled-task-inventory.py`。文件在本目录 `skills-consistency/`，12-17 10:2x 核对过与 `/tmp/sk-own44/skills-consistency/` 逐字节相同：

| 文件                         | sha256                                                             |
| ---------------------------- | ------------------------------------------------------------------ |
| `skills-consistency.py`      | `a074dff026be74463f6bb137df9d2a49c39211b20786622ebbfa346472b09d5d` |
| `skills-consistency.json`    | `d03007543364a4da1d7637768ac1e8fce74afd833a0c2d968ea45fa576d24722` |
| `test_skills_consistency.py` | `0dcc86dd1148dc0859d69650d1b0032887baef39c742c35d858e4f58c7f21f3d` |

- 测试：`python3 -I -m unittest discover -s libexec -p 'test_skills_consistency.py'`，9 个测试，3.5 秒；Homebrew Python 3.14 与 `/usr/bin/python3`（3.9.6）都通过过。
- 脚本按 `Path(__file__).resolve()` 找配置，所以链接后仍读仓库里的 `skills-consistency.json`。
- 你们仓库若有格式检查或 lint，按仓库自己的规则处理，改动请告诉我，我把草稿同步回来。
- 顺带一件：`skills.md` 第 66–71 行把 `customize-opencode` 写成 opencode 自带的技能，并据此算出白名单 100 条。opencode 2.5.1（12-14 由 Homebrew 装）已经不带它：12-17 07:1x 在二进制里搜这个名字，0 处；`opencode api skill.list` 列出的自带技能是 `opencode`、`report`、`browser`，三个都被 `"*": "deny"` 挡住。核对现在每天都会把白名单里的 `customize-opencode` 报为 `allow_stale`。要不要从白名单里删掉它、要不要放开那三个自带技能，由 owner 定；skills.md 那句请按事实改写。

## 第二步：工具供应链会话（`hindsight-daily-audit` 的主人）

第一步落地后，用 `update_scheduled_task` 在第 8 步之后加第 9 步，并在结尾消息的「全部正常」那一行补一句「技能一致性无新问题」。建议原文如下（英文，与其余步骤一致）：

> 9. Skill deployment consistency (added 2026-12-17 at the SKILLS 管理 session's request, owner's choice 「1 接进每日审计」 of 12-17 10:2x): run `nice -n 10 timeout 1200 /usr/bin/python3 -I ~/.local/libexec/agent/skills-consistency.py`. It compares what the four agents load with the Skills Manager's records, plugin versions, opencode's skill rules, Hermes hub status and upstream skill updates; findings its config already accepts with a reason are not reported. Exit 0: say nothing about it. Exit 2: report its output as printed, after any step-8 finding; each new line is a finding for the SKILLS 管理 session to act on, not for you. Exit 1: report its one-line reason. It installs, deploys and deletes nothing; do not change its config.

- 用时：12-17 07:18 全量 8.3 秒；上游结果过期的那天，`skills check --all` 冷跑一次 4 分 47 秒（07:13，CPU 合计 27 秒，平均不到 0.1 个核），所以给了 1200 秒上限。按主机准入规则第 3 条算轻活，不领票。
- 读写：不装、不部署、不删；Skills Manager 的列表命令会改它自己数据库里的一个时间戳，`skills check --all` 会把结果写进它自己的数据库，与应用自己检查时一样。
- 今天会报什么：10:27 跑出新问题 1 条（上面的 `customize-opencode`）；上游跑过之后，还会有 5 条更新（cua-driver、gh、improve-animations、ui-ux-pro-max、hermes-agent），由 SKILLS 管理会话处理。

## 退出与回退

- 核对报出的问题归 SKILLS 管理会话；基线（配置里的 `accepted`）也由它改，每条带理由。
- 回退：删掉第 9 步与那句结尾，删掉三份文件和链接。
