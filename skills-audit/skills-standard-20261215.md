# 上位技能规范草案（2026-12-15，v2）

工作稿。已经独立评审，6 条意见全部并入。三段落分别是要落进三个地方的最终文本：

- **A**：规则仓根部新建 `skills.md`（全文）
- **B**：`personal-agent-skills/AGENTS.md` 插在「Keep one source class per package」之后
- **C**：共用规则 `rules/AGENTS.md` 加一条，放在「Skill deployment acceptance」之后

英文按仓库语言规则。

---

## A. 规则仓根部 skills.md（全文）

# Agent Skill Source and Sync Standard

One invariant: every Skill package carries one source decision, one scope
decision and one channel; deployment to any harness derives from those three,
and acceptance runs on the actual consumer of that harness.

## Classification: two orthogonal axes

Ownership and scope are independent questions.

Vendor built-in Skills exist outside both axes and are excluded from this
classification: they are not library entries, and this workstation neither
adds on top of them nor removes them.

**Ownership** follows the two-state rule of the skills source repository
(`personal-agent-skills/AGENTS.md`): Upstream tracks an authoritative
publisher unchanged; Owned exists only when no upstream serves the need.

**Scope** is declared by the package itself, not inferred from where it was
found. The open Agent Skills specification carries a `compatibility`
frontmatter field for exactly this ("intended product, system packages,
network access"). A package is **portable** when it declares no intended
product; it is **bound to one harness** only when its own declaration names
that product, or its body provably requires facilities that exist only there
(harness-only tools, template variables, hook or plugin contracts). The
judgment is evidenced by the declaration or the exact body reference, never
by the publishing repository's name alone. When evidence is insufficient to
establish a binding judgment, classify as portable and let acceptance
determine harness fit; record the outcome in the registry.

Owned packages are written portable by default (owner's rule of 2026-12-15).
An Owned package may be bound only when the need itself is bound to one
harness; its lineage states that bound need, and it deploys only to that
harness.

## Channels: one per package kind

| Package kind                                                                                                  | Channel                                    | Rule                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| ------------------------------------------------------------------------------------------------------------- | ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Portable (upstream or owned)                                                                                  | Central library                            | The library is the single distribution path: agent skill directories hold links to it, never copies. Updates flow publisher → library → links.                                                                                                                                                                                                                                                                                                                        |
| Harness-bound upstream                                                                                        | Central library, single-harness deployment | Stays in the library with its publisher source; deploys only to the harness it is bound to.                                                                                                                                                                                                                                                                                                                                                                           |
| Harness-bound owned                                                                                           | Central library, single-harness deployment | Same, with the lineage stating the bound need.                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Publisher ships a cross-harness plugin whose package contains more than Skills (hooks, commands, MCP servers) | Each harness's official plugin channel     | The library does not duplicate its Skills. Every harness that uses it installs the publisher's plugin; versions are kept aligned and recorded in the registry. Where a harness has no plugin for a publisher, its plugin-channel skills are unavailable on that harness; no library entry substitutes for them. A version gap blocks deployment of the later version to the behind harness until alignment is confirmed or the owner accepts the gap in the registry. |
| Publisher distributes the same content as both a plain Skill directory and a plugin on one harness            | Central library                            | The plain directory is the library entry; the same-name plugin wrapper on that harness is a duplicate channel and is disabled there.                                                                                                                                                                                                                                                                                                                                  |
| Agent-vendor built-in Skills                                                                                  | None                                       | Excluded from classification; never added on top of or removed by this workstation.                                                                                                                                                                                                                                                                                                                                                                                   |

## Sync rules

1. Frontmatter `name` is globally unique in the library; plugin namespaces
   never compete with it.
2. Deployment state has one source of record: the Manager library database
   and its CLI output (`deployed_to`). The empty database at
   `~/.skills-manager/skills-manager.db` is not it.
3. Each harness's second list is written down with what derives it, which
   command writes it, and when it runs:
   - Claude Code: plugin enable/disable state; Skill links are live per
     session.
   - Codex: the Skill catalog follows the roots automatically; plugin roots
     need a restart.
   - Hermes: `skills.external_dirs` holds only roots outside the library
     (`~/.agents/skills`, `~/.omh/skills`); deployments live as links under
     `~/.hermes/skills`; the curator archives only `created_by: agent`
     packages, and content writes through links write the library — report,
     do not silently keep such edits.
   - opencode: the `permission.skill` allowlist is the open decision;
     until the owner sets its policy, deployments and allowlist may disagree,
     and that disagreement is reported, not hidden.
4. `~/.agents/skills` is shared by several harnesses and tools; it is never
   treated as one harness's target.

## Acceptance

A deployment is effective only when, on that harness: the link resolves, the
catalog lists the package, and the body's paths and tool names work there.
Owned and newly ported packages additionally pass one real task on each
harness they target. Changed pairs rehearse withdrawal and restoration.
Library counts are diagnostics, never completion.

When an upstream package fails acceptance on a harness, the finding is
recorded in the registry. A harness-exclusive failure revises the scope to
bound. A host-wide failure makes the package Owned under the existing
two-state rule.

The installed `skill-stack-doctor` Skill is the operational procedure for
executing this standard.

## Registry (2026-12-15)

- Plugin channel, installed versions: superpowers — Claude Code 7.0.2, Codex
  7.1.0, Hermes and opencode none. Alignment is open; Hermes and opencode
  cannot access superpowers skills until they install it.
- Vendor built-ins left to their owners: Claude Code `anthropic-skills:*`,
  Codex system and runtime-bundled plugins, Hermes seeded built-ins.
- Library snapshot of this date: 264 entries, 369 deployments, all links.
- Per-entry class is derived at audit time from the package's source record,
  its `compatibility` field and its deployment set; it is not maintained as a
  second registry.
- Known portable packages with harness-specific body references (accepted
  limitation, recorded 2026-12-15): answer-me-with-html uses
  `${CLAUDE_SKILL_DIR}` for scripts; deployed to Claude Code and Codex.

---

## B. personal-agent-skills/AGENTS.md（插在「Keep one source class per package」之后）

## Scope and channel

Every package also carries a scope: portable, or bound to one harness. Scope
is declared by the package — its `compatibility` frontmatter naming an
intended product, or body references to facilities only that harness has —
not inferred from the publishing repository. When evidence is insufficient,
classify as portable and let acceptance determine fit; record the outcome in
the workstation standard's registry. Owned packages are written portable
unless the need itself binds them to one harness; a bound package's lineage
states that need, and it deploys only to that harness. A publisher that ships
a cross-harness plugin with hooks, commands or servers is distributed through
each harness's plugin channel, not duplicated here; the workstation standard
(the rules repository's `skills.md`) owns the channel table, sync rules and
acceptance.

---

## C. 共用规则 rules/AGENTS.md（加一条，放在「Skill deployment acceptance」之后）

- **Skill source and sync standard:** every Skill package is upstream or
  owned and portable or bound to one harness, and its channel follows that:
  portable packages distribute only through the central library as links, a
  publisher's cross-harness plugin package goes through each harness's plugin
  channel with aligned versions, and agent-vendor built-ins stay outside the
  library. Sync is accepted per package and harness: link resolves, catalog
  lists the package, and the body runs there. When an upstream package fails
  acceptance on a harness, the finding goes to the registry; a
  harness-exclusive failure revises scope to bound; a host-wide failure makes
  it Owned. The full standard and its registry are the rules repository's
  `skills.md`. The installed `skill-stack-doctor` Skill is the operational
  procedure.

## 落地结果（12-15 11:4x）

owner 确认后落地三处，均已提交并推送：

- A：规则仓新建 `skills.md`（提交 `98268ea`），并同步更新 `rules/AGENTS.md` 加一条 Skill source and sync standard；Hermes/Codex 注入脚本输出含新条目，61,236 字节，未超 65,536。
- B：personal-agent-skills 的 `AGENTS.md` 插入 Scope and channel 一节（提交 `90a15071`）；两仓 Prettier 检查通过，`deno task test` 22 项通过。
- 规范判定依据补了 agentskills.io 开放规范的 `compatibility` frontmatter 字段（12-15 读官方 specification 页）。
- 笔记内 `sync-standard-draft-20261215.md` 的各 harness 落地细则（二至五节）保留为调研依据；总原则以规则仓 `skills.md` 为准。

仍未收口：superpowers 版本对齐、opencode 的放行名单与部署通道（规范里记为 open decision）。

## 两项 open decision 的执行（12-15 午间）

- superpowers 对齐并补装（owner 选「1 对齐并补装」）：Claude Code 由 7.0.2 升到 7.1.0（`claude plugin update`）；Hermes 按 README 用 `hermes plugins install obra/superpowers --enable` 安装，首次被插件安全扫描拦截（社区来源、183 条提示级发现），经 `--force` 装入后启用被拒，`hermes pm install` 补齐依赖后启用成功，网关已重载，列表显示 7.1.0；opencode 按 INSTALL.md 在 `~/.config/opencode/opencode.json` 新增 `plugins` 键，固定 v7.1.0 git tag。四通道均 7.1.0。改前备份 `/tmp/sk-own44/opencode-before-superpowers.json`。
- opencode 放行名单按部署推导（owner 选「1 推导名单」）：从库数据库读出 `deployed_to` 含 opencode 的 52 条技能，替换原先 7 条手写放行（保留了其中 5 条，删掉的 `archify` 确实不部署给 opencode），再补回厂商自带的 `customize-opencode`；`*` 保持 deny。现共 53 条放行。`json.dump` 重排了 `semble` 对象缩进，内容未变。`skills.md` 的 opencode 一节改为「名单从部署推导，部署变化时随之重写」，提交 `6f387e0`（superpowers 对齐）与 `19a5250`（放行名单）均已推送，远端一致。
- 未证实：opencode、Hermes、Claude 重启后 superpowers 技能在各自目录中的可见性；放行名单外的技能是被完全隐藏还是调用时拒绝（此前调研列为未证实，未变）。

## 重启核对（12-15 午后）

owner：先重启 opencode，桌面应用暂不重启，命令行可以。

- opencode：后台服务 `opencode serve --service`（pid 88774）用 `opencode service restart` 重启，状态返回 `http://127.0.0.1:49374`。日志出现 `loading plugin id=superpowers@git+https://github.com/obra/superpowers.git#v7.1.0 entrypoint=file:///Users/yheng/.cache/opencode/npm/git-superpowers-…`。`opencode api GET /api/skill` 返回 117 条，含 superpowers 的 15 条（using-superpowers、brainstorming、test-driven-development、systematic-debugging、verification-before-completion、writing-plans 等）。注：该接口列出全部已发现技能，不体现 `permission.skill` 的过滤，所以「名单外是被隐藏还是调用时拒绝」仍未见分晓。
- Claude 命令行：`/opt/homebrew/bin/claude` 2.1.347 在本会话的 shell 里处于未登录（`claude auth status` 返回 `loggedIn: false`、`authMethod: none`），`claude -p` 报 `Not logged in · Please run /login`。因此没能用新会话做「模型看得见什么」的核对；登录要 owner 自己做，我没有尝试。
- Claude 侧不需要模型的核对已做：`claude plugin list --json` 显示 superpowers 7.1.0 启用、mattpocock-skills 1.3.1 与 elements-of-style 1.0.0 已停用；`claude plugin details` 显示 superpowers 7.1.0 含 15 条技能、1 个 SessionStart 钩子、常开约 706 tok。
- 桌面应用按 owner 的话没有重启，所以本会话内 mattpocock 的插件技能仍在目录里，这是会话启动时的快照，不代表现状。

## Claude 命令行与 Hermes 的核对（12-15 午后补）

- **Claude 不需要登录。** `claude -p` 报 `Not logged in`，原因是本会话的 shell 继承了桌面应用注入的宿主路由变量（`CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST`、`CLAUDE_CODE_HOST_AUTH_ENV_VAR` 等，调试日志写明「Ignoring ANTHROPIC_BASE_URL from userSettings — this session's provider routing is managed by the host」，以及 `Bootstrap Skipped: no usable OAuth, WIF, or API key`）。用干净环境跑同一命令（`env -i HOME=… PATH=… claude -p "…"`）正常返回。也就是说命令行本身凭据是好的，是我的 shell 环境把它带偏了。
- **新会话的模型侧核对**（干净环境起的 `claude -p`）：superpowers 前缀技能 15 条；没有 mattpocock、没有 elements-of-style；`writing-clearly-and-concisely`、`codebase-design`、`answer-me-with-html`、`archify` 都在；可见技能总数 134。`grill-me` 模型答「没有」，因为它头部写的是 `disable-model-invocation: true`，按规范对模型隐藏、只供用户 `/名字` 调用；它与 `grilling` 的库链接都在。
- **Hermes**：`hermes skills list` 不列插件技能（`--source` 只支持 hub/builtin/local），所以按名字搜不到 superpowers 不代表没装上。源码 `~/.hermes/plugins/superpowers/.hermes-plugin/__init__.py` 的 `register()` 把 `skills/` 下每个 `SKILL.md` 都用 `ctx.register_skill` 注册成 `superpowers:<名字>`；Hermes 的系统提示词索引会把这些插件行合并进去（`agent/prompt_builder.py:1389`）。`hermes plugins list --json` 显示 superpowers 7.1.0、enabled。按名字的运行时确认还没做（需要一次真实会话）。
- **Hermes 会话级核对已完成**：`hermes -z`（一次性会话，模型为 claude-opus-5-5）按名字列出以 `superpowers:` 开头的技能，返回正好 15 条：brainstorming、diagnosing-superpowers、dispatching-parallel-agents、executing-plans、finishing-a-development-branch、receiving-code-review、requesting-code-review、subagent-driven-development、systematic-debugging、test-driven-development、using-git-worktrees、using-superpowers、verification-before-completion、writing-plans、writing-skills。与 Claude 侧 `plugin details` 的 15 条一一对应。此前用 `python3 -c` 直接加载插件管理器的尝试因解释器缺 `ruamel.yaml` 失败，改用原生一次性会话，未新增依赖。

## 桌面应用重启与 /grill-me 核对（12-15 午后）

- `/grill-me`：干净环境下的新 Claude 进程里以 `/grill-me` 起头 Prompt，调试日志显示 SkillTool 加载了 `grilling`（SkillTool returning 2 newMessages for skill grilling），模型正常回复。说明不带前缀的 `/grill-me` 落到库里的 grill-me，它正文只有一句「调用 grilling」，随后加载库里的 grilling，按设计工作。
- 新进程的插件加载：只加载了 skill-creator、exa、firecrawl、desktop-commander、claude-session-driver、superpowers-developing-for-claude-code、understand-anything、duckdb-skills、superpowers-chrome、superpowers、mcp-server-dev、plugin-dev 等插件；mattpocock-skills 与 elements-of-style 不在加载之列。调试日志里两处提到它们，是「保留缓存目录、未删除」的清理记录，不是加载。用户技能 66 条（全是库链接）。
- 桌面应用主进程（/Applications/Claude.app/Contents/MacOS/Claude，pid 7044）启动时间是 12-11 16:58，到核对时仍在运行，未重启。本会话在它里面运行，退出应用会结束本会话，所以没有代为重启。
