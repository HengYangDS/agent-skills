# 每日技能一致性核对：设计说明（2026-12-17，SKILLS 管理会话）

owner 12-17 05:0x 说「做每日一致性核对」，对应缺口 B5（没有东西自动查更新）与 B6（没有一条命令能说出四端是否一致）。草稿在 `/tmp/sk-own44/skills-consistency/`，同一份拷在本目录 `skills-consistency/`（07:24，`/tmp` 重启会清空）：`skills-consistency.py`（核对）、`skills-consistency.json`（四端、两套插件、opencode 白名单的声明例外、已接受的基线，每条带理由）、`test_skills_consistency.py`（9 个测试）。

## 先查了什么，为什么不够

05:0x 跑过 `tool-survey`，又逐个读了本机现有的东西：

| 现有的                                             | 覆盖什么                    | 缺什么                                                                     |
| -------------------------------------------------- | --------------------------- | -------------------------------------------------------------------------- |
| skill-stack-doctor 技能                            | 审计步骤的说明              | 没有可执行部分；旧的 Python 检查器 09-28 已退役（依赖已不存在的 IDE 配置） |
| `skills-manager-cli skills check --all`            | 上游有无新提交              | 不看部署是否落地                                                           |
| `skills-manager-cli skills sync --dry-run`         | 预设与部署的差异            | 本机只有一个空的 default 预设，读回 `targets: []`，等于什么都不比          |
| Skills Manager 应用的自动检查                      | 定期查上游                  | 数据库里是 `off`，上次 12-15 01:58；也只查上游                             |
| `hermes skills check`                              | Hermes 商店装的 7 条        | 只管商店那 7 条                                                            |
| 各端 `plugin list --json`、`opencode plugin check` | 各自的插件版本              | 各说各的，没有对齐比较                                                     |
| notes 仓库 `supply-census.py` 的 skills 渠道       | 同一个 `skills check --all` | 只查上游；每日升级任务 12-14 13:58 已删，现在只在有人叫时跑                |
| notes 仓库 `scheduled-task-inventory.py`           | 定时任务                    | 不管技能；它的写法（一份脚本、各端读法分开、中文一行一条）照搬了           |
| cisco `skill-scanner`、市场结果                    | 安全扫描、装技能            | 不比部署                                                                   |

结论：没有一条现成命令能把「Skills Manager 说部署在哪」和「各端目录里实际有什么」放在一起比。所以写一个，只做读和比，各项事实都从原生命令或原生文件读。

## 它比什么

- 四端目录对 Skills Manager 的部署记录：少链接、多链接、断链、不归库管的实目录或外链（Hermes 自带种子与商店装的按它自己的清单除外）。
- 四端以外登记在 Skills Manager 里的 agent，目录里出现库链接的（grok、pi 各有一条）。
- opencode 白名单对「部署到 opencode 的 + 两套插件的技能 + 配置里声明的例外」：缺的、多的、第一条不是 `"*": "deny"` 的。
- superpowers、ponytail 在四端是否都装、都启用、版本一致。
- `hermes skills check` 里不是 up_to_date 的。
- `skills check --all` 的上游更新，按「名字@远端提交」记，所以同一条以后又有新提交会再报。

已接受的基线写在配置里，每条带理由；只有不在基线里的才算新问题，退出码 2。读不到某个来源时只报那一项，其余照查，退出码 1。

## 实测（12-17）

- 05:28 不查上游跑一次：7.3 秒，未加基线时 19 条。逐条看过：Hindsight 安装器写的 2 个目录、Orca 的 3 个链接、grok 和 pi 各 1 个库链接、opencode 白名单里 10 个名字（`customize-opencode`、Hindsight 2 条、ponytail 7 条）。ponytail 那 7 条和插件版本一项是脚本自己的错（没找到 opencode 缓存里带 `@` 的包目录），已改。
- 05:32 全量跑一次：9.7 秒（上游结果沿用 04:50 那次；04:50 冷跑 `skills check --all` 用了 283 秒，当时 1 分钟负载约 16–18）。新问题 4、已接受 10。
- 新问题里 creative-ideation 的 `invalid_install` 是已知情况：商店锁文件记着 `creative/creative-ideation`，那里是 Skills Manager 指向库的链接，12-16 决定不动；已加进基线，理由里写明不要对它跑 `hermes skills uninstall`（可能顺着链接删到库里）。
- 剩下 3 条是真的上游更新，都在 12-16 晚（UTC 18:13–20:34）提交：gh（cli/cli trunk，技能目录里只改了 `references/events.md` 两行；cli/cli 最新正式版 v2.107.0 是 12-10 发的）、improve-animations（`PLAN-TEMPLATE.md` 改 6 行）、ui-ux-pro-max（`scripts/core.py` 加 118 行，另加一个测试）。

## 还没定的

- 放哪：本机的主机脚本都在 notes 仓库 `libexec/`，再链接到 `~/.local/libexec/agent/`；那个仓库归 agentic-workstation-notes 会话。
- 怎么每天跑：建议作为 `hindsight-daily-audit` 的第 9 步（它已经每天调 `scheduled-task-inventory.py`），不另建定时任务；那个任务归软件供应链会话。
- `skills check --all` 会把结果写进 Skills Manager 自己的数据库（和应用自己查时一样），所以严格说不是零写入；脚本说明里写了。

## 独立评审与修改（12-17 05:4x–07:2x）

一个没看过代码的评审代理读了脚本，报了 4 条严重、6 条中等和几条轻微问题。除第 6 条外都已改完，9 个测试通过（Homebrew Python 3.14 和系统 Python 3.9 各跑一次）。

- **opencode 白名单按显示名比，opencode 实际按文件夹名查**：这条当场证实了。`opencode api skill.list` 读回 165 个技能，id 取自文件夹名；`notion-meeting-prep` 的文件夹叫 `notion-meeting-intelligence`，白名单里写的是前者，`opencode debug agents` 的 8 个 agent 对它都判 deny。脚本已改成按文件夹名比较。白名单也已改：07:20 把这一个键改名，其余字节不动；改前备份在 `/tmp/sk-own44/backup-oc-notion-20261217/`，哈希 `2178860e…` → `922d205b…`；重启服务后 8 个 agent 都判 allow。07:21 真实跑一次 `opencode run`，skill 工具加载了它（6785 字符），首行是 `# Meeting prep`，用时 81 秒。
- 白名单改用 `opencode debug config` 输出的规则：这是 opencode 合并后的有序列表，脚本按「最后一条匹配的生效」判断，并认通配。
- 已声明的 agent 没有根目录，记作读取失败。以前这种情况会静默通过。
- `hermes skills check` 的表格先去掉颜色码，再用它自己报的总数核对行数，对不上就记作读取失败。
- 超时会杀掉整个进程组，不只杀直接子进程。
- 有来源读取失败、或跳过了上游检查时，不再提示「基线里的项可以删」。
- opencode 插件按包名精确匹配，不再按子串匹配。
- 同名插件，以启用的那份为准。
- Hermes 自带的名单只用来豁免实目录，不豁免链接。
- 说明文字已改正：Skills Manager 的列表命令每次都会改写它数据库里的一个时间戳，`skills check --all` 会写入检查结果，和应用自己运行时一样。所以这个核对不算严格只读，但它不装、不部署、不删任何东西。
- **第 6 条没做**：Codex 也加载 `~/.agents/skills`；Hermes 的 `external_dirs` 里有 `~/.agents/skills` 和 `~/.omh/skills`；opencode 也加载 `~/.claude/skills` 和 `~/.agents/skills`。往这几个目录里手放的技能，现在的核对看不到。把它们加进来要扩大核对范围，留给 owner 定。另外，评审看到 Hermes 里有两个技能都叫 `orca-computer-use`：`~/.agents/skills/computer-use` 是 11-05 建的链接，指向同目录下的 `orca-computer-use`。

## 07:18 的读数

全量跑一次用时 8.3 秒。上游结果沿用 07:13 那次；那次冷跑用了 4 分 47 秒，CPU 时间共 27 秒，平均占不到 0.1 个核，按主机准入规则算轻活，不需要领票。修好 notion 那条之后，07:22 剩下的新问题是：

- `customize-opencode` 在白名单里，但 opencode 2.5.1（12-14 装的）已经不带它了：二进制里搜这个名字 0 处。现在 opencode 自带 `opencode`、`report`、`browser` 三个技能，都被 `"*": "deny"` 挡住。skills.md 里还把 `customize-opencode` 写作 opencode 自带的技能，这句已经过时。
- 上游更新 5 条，都是 12-16 晚上（UTC）提交的：
  - cua-driver：只改了 SKILL.md 里的版本号行，0.76.4 → 0.76.5。
  - gh：cli/cli trunk 改了 `references/events.md` 两行，最新正式版 v2.107.0 不含这个改动。
  - improve-animations：`PLAN-TEMPLATE.md` 改了 6 行。
  - ui-ux-pro-max：`scripts/core.py` 加了 118 行（葡萄牙语搜索别名），另加一个测试。
  - hermes-agent：主干上这个技能目录的内容，和 12-16 23:03 UTC 发布的正式版 v1.0.6 一致；本机 Hermes 还是 v1.0.3。原来基线里接受的是旧的远端提交，新提交一出现就重新报出来了，这正是设计的用意。

## 12-17 11:45 之后：上游更新被应用自动升完，Hermes 出现 4 条基线项

07:18 报的 5 条上游更新，在 11:45:38 Skills Manager 桌面应用启动后被它自己的自动更新在 11:45:48–11:49:20 升完（另有 2 条未部署的 Hindsight 库副本一起升了）。逐条和上游比过，库文件和上游一致，改动都小；不用再升，也不用回退。明细见 `handover.md` 第 74 条。

同一时段 11:48:54 Homebrew 重倒了 hermes-agent 0.22.4_1，瓶子里的 `optional-skills` 比 `~/.hermes/skills/` 里已装的商店副本旧。`hermes skills check` 拿瓶子那份比，于是报 sketch、rss-feeds、reddit-reading、research-paper-writing 4 条有更新；实际已装副本与上游 main（v1.0.6）一致，跑 `hermes skills update` 会降级。4 条按 `hermes_hub:<名字>` 加进基线，每条理由写明原因、不要跑 update、等 Hermes 配方升级后再看。这个核对只看结果、不解释原因；以后 Hermes 配方升级后读数回到 0 条，基线里这 4 条就可以删。
