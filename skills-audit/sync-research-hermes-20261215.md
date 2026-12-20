# Hermes 技能发现、重名与刷新（只读调研）

调研对象：Hermes v1.0.3，git 检出 `/Users/yheng/.hermes/hermes-agent`，HEAD `0d1146454c1f98757ec420f14ab480c29dc8367e`，tag `v1.0.3`，提交时间 2026-12-12 11:15。

可执行链：`~/.local/bin/hermes` → `~/.hermes/hermes-agent/.hermes/bin/hermes` → `~/.hermes/tools/python-3.14.9+20261021-darwin-arm64`，`sys.path` 指向该检出。**没有** `~/Library/Application Support/uv/tools/hermes-agent` 这条安装路径，本机 Hermes 是 git 检出加自带解释器。

方法：读源码，加进程内只读探测（`hermes_bootstrap` + `agent.skill_utils` / `tools.skills_tool`）。全程未改配置、未改任何文件、未起服务、未调用模型。

## 事实（附来源）

### 一、技能从哪里被发现

**唯一的搜索根顺序**由 `get_skill_search_roots()` 给出，四层，数字越小越优先：

| 层 | 常量 | 目录 | 来源 |
| --- | --- | --- | --- |
| 0 | `TIER_PROJECT` | 受信任仓库里的 `<root>/.hermes/skills`、`<root>/.agents/skills` | agent/skill_utils.py:374-385, 472-478 |
| 1 | `TIER_LOCAL` | `get_hermes_home()/skills`，即 `~/.hermes/skills` | hermes_constants.py:1609-1611 |
| 2 | `TIER_CREATE_DIR` | `skills.create_dir` | skill_utils.py:331-348 |
| 3 | `TIER_EXTERNAL` | `skills.external_dirs` 的每一项 | skill_utils.py:301-328 |

原文注释即规范：「Cross-directory precedence, lowest tier wins: trusted project > local profile > skills.create_dir > skills.external_dirs」（skill_utils.py:363-366），官方文档同义（apps/docs/content/en/user-guide/features/skills.md:427）。

**`external_dirs` 的解析**（skill_utils.py:301-328）：

1. 每一项先 `os.path.expanduser`、`os.path.expandvars`（skill_utils.py:227-229）；
2. 相对路径锚在 HERMES_HOME，所以 `skills/<名字>` 指 `~/.hermes/skills/<名字>`，**不是**相对当前工作目录（skill_utils.py:232-235）；
3. 然后 `.resolve()`，**把符号链接解成真实路径**；
4. 解析结果等于 local 根的跳过，重复的去掉，`is_dir()` 为假的静默跳过（只写 debug 日志）。

第 3 步决定了本机的关键现象，见第五节。

**扫描器只有一套**：`iter_skill_index_files(root, "SKILL.md")`，`os.walk(..., followlinks=True)`，带"符号链接环、向上链、互为祖先"剪枝（skill_utils.py:873-903）。它是技能索引、清单、斜杠命令、编辑器共用的那一个。

**内置（builtin）不是独立的一层**。`sync_skills()` 把安装树 `skills/` 里的技能**复制**进 `~/.hermes/skills/`，并把 `名字:内容哈希` 写进 `~/.hermes/skills/.bundled_manifest`（tools/skills_sync.py:173-187, 396-453）。发现阶段它们就是普通的 local 层目录；`hermes skills list` 的 "builtin" 标签只是拿 manifest 打上去的出处标记（hermes_cli/skills_hub.py:1044, 1055-1062）。本机 manifest 59 行。

**读者只有一个**。CLI（`hermes skills list`）、Dashboard 的 `GET /api/skills`、斜杠命令表、系统提示词技能索引，全部走 `_skill_catalog()`：

- `_skill_catalog()` / `find_all_skills()`：tools/skills_tool.py:328-406；
- Dashboard：hermes_cli/web_routers/skills.py:366-378 直接 `from tools.skills_tool import find_all_skills`；
- 斜杠命令：agent/skill_commands.py:460-511 逐个 `_skill_catalog()` 取 `status=="unique"`；
- 系统提示词：agent/prompt_builder.py:1380-1447，对 `extra_roots` 用同一个 `iter_skill_index_files`，再交给同一个 `resolve_skill_catalog`。

### 二、重名时谁赢

**跨层**：最低层赢，输的一侧标 `shadowed`，不出现在任何清单里，名字也调不到，并记一次警告（skill_utils.py:434-469）。注释写明三种表面共用同一拒绝措辞：skill_view、preload、cron。

**同一层**：判据是"是不是同一个技能"，不是"谁更浅"。同一真实路径（符号链接视图）或字节完全相同 → 取最浅；任何别的同名 → `ambiguous`，拒绝猜，改以"精确相对路径"当名字列出（如 `a/one`），裸名加载报 `Ambiguous skill name …`（skill_utils.py:394-424, 447-468）。

**别名是全层共享的**。一个技能有三个别名：frontmatter `name`、目录名、相对根的路径。若低层技能已占用了某个别名，高层那一行连"退回路径名"这条路也会被堵死，`load_name` 为 `None`，彻底不可加载（skill_utils.py:447-468）。本机就有一例，见第五节。

**builtin 与 local 之间没有优先级**：它们同层。真正让它们不撞的是播种逻辑：`sync_skills()` 发现某内置技能的名字已由 `external_dirs` 提供时，就不播种，并删掉字节相同的旧副本（tools/skills_sync.py:103-113, 298-308, 415-430）。

**结论**：`~/.hermes/skills/<名字>`（local 层）永远赢 `external_dirs` 里指向同一技能的那一项。external_dirs 只对 local 层没有的技能起作用。

### 三、改完 external_dirs 何时生效

四道缓存，各自的失效条件不同：

| 缓存 | 键 | 何时失效 | 来源 |
| --- | --- | --- | --- |
| 配置解析 | config 路径 + 文件版本（mtime 主导，含同刻同长重写的摘要） | 文件一变，下次读即换 | hermes_cli/config_effective.py:221-240；config_backend.py:470-483 |
| `_EXTERNAL_DIRS_CACHE` | (config 路径, config 版本) | 配置一变即换；`/reload-skills` **不清**它；清理函数自己写明是测试钩子 | agent/skill_utils.py:284-330 |
| `_SKILLS_CACHE`（编目） | 每个根的路径 + 根下目录树签名（SKILL.md 的 mtime/size/inode/ctime + 子目录名，深度 6）+ disabled 集合 + platform | 签名不匹配即刻重扫；否则 TTL 30 秒 | tools/skills_tool.py:37-45, 145-185, 335-344 |
| 斜杠命令表 | 同一份签名，按 (platform, home, project) 分槽 | 每次查询先算签名，变了就重扫 | agent/skill_commands.py:638-677 |

因为**根的清单本身就在签名里**，增删一条 external_dirs 会立刻让签名失配，当场重扫，不必等 30 秒 TTL，也不必 `/reload-skills`。源码注释把这条写死了：「A skill installed or removed from another terminal moves the dir signature: rescan, so the long-lived gateway's palette and dispatch see it without /reload skills (CFG-8)」（skill_commands.py:670-672）。

长驻进程（Dashboard、Desktop、gateway）另有一个变更监视：`skills.changed` 每 5 秒探一次签名，空闲时退避到 30 秒，探针耗时也会退避，变了就广播，客户端重取 `commands.catalog`（tui_gateway/change_watcher.py:905-935, 864-871）。

`/reload-skills` 是强制重扫，不是必要条件：`reload_skills()` 清空所有 profile/platform 槽、调 `clear_skills_cache()`、清插件投影，再重扫，并**刻意不清**系统提示词技能缓存，理由是技能按名调用，不欠一次缓存重置（agent/skill_commands.py:827-865）。Desktop 侧同一个后端 RPC 叫 `skills.reload`（tui_gateway/methods_tools.py:1446-1452）。

**系统提示词里的技能索引例外**：它带技能文件签名做键，但只在会话开始时构建，会话中途不重建（缓存前缀不能动）。新技能要新会话才进索引，这一点 `/reload-skills` 也不改（prompt_builder.py:1390-1411；skill_commands.py:829-833）。

### 四、external_dirs 能不能自动生成

**不能。**

- 配置项本身没有通配：`_config_str_list()` 接受字符串或列表，逐条 strip，`_expand_path()` 只做 `~` 与 `${VAR}` 展开，没有 glob（skill_utils.py:292-298, 227-229）。`skills:` 的完整键表里也没有同步、扫描目录一类的开关（hermes_cli/config_defaults.py:1396-1425）。
- `hermes skills` 没有任何子命令会写 `external_dirs`。动作表原文：browse、search、install、inspect、list、list-modified、diff、check、update、audit、uninstall、reset、opt-out、opt-in、repair-official、publish、snapshot、tap（skills_hub.py:1623-1662）；另外 `config`、`trust`、`untrust` 三个在 main_agent_cmds.py:181-192，其中 `config` 只改 `skills.disabled`（skills_config.py:43-53），`trust`/`untrust` 只改 `skills.trusted_project_dirs`。
- `sync_skills()` 只往 `~/.hermes/skills` 复制内置技能，从不写配置；而且它是**反向读取** external_dirs 的：外部已提供的名字不播种、字节相同的旧本地副本会被删（skills_sync.py:103-113, 298-308, 415-430）。它在安装、`hermes update`、`hermes skills install`、TUI 启动等路径上跑（hermes_cli/post_update.py:341, update_cmd_maint.py:704-706, setup_quick.py:309-312, main.py:888-890, main_tui_launch.py:577-578）。

**唯一接近"自动跟目录同步"的现成做法**：把整个库根写成一条 external_dirs（例如 `/Users/yheng/.agents/skills`），此后该目录下新增、删除技能不需要再改配置，Hermes 每次请求重扫即可看见。逐技能写 `skills/<名字>` 恰好相反：每次都要整表写回。

### 五、本机现状（2026-12-15 10:20-10:35 实测）

- `skills.external_dirs` 共 136 条：2 条整库根（`/Users/yheng/.agents/skills`、`/Users/yheng/.omh/skills`）+ 134 条相对项 `skills/<名字>`。全部存在，没有因缺目录被静默跳过的条目。
- 解析后有效根 136 个，**没有一个落在 `~/.hermes/skills` 之内**。原因是 `skills/<名字>` 本身就是指向 `~/.skills-manager/external/library-0e7f75ac1f/skills/<名字>` 的符号链接，`.resolve()` 把根换成了库里那个真实目录。
- 编目 338 行：`unique` 198 行（local 186 + external 12）、`shadowed` 138 行（全在 external 层）、`ambiguous` 2 行。
- 12 个真正由 external 提供的技能**全部来自两个整库根**。134 条逐技能项，每条只产出一行被遮蔽的重复，对可加载技能数贡献 0。
- 那两个 `ambiguous` 行都在 `~/.agents/skills`：`computer-use/` 与 `orca-computer-use/` 都声明 `name: orca-computer-use`，同层同名，互不相让；而路径别名 `computer-use` 已被 local 层的 `~/.hermes/skills/autonomous-ai-agents/computer-use` 占用，两个别名都落空，两行都不可加载。
- `~/.hermes/skills` 目录本身 163 项：132 个符号链接（全部指向 Manager 库）+ 30 个真实目录（含 `autonomous-ai-agents` 一类分类目录与播种的内置技能）。`.bundled_manifest` 59 行。

## 证据

| 检查 | 命令或方法 | 结果 |
| --- | --- | --- |
| 启动链 | `head -5 ~/.local/bin/hermes`；`cat .hermes/bin/hermes` | 转调检出内 Python，`sys.path` 指向 `/Users/yheng/.hermes/hermes-agent` |
| 版本 | `git -C ~/.hermes/hermes-agent log -1` | `0d1146454…`，tag `v1.0.3`，2026-12-12 |
| 是否跟随子目录链接 | 在 `/tmp/hermes-skill-probe` 造 `root/linked -> target/probe-skill`，进程内调 `iter_skill_index_files(root, "SKILL.md")` | 返回 `['/tmp/hermes-skill-probe/root/linked/SKILL.md']`，**跟随** |
| 有效 external 根 | 进程内 `get_external_skills_dirs()` | 136 个；`startswith('~/.hermes/skills/')` 的 0 个 |
| 层的分布 | `get_skill_search_roots()` | `{3: 136, 1: 1}`（无受信任项目时无 project/create_dir 根） |
| 编目分布 | `_skill_catalog(skip_disabled=True, include_hidden=True)` | 338 行；unique 198、shadowed 138、ambiguous 2 |
| 别名被占 | 同上，筛 `path.parent.name == 'computer-use'` | local 层 `autonomous-ai-agents/computer-use` 取走 `computer-use`；`.agents/skills/computer-use` 因此 `load_name=None` |
| 配置条目 | `load_user_config_raw_last_good()['skills']['external_dirs']` | 136 条，相对 134，绝对 2，缺盘 0 |
| 文档口径 | 读 `apps/docs/content/en/user-guide/features/skills.md` | 与源码一致：四层优先级、缺目录静默跳过、全集成到索引/清单/斜杠命令 |

## 未证实

1. **「Dashboard 跳过子目录链接，CLI 跟随」与 v1.0.3 源码不符。** Dashboard 的 `GET /api/skills` 与 CLI 共用 `find_all_skills()`，同一 `iter_skill_index_files(followlinks=True)`；`/api/skills/content` 与编辑器查找也走同一 walker，源码注释原文「using the index's own walk so symlinked skills stay editable」（tools/skill_manager_tool.py:244-248）；`followlinks=True` 由 2026-04-18 的提交 `02aba4a728` 引入（提交说明：`os.walk()` 默认不跟符号链接，导致链接进来的技能对发现系统不可见）。可能来源有二：(a) 观察到的是更早版本的行为；(b) 当时看到的行数差实际来自遮蔽或缓存，不是链接被跳。没有第二个 Hermes 版本可对照，故标未证实。
2. **没有在真实 Dashboard 上发过一次请求。** Dashboard 侧结论来自源码的同一函数与进程内探测，未做端到端。要证伪或证实需起 `hermes serve` 并请求 `/api/skills`，本次未做。
3. **「删链后旧进程仍能加载」是读源码推得**：`_EXTERNAL_DIRS_CACHE` 的解算结果在配置身份不变时复用，`_external_dirs_cache_clear` 只在播种与测试里调用。未做"删链、不重启、再查"的实测。
4. **`hermes skills list` 的实际输出未取**：该命令会先 `ensure_hub_dirs()` 建目录，属于写操作，本次跳过；上面的行数与来源标签由进程内调 `_skill_catalog()` 取得，与 `do_list` 用的是同一份数据（skills_hub.py:1046）。
5. **git 提交日期取自仓库自身记录**，未与上游仓库核对。

## 对规范的启示

1. **一份权威，不要两份记录。** 本机对每个技能同时维护了 local 层的符号链接和 external_dirs 里的逐技能项。后者对可加载技能数贡献 0，却制造 138 行遮蔽，并在"删链但配置未改"的旧进程里把技能留住。同步规范应选定一种机制：要么链接，要么整库根，不要两者并写。
2. **想让一个库自动跟目录走，就写一条整库根。** 这是 Hermes 现成的自动机制：整库根内新增、删除技能无需改配置，下一次请求就重扫出来。逐技能条目的反方向才需要每次整表写回。
3. **写 external_dirs 只能整表写回。** 没有通配、没有同步子命令、没有重建入口；写回要保留文件里其它键与注释（`atomic_config_write` 是唯一写入口，见 hermes_cli/AGENTS.md 的「One writer seam」）。
4. **有效性顺序要写进规范原文**：project > local > create_dir > external。local 的链接永远赢同名的 external 项，所以「撤链 + 保留 external 项」不是双保险，它的行为取决于进程缓存状态：配置一改就失效，配置不改就一直留着。
5. **刷新不需要 `/reload-skills`。** 改完配置，下一次 `hermes skills list`（新进程）或下一次 `/api/skills`（长驻进程）即生效；斜杠命令表按签名即时重扫；只有系统提示词里的技能索引要新会话。验收时不要用 `/reload-skills` 的成功输出去代表配置已生效。
6. **别用缓存测试钩子当刷新手段。** `_external_dirs_cache_clear()` 自己写明是测试钩子，规范里不能把它写成操作步骤。
7. **把与 update 的耦合写清**：某个名字一旦出现在 external_dirs（含整库根间接提供），`hermes update` 的播种会跳过同名内置技能，并删掉字节相同的本地副本。这条在"把 Manager 库列进 external_dirs"时会静默改变内置技能的落盘状态。
8. **验收两条腿**：CLI 一侧用新进程看清单，Dashboard 一侧看 `/api/skills` 的同一份输出；两者同源，结果应当一致，不一致就说明命中了缓存或遮蔽，而不是链接被跳。
