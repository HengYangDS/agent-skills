# Claude Code 与 Codex 的 Skill 发现、加载与重名规则

调研时间：2026-12-15 上午，本机实测 + 官方文档。只读，未改动任何配置。

测量环境：

| 项 | 值 | 来源 |
| --- | --- | --- |
| Claude Code | 2.1.347 | `claude --version` |
| Claude CLI 本体 | `/opt/homebrew/Caskroom/claude-code@latest/2.1.347/claude` | `readlink -f /opt/homebrew/bin/claude` |
| Codex CLI | 0.178.0-alpha.5 | `codex --version` |
| Codex CLI 本体 | `/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex` | `config.toml` 的 `CODEX_CLI_PATH` |
| 技能库 | `/Users/yheng/.skills-manager/external/library-0e7f75ac1f/skills/` | 两侧软链目标 |

---

## 一、事实

### 1.1 Claude Code：从哪里读技能

官方文档（https://code.claude.com/docs/en/skills）列出七个来源，原表如下（摘录原文）：

| 来源 | 位置 | 生效范围 |
| --- | --- | --- |
| Enterprise | 托管设置目录下的 `.claude/skills/<skill-name>/SKILL.md` | 组织部署的所有机器 |
| Personal | `~/.claude/skills/<skill-name>/SKILL.md` | 本机所有项目 |
| Project | `.claude/skills/<skill-name>/SKILL.md` | 本仓库的会话 |
| Nested | `<subdir>/.claude/skills/<skill-name>/SKILL.md` | 在 `<subdir>` 或其下启动的会话 |
| Additional directory | `--add-dir` 传入目录下的 `.claude/skills/` | 该会话 |
| Plugin | `<plugin>/skills/<skill-name>/SKILL.md` | 插件启用的地方，调用名为 `/plugin-name:skill-name` |
| claude.ai account | 该账号启用的技能 | Cowork、云会话、用该账号登录的终端会话 |

两条补充（同页原文）：

> Claude Code loads project skills from `.claude/skills/` in the directory where you start it and in every parent directory up to the repository root.

> Skills in a `.claude/skills/` directory below where you started don't load at startup. They load the first time Claude reads or edits a file in that subdirectory and stay available for the rest of the session.

会话启动时读的是磁盘上的这些目录，不递归扫子目录（除非是 Nested 那种由启动位置决定的情况）。

### 1.2 Claude Code：插件技能从哪来

来源 https://code.claude.com/docs/en/plugins/loading 与 `/plugins/components`。原文：

> **Every other marketplace plugin**: Claude Code copies the plugin into `cache/<marketplace>/<plugin>/<version>/` at install and loads that copy.

> Plugins load at session start from `installed_plugins.json` and the cache without using the network.

本机对应路径：`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`，清单在 `~/.claude/plugins/installed_plugins.json`（28 条），启用开关在 `~/.claude/settings.json` 的 `enabledPlugins`（28 条，其中 22 条开启）。插件内的 `skills/` 默认被扫描；`plugin.json` 的 `skills` 键可以追加目录而不是替换默认扫描。

`~/.claude/skills` 里带 `.claude-plugin/plugin.json` 的目录，会按 `origin = @skills-dir` 就地加载，不复制进缓存。

### 1.3 Claude Code：重名优先级

官方文档「How a skill gets its command name」一节，原文表：

> | Two of enterprise, personal, and project | Enterprise over personal, and personal over project. With `deploy` in both `~/.claude/skills/` and the project's `.claude/skills/`, `/deploy` runs the personal one |
> | A skill and a file in `.claude/commands/` | The skill |
> | A project-root skill and a nested skill | Both load. … |
> | A plugin skill and a skill at any of the locations above | Both load, because plugin skills are namespaced as `/plugin-name:skill-name` |

要点三条：

1. 企业 > 个人 > 项目，是**覆盖**关系，裸名 `/name` 只有一个赢家。注意方向：个人压过项目，与常见「越近越优先」相反。
2. 插件技能带 `plugin-name:` 前缀，**与本地技能不构成同名竞争**，两边都加载。
3. 技能与 `.claude/commands/` 下的同名文件冲突时，技能赢。

插件之间真正会互相顶替的是**插件清单名**，不是技能名。加载优先级（原文）：托管设置里的 `enabledPlugins` > `--plugin-dir` / `--plugin-url` / `CLAUDE_CODE_PLUGIN_DIRS` > 已安装市场插件 > skills 目录插件 > 从 claude.ai 同步的插件。

### 1.4 Claude Code：符号链接

原文：

> **Symlinked folders**: a `<skill-name>` entry in the enterprise, personal, or project location can be a symlink to a directory elsewhere on disk. Claude Code reads `SKILL.md` from the target and loads the skill once even if several locations point at the same target.

插件缓存内另有规则：插件自己目录内的链接保留为相对链接；指向同一市场内其他位置的链接被解引用并把内容复制进缓存；指向市场之外的链接被跳过（安全考虑）。

### 1.5 Claude Code：列表何时刷新

原文：

> Claude Code watches skill directories for file changes, except in bare mode.

> When you add, edit, or remove a skill under `~/.claude/skills/`, the project `.claude/skills/`, or a `.claude/skills/` inside an `--add-dir` directory, Claude Code picks up the change within the current session.

> If a new skill doesn't appear, run `/reload-skills`.

> After a rename or a `name:` edit, restart the session, unless the file is in a directory Claude Code watches for changes.

插件技能不同：

> After you add a component, run `/reload-plugins` in a running session or start a new one so Claude Code loads it.

变更日志佐证：2.1.0 加入技能热重载；2.1.152 加入 `/reload-skills`；2.1.98 让 `/reload-plugins` 能拾取插件技能。本机 2.1.347 已含这些。

**结论：改现有技能内容或新增目录项，当前会话即可生效；改 `name:`、改目录名、改插件成分，要新会话或对应 reload 命令。**

### 1.6 Codex：从哪里读技能

官方文档（https://developers.openai.com/codex/skills）原文：

> Codex reads skills from repository, user, admin, and system locations. For repositories, Codex scans `.agents/skills` in every directory from your current working directory up to the repository root.

> | `REPO` | `$CWD/.agents/skills` … `$REPO_ROOT/.agents/skills` |
> | `USER` | `$HOME/.agents/skills` |
> | `ADMIN` | `/etc/codex/skills` |
> | `SYSTEM` | Bundled with Codex by OpenAI. |

与 Claude 的差别两点：

- 项目级目录是 `.agents/skills`，不是 `.claude/skills`。本机 Codex 二进制里 `.claude/skills` 出现次数为 0，`.agents/skills` 出现 3 次。
- 官方文档只把 `$HOME/.agents/skills` 列为 USER。但本机 0.178.0-alpha.5 实测还读 `$CODEX_HOME/skills`（即 `~/.codex/skills`），见 1.7 的 roots。

### 1.7 Codex：实测的 skill roots

跑 `codex debug prompt-input "probe"`（官方注释称其「Validate profile loading without inference」，不调模型），输出里的 `<skills_instructions>` 块直接列出 roots：

| 记号 | 路径 | 含义 |
| --- | --- | --- |
| r0 | `/Users/yheng/.codex/skills` | CODEX_HOME 下的个人技能 |
| r1 | `/Users/yheng/.agents/skills` | 用户级 `.agents` 技能 |
| r2 | `/Users/yheng/.codex/skills/.system` | Codex 自带的 system 技能 |
| r3 | `…/plugins/cache/openai-api-curated/codex-security/31d70cc1/skills` | 插件 |
| r4 | `…/plugins/cache/openai-bundled` | 插件 |
| r5 | `…/plugins/cache/openai-primary-runtime` | 插件 |
| r6 | `…/openai-primary-runtime/spreadsheets/26.1213.12000/skills` | 插件 |
| r7 | `…/superpowers-marketplace/superpowers/7.1.0/skills` | 插件 |

system 技能是物化到磁盘的，不是只在二进制里：`~/.codex/skills/.system/.codex-system-skills.marker` 记录版本 `5690222ca4d3f0db`，二进制里有对应的 `create system skills dir` / `.codex-system-skills.marker` 字符串。

### 1.8 Codex：重名与命名空间

文档原文：

> If two skills share the same `name`, Codex doesn't merge them; both can appear in skill selectors.

这是与 Claude 最本质的差别：**Codex 没有覆盖，只有并存**。同名技能两条都会出现在选择器里，靠位置区分。

插件技能带前缀，实测条目写作 `codex-security:security-scan`、`superpowers:brainstorming`、`spreadsheets:Spreadsheets`，与本地裸名技能不竞争。

`skill-overrides` 侧的规则在配置参考（https://learn.chatgpt.com/docs/config-file/config-reference）里：

> Enable or disable skills by name or path. If several rules match a skill, the last one wins.

即 `[[skills.config]]` 的 `path` 匹配单个 `SKILL.md`，`name` 匹配所有该名技能，多条命中时最后一条生效。二进制里对应 `ignoring skills.config entry without a path or name selector`、`ignoring skills.config entry with both path and name selectors`。

### 1.9 Codex：符号链接

文档原文：

> Codex supports symlinked skill folders and follows the symlink target when scanning these locations.

本机 122 条 r0 技能中，绝大多数是真软链（`.codex/skills` 下软链 125 条、实体目录 1 个 `.system`），全部正常出现在目录里。

### 1.10 Codex：刷新时机

文档原文：

> Codex detects skill changes automatically. If an update doesn't appear, restart Codex.

配置类改动（`[[skills.config]]`、`[skills.bundled]`、`[features] omit_skill_descriptions`）要求重启：

> Restart Codex after changing the configuration.

**结论：内容与新增技能自动检测，最坏重启；配置项改动一律重启。**

### 1.11 Codex：两个容易被忽略的开关

- **描述不再默认进模型目录**（0.176.0 起）：初始列表只放 name 和 location。原文：「The default list includes only names and locations.」要恢复描述，设 `[features] omit_skill_descriptions = false` 并重启。
- **目录预算**：默认用模型上下文的 2%，未知上下文窗口时 8000 字符；`skills.max_context_tokens` 可调，上限 10000。超限先砍描述，再砍技能并告警。

对本机意味着：Codex 侧靠 `description` 触发的隐式调用被削弱，靠**技能名本身**表达任务。

---

## 二、本机现状

统计口径：「可见」= 出现在模型目录里；「可调用」= 目录存在且能 `/name` 触发。两者在 Claude 侧不等，因为有 `disable-model-invocation: true`。

### 2.1 Claude Code

| 项 | 数量 | 说明 |
| --- | --- | --- |
| `~/.claude/skills` 条目 | 66 | 64 条软链 + 2 个实体目录（`hindsight-coding-agent`、`hindsight-coding-agent-setup`） |
| 其中不进模型目录 | 7 | frontmatter 写了 `disable-model-invocation: true`，如 `i-have-adhd`、`grill-me`、`pick-ui-library`、`show-me`、`review-animations` |
| 模型可见的个人技能 | 59 | 66 − 7 |
| 启用的插件 | 22 | `settings.json` 的 `enabledPlugins` 中值为 true |
| 插件提供的技能 | 87 | 22 个插件中 16 个带技能；`mattpocock-skills` 27 条最多，`superpowers` 15 条 |
| 插件技能的重名 | 0 | 全部带 `plugin:` 前缀，与裸名不冲突 |
| 个人技能重名 | 0 | 目录名即技能名，天然唯一 |

来源库链接：66 条里 64 条指向 `/Users/yheng/.skills-manager/external/library-0e7f75ac1f/skills/`，另 3 条指向 `../../.agents/skills/`（`orca-cli`、`orca-computer-use`、`orchestration`，其中 `orca-computer-use` 与上面的库链不重复计数，实际是 64 = 61 库链 + 3 agents 链，按 `readlink` 统计）。

未计入上表：CLI 自带（bundled）技能与 claude.ai 同步技能。两者不在磁盘目录里可数，本会话目录中可见的裸名项约 11 条（`init`、`security-review`、`simplify`、`loop`、`claude-api`、`run`、`update-config` 等），未逐条核实来源。

### 2.2 Codex

| root | 数量 | 说明 |
| --- | --- | --- |
| r0 `~/.codex/skills` | 122 | 个人技能，绝大多数是软链 |
| r1 `~/.agents/skills` | 5 | `hindsight-coding-agent`、`hindsight-coding-agent-setup`、`orca-cli`、`orca-computer-use`、`orchestration` |
| r2 `.system` | 4 | `imagegen`、`openai-docs`、`skill-creator`、`skill-installer` |
| r3–r7 插件 | 42 | `codex-security` 20、`superpowers` 15、`pdf`/`documents`/`presentations`/`template-creator` 各 1、`spreadsheets` 2、`visualize` 1 |
| **合计** | **173** | |

重名检查：非插件条目按名字去重后**无重复**；跨 root 也无同名（r0 与 r1 的六个人类可读名字互不重叠）。插件条目全带前缀，同样不冲突。

一处观察：`~/.agents/skills/computer-use` 是指向同目录 `orca-computer-use` 的相对软链，但**没有**出现在 Codex 的 173 条目录里，只有 `orca-computer-use` 出现。原因未查清，见「未证实」。

### 2.3 两边覆盖差异

| 技能 | Codex 能看到 | Claude 能看到 | 原因 |
| --- | --- | --- | --- |
| 库内 61 条（两侧都有链接） | 是 | 是 | 两边各自 `skills` 目录都有软链 |
| `hindsight-coding-agent` 等 5 条 | 是（r1） | 是（`~/.claude/skills` 有实体目录或链） | 各自登记 |
| 只放 `~/.agents/skills` 的新技能 | 是 | **否** | Claude 不读 `~/.agents/skills` |
| 只放 `~/.claude/skills` 的新技能 | **否** | 是 | Codex 二进制无 `.claude/skills` 引用 |
| Codex 多出的 ~56 条 | 是 | 否 | 两侧预设不同，Codex 侧部署更宽 |

---

## 三、证据

执行的只读命令与关键输出：

1. `/bin/ls -la ~/.claude/skills` → 64 条软链，指向 `.skills-manager` 与 `../../.agents/skills`。
2. `python3` 遍历 `~/.claude/skills`，按 `SKILL.md` 存在性计数 → 有效 66，无失效条目。
3. 读 `~/.claude/plugins/installed_plugins.json` → 28 个插件，键形如 `plugin-dev@claude-plugins-official`，带 `installPath`。
4. 读 `~/.claude/settings.json` 的 `enabledPlugins` → 22 开 6 关；`skillListingBudgetFraction = 0.04`；无 `skillOverrides`。
5. 按 `plugin.json` 的 `skills` 键与默认 `skills/` 扫描统计插件技能 → 87 条。`mattpocock-skills` 用 `skills` 键列了 27 个相对路径，若只扫默认目录会漏掉，这是口径修正点。
6. `codex debug prompt-input "probe"` → 105,937 字节 JSON，`<skills_instructions>` 块给出 8 个 roots、173 条技能。
7. `codex --version` → `codex-cli 0.178.0-alpha.5`；`claude --version` → `2.1.347`。
8. `grep -a -o -c` 扫二进制：Codex 侧 `.claude/skills` 0 次、`.agents/skills` 3 次；Claude 侧 `.agents/skills` 1 次、`reload-skills` 2 次、`reload-plugins` 40 次、`.claude/skills` 28 次。
9. 取 Claude 二进制中 `.agents/skills` 那一处的上下文 → 出现在「从 Cursor 等其他 agent 导入配置」的字符串附近（`~/.cursor/skills`、`.cursor/commands`、`Not yet auto-imported; append it to ~/.claude/CLAUDE.md`），是导入器字符串，不是加载路径。
10. `~/.codex/skills/.system/.codex-system-skills.marker` → `5690222ca4d3f0db`，与二进制中的 marker 字符串对应。
11. 读 `~/.codex/config.toml` 第 233–340 行 → 4 个 marketplace、22 条 `[plugins.*] enabled` 开关。
12. 读 `~/.codex/plugins/cache` → 7 个 marketplace 目录；`find -maxdepth 5 -type d -name skills` → 31 个 skills 目录，`SKILL.md` 224 个（含未启用插件）。

---

## 四、未证实

1. **同一个名字同时出现在 `~/.codex/skills` 与 `~/.agents/skills` 时，Codex 显示一条还是两条。** 文档说同名不合并、都出现；本机两侧目前没有同名，无法验证。要证实：建一个同名目录再跑 `debug prompt-input`。
2. **`~/.agents/skills/computer-use` 这条相对软链为什么没进目录。** 可能是按真实路径去重，也可能是相对链接解析问题。要证实：换一条绝对路径的同目标链接，看是否出现。
3. **Claude 的文件监视器是否跟踪软链指向的目标目录。** 文档只说监视技能目录。若只监视 `~/.claude/skills` 这一层，则库内改 `SKILL.md` 内容能否即时生效，取决于监视实现。要证实：改库内一个文件，看当前会话是否即刻可见。
4. **Claude 插件缓存目录是否在监视列表内。** 文档未明说，只说插件改动要 `/reload-plugins` 或新会话。
5. **Claude 是否有未公开的 settings 键按路径追加技能目录。** 已核对 `settings-reference` 与 skills 页，均无。不能排除未文档化的键。
6. **CLI 自带（bundled）技能的确切条数与名单。** 不在磁盘，未从二进制逐条核实。
7. **Codex 是否读 `.claude/skills`**（某些版本可能兼容）。本机二进制 0 次引用，且文档只写 `.agents/skills`；对当前版本可视为否，不保证跨版本。
8. **Codex `[skills.bundled] enabled = false` 与 `[[skills.config]]` 的交互。** 只读到各自定义，未做组合实验。

---

## 五、对同步规范的启示

按重要性排序，每条都指向一条可执行的做法。

1. **一个技能只能有一个真实来源，分发只做链接。** 两边都跟随软链（Claude 文档明确、Codex 文档明确，本机 64 + 122 条链接全部生效）。所以库是唯一真源，agent 目录只放链接。这同时满足 SSOT：不要在 `~/.claude/skills` 和 `~/.codex/skills` 各放一份副本。

2. **`~/.agents/skills` 不能当作「两边通吃」的位置。** Claude 不读它，Codex 读。规范里若写「部署到 `~/.agents/skills` 即对两个 agent 生效」，是错的。正确做法：库 → `~/.claude/skills` 一条链、`~/.codex/skills` 一条链。这解释了本机为什么 `orca-cli` 三件套在 `~/.claude/skills` 里另有一条指向 `../../.agents/skills/` 的链。

3. **同名策略两边不同，规范必须自己保证唯一，不能依赖任何一边的覆盖规则。** Claude 是覆盖（企业 > 个人 > 项目，个人压项目），Codex 是并存（同名都出现）。同一个同名冲突，在 Claude 里一个赢、在 Codex 里两个并存，验收结果不可能一致。所以库内技能名全局唯一是硬约束；重名应在库这一层拦住，而不是交给 agent。

4. **项目级路径不同，规范要分开写。** Claude 用 `.claude/skills/`（沿父目录上溯到仓库根，子目录按需懒加载）；Codex 用 `.agents/skills/`（从 CWD 上溯到仓库根）。同一个仓库要两边都能用，得放两份链接，或者一份真实内容加两条链。

5. **部署后的验收分两类，不能混。** 内容改动与新增目录项：Claude 当前会话即生效（必要时 `/reload-skills`），Codex 自动检测、最坏重启。结构性改动（改 `name:`、改目录名、增删插件）：Claude 要新会话或 `/reload-plugins`，Codex 要重启。**「部署完成」的判据应是新会话里可见，而不是当前会话里可见。**

6. **插件技能与库技能是两条通道，不要互相冒充。** 两边插件技能都带 `plugin-name:` 前缀，永远不与裸名竞争。库技能应始终以「本地技能」身份分发进 `skills` 目录，不要包装成插件——一旦成插件，调用名、刷新方式、优先级全都变。

7. **`disable-model-invocation: true` 在两边语义不等价。** Claude 有这个 frontmatter，效果是「不进模型目录、仍可 `/name` 调用」；本机 66 条里有 7 条属于这一类，所以「目录里有 66 条、模型看得见 59 条」是正常状态，不是故障。Codex 没有这个键，靠 `agents/openai.yaml` 的 `allow_implicit_invocation: false` 实现相近效果。同步时要显式映射这两个开关，不能假定复制过去行为一样。

8. **Codex 0.176 起默认不把 description 放进初始列表。** 技能名必须自己说清任务（文档举例：把 `release` 改成 `write-release-notes`）。库内命名规范应要求名字可独立表意，否则 Codex 侧隐式触发会明显变弱，而 Claude 侧看不出来。

9. **供给充足时优先删，不加。** 本机 Codex 173 条、Claude 可见 59 + 87 条，已远超一次会话能有效选择的量；Codex 还有 2% / 8000 字符的目录预算，超限会静默砍到只剩警告。同步规范应包含「总量上限」与「超限时的取舍规则」，而不是只讲怎么加。

10. **验收要看真实目录，不看注册表。** 本机已出现「`mattpocock-skills` 的 27 条技能只在 `plugin.json` 的 `skills` 键里声明、默认 `skills/` 扫描扫不到」的情况。核对插件供给必须以 manifest 为准；核对 agent 实际可见必须以 `codex debug prompt-input` 与 Claude 会话目录为准。三者不一致时，以 agent 实际输出为准。
