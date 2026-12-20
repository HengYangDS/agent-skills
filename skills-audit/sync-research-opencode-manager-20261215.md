# opencode 与 Skills Manager 的技能同步：调研记录（2026-12-15）

范围与方法：全程只读。opencode 2.5.1 来自 Homebrew（`/opt/homebrew/Cellar/opencode/2.5.1/bin/opencode`），是 Bun 打包的单文件，我读的是二进制里内嵌的 JS 源码字符串，并对照了它的运行日志。Skills Manager 1.44.0 读的是 `~/.local/bin/skills-manager-cli` 与 `/Applications/skills-manager.app`。Hermes 读的是 `~/.hermes/hermes-agent` 的源码。读取时间为 2026-12-15 10:20 至 10:55（北京时间）。本会话没有写任何文件；Manager 的命令只跑了 `--help`、`list`、`status`、`current`，以及带 `--dry-run` 的部署与同步。

## 1. opencode 怎样发现 Skill

### 事实

1. 技能来源分四类。依据：二进制内 `opencode.config.skill`、`opencode.config.compatibility` 两个插件和 `ConfigDiscovery.discover` 的代码。
   - 每个配置目录下的 `skill/` 与 `skills/` 两个子目录。配置目录包括全局 `~/.config/opencode`、受管的系统目录，以及从当前目录向上逐级找到的每个 `.opencode/`。
   - 配置项 `skills`：可以是数组，也可以是 `{ paths: [...], urls: [...] }`。`~/` 展开为主目录，相对路径相对于当前目录，http(s) 地址会被拉取。
   - 兼容层：`~/.claude/skills`、`~/.agents/skills`，以及向上逐级找到的项目内 `.claude/skills`、`.agents/skills`。设环境变量 `OPENCODE_DISABLE_CLAUDE_CODE` 或 `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS` 可以关掉 `.claude` 这一路（CHANGELOG 第 2227 行，PR #55774）。
   - MCP 服务器提供的技能、内置技能（如 `skill://browser/SKILL.md`）和 OpenCode Console 下发的技能。这三种不在本机目录里，同步规范管不到，也不必管。
2. 扫描规则（`SkillScan.scan`）：广度优先，最深 6 层；跳过名字以 `.` 开头的项和忽略目录。某个目录里有 `SKILL.md`，就记为一个技能，不再往下走。只有在来源根目录这一层，散放的 `*.md` 也算技能。
3. 符号链接会被跟随：扫描时对符号链接做 `stat`，按目标的类型处理。如果链接目标在来源根目录之外，就对目标的真实路径另挂文件监视。
4. 技能 id 取 `SKILL.md` 所在目录的名字（根目录散放的 `.md` 取文件名），不取 frontmatter 里的 `name`。`name` 只作显示名，缺省时等于 id。
5. 重名时，后加入的覆盖先加入的：
   - `config.skill` 插件内部用以 id 为键的 Map。先排所有目录来源（全局在前、项目在后，项目又由外向内），再排配置项 `skills` 列出的路径。所以项目级覆盖全局，配置项 `skills` 覆盖目录扫描。
   - 兼容插件内部先 `.claude` 后 `.agents`，所以 `.agents/skills` 覆盖 `.claude/skills`；同一类里项目级覆盖全局。
   - 技能注册表的 `add` 同样以 id 为键覆盖。两个插件谁后执行，我没有找到注册顺序，列在「未证实」。
6. 刷新时机：
   - 各来源根目录挂 fs-events 目录监视；任一变化都触发重扫和 `skill.reload()`。
   - 配置更新（`config.updated` 事件）时重算来源；`opencode reload` 可以手动重载。
   - 会话进行中可用技能变了，模型会收到一段提示，说可用技能已变化、新列表取代旧列表（二进制内字符串）。
   - CHANGELOG 第 619、1665、1688 行写明：只在技能自身的来源变化时才重载。
7. 除了目录，还有一份权限名单：`opencode.json` 的 `permission.skill`。本机现为 `"*": "deny"`，只放行 7 个技能：customize-opencode、agent-reach、archify、codebase-design、domain-modeling、find-skills、grill-me。`opencode debug config` 也把它们解析成了 8 条规则（1 条全拒、7 条放行）。

### 证据

- `~/.local/share/opencode/log/opencode.log` 记录了 7 次运行（12-14 17:10 至 12-15 08:47）。每次都监视 `~/.claude/skills`、`~/.agents/skills`、`~/.config/opencode/skill` 和 `~/.config/opencode/skills`，其中 6 次还监视 `~/.opencode/skill` 和 `~/.opencode/skills`。
- `~/.opencode` 在主目录下，所以从主目录下任何位置启动 opencode，它都会被当成项目级的 `.opencode` 找到。少了它的那一次，我推断是从主目录之外启动的。
- 同一份日志里，对库内真实路径 `~/.skills-manager/external/library-0e7f75ac1f/skills/<名>/SKILL.md` 共挂了 565 次文件监视，全部在根目录下一层。这说明用符号链接部署的技能确实被扫到了。
- 现状：`~/.config/opencode/skills` 有 52 项，`~/.claude/skills` 有 66 项，`~/.agents/skills` 有 6 项，opencode 三处都读。放行名单里的 archify 只在 `~/.claude/skills`，不在 opencode 自己的目录里。customize-opencode 三处都没有，我推断是内置技能。

## 2. Skills Manager 1.44.0 自带的同步能力

### 事实

1. 生效的数据库在库仓库里：`~/.skills-manager/external/library-0e7f75ac1f/skills-manager.db`，`~/Library/Application Support/skills-manager/repo-config.json` 的 `repo_path` 指向这个仓库。`~/.skills-manager/skills-manager.db` 是一份空库，`skills` 和 `skill_targets` 都是 0 行，主文件 9 月 27 日之后没有改过。查错这份库，会得出错误的结论。
2. 核心表的关系（只读 `.schema` 和计数）：
   - `skills`：库里的技能，264 行；`central_path` 是技能在库里的真实目录。
   - `skill_targets`：实际部署，约束为 `UNIQUE(skill_id, tool)`，每行是一个「技能 × agent」组合，记有 `target_path`、`mode`、`source_hash`。现有 372 行：hermes 134、codex 125、claude_code 61、opencode 52，全部是 `symlink`。
   - 预设在库里叫 scenario，相关的表有四张：`scenarios` 是预设本身，`scenario_skills` 是成员，`scenario_skill_tools` 记某预设里某技能对某 agent 的单独开关，`active_scenario` 记当前预设。现在只有一个预设 default，成员表都是空的。也就是说，眼下所有部署都是直接部署，不经过预设。
3. 各命令的实际含义（依据 `--help` 和带 `--dry-run` 的实跑）：
   - `skills deploy --agent A --agent B <技能…>`：`--agent` 可以重复，一条命令部署到多个 agent。dry-run 返回 agents 为 [claude_code, opencode]，pair_count 为 2。
   - `presets deploy <预设> [--agent …]`：把预设成员叠加部署出去，不撤掉其他预设的部署。`presets undeploy` 只撤部署，不改成员。`presets apply` 是旧的独占切换。
   - `skills sync [--preset P] [--tool T]`：把预设（缺省为当前预设）同步到指定 agent（缺省为所有已启用的 agent）。传一个不存在的键，比如 `--tool nope`，也返回 ok，不报错。
   - `skills install … --sync` 或 `--sync-preset <预设>`：安装、加入预设、按预设同步到各 agent，三步合成一步。
4. 自定义 agent：`agents add-custom <键> --path <技能目录> [--project-path <项目内相对目录>] [--name <显示名>]`，登记在 `settings` 表 `custom_tools` 这一行的 JSON 里，现有 jetbrains_codex、muse_code 两个。在 Manager 看来，一个 agent 就是一个放技能的目录，此外别无属性。自定义 agent 和内置 agent 一样，参与 deploy、sync 和预设。Hermes 是内置的，键为 `hermes`，目录为 `~/.hermes/skills`。
5. 没有部署后钩子：CLI 和桌面程序里都找不到 `external_dirs` 这个词，也找不到 post-deploy、on-deploy 一类的钩子字样；仅有的 hooks 字样来自内嵌 libgit2 的 git 仓库模板。`settings` 表的 11 个键里也没有钩子配置。
6. 外部能读到的事件来源只有 `audit_log` 表。它逐条记录每个动作（deploy、undeploy、update、remove、install、sync 等），共 5814 行，`ts` 是 Unix 秒。注意其中的 `sync` 指库仓库的 git 同步（detail 形如 `committed=… pushed=…`），不是向 agent 同步。

### 证据

- `agents list` 列出 56 个 agent，每个只有 `skills_dir` 和 `project_relative_skills_dir` 两个路径字段，没有配置文件或清单一类的字段。
- `presets list`：default 处于活跃状态，skill_count 为 0。
- `skills status accessibility-audit` 列出它在每个 agent 上是否已部署及 target_path；`skills list --json` 返回 264 项，每项带 `deployed_to`。

## 3. Hermes 的 `external_dirs`：Manager 能否原生对齐

### 事实

1. Hermes 的查找顺序（`agent/skill_utils.py` 的 `get_skill_search_roots`）：先查受信任的项目目录，再查本地 `~/.hermes/skills`，再查 `create_dir`，最后查 `external_dirs`。排在前面的层级优先。
2. Hermes 用 `os.walk(followlinks=True)` 遍历目录，并防止循环链接。所以 Manager 放进 `~/.hermes/skills` 的符号链接，包括 `creative/creative-ideation` 这种带分类的子目录，不需要 `external_dirs` 也能被发现。
3. `external_dirs` 的每一项展开后都会调用 `.resolve()`，符号链接被解析成真实路径。只有「等于本地根目录本身」的项会被跳过；不存在的目录静默跳过。
4. `external_dirs` 还有一个作用，就是声明归属。`is_external_skill_path` 先把技能路径解析成真实路径，再看它是否落在某个外部根目录之下；落在之下的技能，对 curator（Hermes 的后台技能整理器）只读。curator 自动整理的范围只有两种：标了 `created_by: agent` 的技能，以及开了 `prune_builtins` 时的内置技能（`tools/skill_usage.py` 第 237–241 行、第 279–345 行）。
5. 同名冲突的处理与 opencode 不同：同一层级里出现同名而内容不同的技能时，Hermes 判为有歧义，两个都不加载（`tools/skills_tool.py` 第 699 行附近），而不是让后来者覆盖。
6. 本次读取期间，这个配置文件被改过。我第一次读 `~/.hermes/config.yaml`（约 10:30）时，`skills.external_dirs` 有 136 项：`~/.agents/skills`、`~/.omh/skills`，外加 134 条 `skills/<路径>`。这 134 条与 Manager 记录的 hermes `target_path`（相对 `~/.hermes`）完全相同，并按字母排序。10:41 这个文件被改写（不是本会话改的），10:53 重读时只剩前两项。

### 判断（推理）

- Manager 不能原生写这份清单。它的 agent 模型里没有配置文件这一项，二进制里也没有 `external_dirs`（第 2 节事实 4、5）。这一点我几乎肯定。
- 就发现技能而言，Hermes 不需要逐项清单（本节事实 2）。逐项清单多出来的作用只有一个：让 Manager 部署的技能对 curator 只读。可 curator 本来就只自动整理 `created_by: agent` 的技能（本节事实 4）。我判断，去掉逐项清单后，Manager 部署的技能很可能仍不会被 curator 自动归档；这个判断只依据代码，没有实跑验证。
- 不能改成只写一条库根目录。库根目录解析后，库里 264 项会全部被 Hermes 发现，部署时的选择就失效了。

### 最小的自建做法（如果仍要逐项只读保护）

- 做一条命令，只读推导，幂等写回：
  1. 从 `skills-manager-cli skills list --json` 取出 `deployed_to` 含 `hermes` 的技能，算出它们相对 `~/.hermes` 的 target_path 集合。如果直接读库，读库仓库里那一份，并以只读方式打开。
  2. 保留清单里不归 Manager 管的项，即 `~/.agents/skills` 和 `~/.omh/skills`。
  3. 排序后与现值比较，不同才写。
- 写入走 Hermes 自己的 `hermes config set skills.external_dirs …`，不直接改 YAML。这个文件里另有 aigw 管理的键（见 `config.yaml.aigw-owned-keys.json`），旁边还有多份备份。`config set` 能否接收列表值，我没有验证。
- 何时运行：Manager 没有钩子，只有三种选择。一是在调用 Manager deploy、undeploy 的同一条包装命令里，紧接着运行它；二是比对 `audit_log` 的最大 `ts`，发现新动作再运行；三是只作检查项，报差异、不写。
- 会不会和 Manager 的数据库冲突：它只读不写库，所以不冲突。用 sqlite 直接打开一个正在被写的库，可能读到写了一半的状态，所以优先用 CLI 的 JSON 输出。它写的是 Hermes 的文件，和 Manager 之间没有写冲突；但和同样改 `config.yaml` 的其他写入者会争用，比如 aigw、`hermes config`、手工编辑（10:41 那次改写就是一例）。所以读、改、写要一次做完，写之前先比对。

## 未证实

- opencode 的 `config.skill` 与 `compatibility` 两个插件谁后注册。这决定了同名而内容不同时，`~/.config/opencode/skills` 与 `~/.claude/skills`、`~/.agents/skills` 谁胜出。证明办法：在临时 HOME 里放两个同名不同内容的技能，再用 `opencode debug` 或 API `GET /api/skill` 查看。
- `permission.skill` 设为 deny 的技能，是对模型完全隐藏，还是只在调用时拒绝。
- 去掉逐项 `external_dirs` 之后，curator 是否真的不动 Manager 部署的技能（目前只读了代码）。
- `hermes config set` 能否写入列表值。
- 10:41 改写 `~/.hermes/config.yaml` 的是谁。

## 对同步规范的启示

1. 部署状态只认一个来源：库仓库里那份 `skills-manager.db` 的 `skill_targets`，或 CLI 输出的 `deployed_to`。规范要写明读哪份库；`~/.skills-manager/skills-manager.db` 是空库。
2. 一个 agent 实际看得见的技能，不等于 Manager 给它部署的技能。
   - opencode 还读 `~/.claude/skills` 和 `~/.agents/skills`，所以部署给 claude_code 的技能，opencode 也看得见。规范要二选一：要么不单独给 opencode 部署，靠兼容层；要么给 opencode 设 `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1`，让 Manager 的 opencode 目标成为唯一来源（但 `~/.agents/skills` 那一路仍在）。
   - `~/.agents/skills` 在 Manager 里同时是 cline 和 warp 的目录，又被 Hermes 的 `external_dirs` 和 opencode 读取。往这个目录部署，会同时影响这几个 agent。
3. 有些 agent 在技能目录之外还有第二份名单，Manager 管不到：opencode 的 `permission.skill` 放行名单、Hermes 的 `external_dirs`（以及 `skills.disabled`）。规范要为每份名单写明三件事：从哪份数据推导、由哪条命令写、什么时候写。不能靠人记。
4. 一次部署到多个 agent，用 `skills deploy --agent A --agent B` 或 `presets deploy`。预设现在是空的；如果规范以预设为单位，要先把成员写进预设。
5. 两个 agent 都按目录名认技能，处理同名的方式却不同：opencode 静默覆盖，Hermes 同层歧义时两个都不加载。规范应要求库里的目录名唯一，部署到任何 agent 时都不改名。
