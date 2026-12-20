# 向各 agent 同步 Skill 的规范（草案，2026-12-15）

状态：Claude Code 与 Codex 两节依据已核实；Hermes 与 opencode 两节等调研回来补齐。规范成文后进规则仓。

## 一、总原则

1. **库是唯一真源，agent 目录只放链接。** 两个 agent 都跟随符号链接（Claude 文档明写，Codex 文档明写，本机 64 + 122 条链接全部生效）。不在任何 agent 目录里放副本。
2. **技能名全局唯一。** Claude 同名是覆盖（企业 > 个人 > 项目，个人压项目），Codex 同名是并存（两条都出现）。同一个冲突两边行为不同，验收结果不可能一致，所以在库这一层拦住。
3. **插件是另一条通道，不冒充本地技能。** 两边插件技能都带 `plugin-name:` 前缀，永不与裸名竞争。库技能始终以本地技能分发，不包装成插件。
4. **按需求选，不对称铺开。** 一个 agent 需要哪种能力才部署哪种；总数有上限（见第六节），超限先删再加。

## 二、Claude Code

- 读的位置：企业、`~/.claude/skills`（个人）、项目的 `.claude/skills`、子目录的 `.claude/skills`（懒加载）、`--add-dir`、插件、claude.ai 账号。
- **不读 `~/.agents/skills`。** 放那里的技能对 Claude 不可见，必须另在 `~/.claude/skills` 建链。
- 同名：企业 > 个人 > 项目，裸名只有一个赢家；插件技能带前缀，不参与；技能赢 `.claude/commands/` 里的同名文件。
- 链接：`~/.claude/skills/<名字>` 可以是符号链接，读目标，多个位置指向同一个只加载一次。
- 刷新：改内容或新增，当前会话即生效，必要时 `/reload-skills`；改 `name:`、改目录名、增删插件要新会话或 `/reload-plugins`。
- `disable-model-invocation: true`：不进模型目录，仍可 `/name` 调用。本机 66 条里 7 条如此，所以「目录 66、模型可见 59」是正常状态。

## 三、Codex

- 读的位置：`~/.codex/skills`、`~/.agents/skills`、`/etc/codex/skills`、自带 system 技能、项目内的 `.agents/skills`（从当前目录上溯到仓库根）、插件。
- 同名：**不合并，两条都出现在选择器里**。插件技能带前缀。
- **目录预算**：默认用模型上下文的 2%，未知窗口时 8000 字符，`skills.max_context_tokens` 上限 10000；超限先砍描述、再砍技能并告警（静默截断风险）。
- 0.176 起默认只放名字和位置，不放描述（`[features] omit_skill_descriptions = false` 可恢复）——所以技能名要能独立表意。
- 刷新：内容与新增自动检测，最坏重启；配置改动（`[[skills.config]]` 等）一律重启。

## 四、Hermes

依据：Hermes v1.0.3 源码（`~/.hermes/hermes-agent`，提交 `0d11464`）与进程内只读探测。

- 发现顺序：受信任项目的 `.hermes/skills`、`.agents/skills` > `~/.hermes/skills` > `skills.create_dir` > `skills.external_dirs`，低层赢，输的一侧标 `shadowed`，名字调不到。
- 扫描器只有一套，CLI、Dashboard `/api/skills`、斜杠命令、提示词索引同源；`followlinks=True`，子目录链接跟随。之前「Dashboard 跳过子目录链接」的说法与源码不符。
- 同层同名：同一真实路径或字节相同取最浅，否则判 `ambiguous`，拒绝猜。别名（frontmatter name、目录名、相对路径）全层共享，被低层占用后高层那条彻底不可加载。
- 刷新：改配置后下一次 CLI 调用或 `/api/skills` 即生效，不需要 `/reload-skills`；只有系统提示词里的技能索引要新会话。
- **`external_dirs` 不能自动生成**：无通配、无同步子命令，只能整表写回（`atomic_config_write`）。
- `external_dirs` 还声明归属：落在外部根之下的技能，后台整理器（curator）不会自动删除或归档。内容修改不受这一条限制，源码 `tools/skill_manager_guards.py` 的注释写明内容写入不按归属拦截。本机 curator 记录（`~/.hermes/skills/.curator_ledger.jsonl`）显示，Hermes 会话在 10-17、11-20、11-21 经链接直接改过库里 5 个技能的文件，当时逐技能项还在；这些字节 12-15 核对时已全部被替换或删除。
- 撤掉逐技能项后，库技能不再算外部技能，但仍不会被自动归档：curator 只自动归档 `created_by: agent` 的技能。12-15 读 `.usage.json`，240 条记录里 6 条是 agent 建的，都不是库部署的技能。这一条只读了代码和记录，没有实跑。

### 本机问题（12-15 实测）

136 条里 134 条是逐技能项 `skills/<名字>`，它们解析后全部等于库里的真实目录，而同一技能已经在 `~/.hermes/skills` 有一份链接——local 层永远赢，所以这 134 条对可加载技能数贡献 0，只产出 138 行 `shadowed`。真正起作用的 12 个技能全部来自两条整库根。

还有一处真故障：`~/.agents/skills/computer-use` 与 `orca-computer-use` 同层同名（都声明 `name: orca-computer-use`），路径别名又被 local 层占用，两条都不可加载。

### 规范

1. **一种机制，不要两套记录。** 部署用 `~/.hermes/skills` 的链接（Manager 的部署模型就是链接），`external_dirs` 只放库外的根（本机是 `~/.agents/skills`、`~/.omh/skills`），不放逐技能项。
2. 逐技能项的隐患不止冗余：某个名字一旦只在外部提供，`hermes update` 的播种会跳过同名内置技能；反过来，撤掉逐技能项后，下次更新可能把与库同名的内置技能播到 local 层，造成同层同名。改动前后都要用清单核对。
3. 验收：新进程 `hermes skills list` 与 `/api/skills` 各看一次，两者应一致。

## 五、opencode 与 Manager

依据：opencode 2.5.1 二进制内嵌的源码与运行日志；Manager 1.44.0 的 CLI 与数据库，只读，部署命令只跑了 `--dry-run`。详见 `sync-research-opencode-manager-20261215.md`。

opencode：

- 读五处：自己的 `~/.config/opencode/skills`（Manager 的 opencode 目标）、项目内 `.opencode/skills`、配置项 `skills`，以及兼容层 `~/.claude/skills`、`~/.agents/skills`。跟随链接，按目录名认技能，同名时后读到的覆盖先读到的，目录一变就自动重载。
- 还有一份放行名单 `opencode.json` 的 `permission.skill`。本机写的是全部拒绝，只放行 7 条。
- 所以 opencode 实际看得见的，不等于 Manager 给它部署的。部署给 claude_code 的，它从兼容层也读得到；部署给它的 52 条，大多数被放行名单拦住。被拦的是对模型完全隐藏，还是调用时才拒绝，未证实。

Manager：

- 生效的数据库是库仓库里那份 `skills-manager.db`。`~/.skills-manager/skills-manager.db` 是空库，查它会得出错误结论。
- 在 Manager 眼里，一个 agent 只是一个技能目录。它没有部署后钩子，也不写任何 agent 的配置名单（Hermes 的 `external_dirs`、opencode 的 `permission.skill`）。
- `skills deploy --agent A --agent B` 一条命令可部署到多个 agent。预设现在是空的，所有部署都是直接部署。

规范：

1. **每个 agent 只走一条部署通道。** opencode 要二选一：一是不给 opencode 单独部署，靠兼容层读 Claude 那份；二是设 `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1`，让 Manager 的 opencode 目标成为唯一来源（`~/.agents/skills` 那一路仍在）。待 owner 选。
2. **Manager 管不到的第二份名单，每份写明从哪份数据推导、由哪条命令写、什么时候写。** 本机有两份。Hermes 的 `external_dirs` 已收成只放库外的根，不随部署变化，不需要推导。opencode 的 `permission.skill` 与部署不一致：放行 7 条，部署 52 条。要么让放行名单从部署推导，要么放开拒绝、由部署决定。待 owner 选。
3. **`~/.agents/skills` 是共享目录。** Codex、opencode、Hermes（经 `external_dirs`）以及 Manager 里的 cline、warp 都读它。往这里部署会同时影响几个 agent，不能把它当成某一个 agent 的目标。
4. **部署状态只认一个来源。** 用 CLI 输出的 `deployed_to`，或以只读方式打开库仓库里那份数据库。
5. **链接部署意味着改技能就是改库。** 任何 agent 经链接改技能，改的都是库里的文件。库保持上游原样，这类修改会在下次 `skills update` 时被覆盖。Hermes 的先例见第四节。

## 六、总量与取舍

本机现状：Codex 173 条（含插件 42）、Claude 模型可见 59 加插件 87。这远超一次会话能有效选择的量，Codex 还有字数目预算。

规范应写：

- 每个 agent 设一个上限（建议：模型可见条目不超过 40，按主题分层）；
- 超限时优先删「功能被插件覆盖」和「长期未用」的条目，不加例外。

## 七、验收

- 「部署完成」的判据是新会话里可见，不是当前会话。
- 核对 agent 实际可见，用 `codex debug prompt-input` 与 Claude 会话的技能目录，不看注册表。
- 插件供给以 `plugin.json` 的 `skills` 键为准（本机 `mattpocock-skills` 的 27 条只写在键里，默认扫描扫不到）。

### 本机已按规范调整（12-15）

`skills.external_dirs` 从 136 条减到 2 条（只留 `~/.agents/skills`、`~/.omh/skills`）。改前改后各跑一次 `hermes skills list`：目录从 203 行变成 198 行，减少的正是此前移除的 nano-pdf、petdex、plan、session-librarian 四条和一个空行，没有任何技能因为这次调整消失。备份在 `/tmp/sk-own44/hermes-before-ext-slim.yaml`。

`skill-stack-doctor` 里「Dashboard 跳过子目录链接」「每次部署后重写 external_dirs」两段已按源码改正（仓库提交见 main）。
