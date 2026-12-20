# 技能体系剩下的缺口（2026-12-16 23:2x，SKILLS 管理会话）

读数时刻：22:59–23:24。每条写明事实、证据和建议做法。缺口分两类：A 是已经发生、没修干净的问题；B 是体系本身还缺的机制。

## A 没修干净的

1. **Hermes 上有 42 个技能不归库管，散在 `~/.hermes/skills` 的实目录里。** 按来历分：
   - Hermes 商店（hub）装的 14 个（锁文件 `.hub/lock.json` 有记录）：rss-feeds、polymarket、research-paper-writing、minecraft-modpack-server、pokemon-player、reddit-reading、pytorch-fsdp、serving-llms-vllm、llama-cpp、evaluating-llms-harness、excalidraw、ascii-art、pretext、sketch。其中 pytorch-fsdp、serving-llms-vllm 正是今晚从库里移出的那类（只适用 CUDA）；polymarket 的描述写的是查询行情。
   - Hermes 自带种子（`.bundled_manifest`）6 个：github、claude-code、codex、hermes-agent、computer-use、microsoft-office。按 skills.md，供应商自带的留给供应商，不算缺口。
   - 来历两边都查不到的 22 个：
     - 19 个是 Hermes 早年装进来的可选技能，上游后来删了（10-28 的提交写明「官方源已覆盖」：whisper、clip、stable-diffusion、audiocraft、trl-fine-tuning、guidance、outlines；04-17 合并掉 gguf、grpo-rl-training；06-04 删掉 writing-plans），或者还在上游 optional-skills 里但不是从商店装的（subagent-driven-development、dspy、peft、axolotl、unsloth、modal、comfyui、heartmula），再加 segment-anything。这些现在不会更新，也不在任何清单里。库里有其中 15 条的 Orchestra 或 Hermes 版本，但内容都不同、都没部署。
     - 3 个是 Hermes 自己写的：omh-memory-curation（12-11 创建，用过 8 次）、local-model-ops、hindsight-server-operations（都是 12-11）。和今晚收进库的两个备份技能是同一类。
   - 两条名字与 superpowers 插件重名：Hermes 按名字调 `writing-plans`、`subagent-driven-development`，拿到的是这两份 04-09 的旧改编版（不是插件里 7.1.0 的那份），写法差得多（writing-plans 296 行对 204 行）。这和今天下午「统一到 superpowers 官方」的决定相冲突，是那次漏掉的。
   - 证据：23:0x 遍历 `~/.hermes/skills`、对照 `.bundled_manifest`、`.hub/lock.json` 和 hermes-agent 源码树；`hermes -z` 按名解析 writing-plans 落在 `software-development/writing-plans/SKILL.md`。
2. **库里还有 71 条没部署到任何一端。** 其中有一批是已被别的东西替代、按今晚的标准应移出的：playwright（已换 playwright-cli）、grill-me（已换 grilling）、release-notes（已换 writing-changelogs）、ponytail-review（插件提供）、test-driven-development、debugging-and-error-recovery、verification-before-completion（superpowers 提供）、observability-integrator、yuanbao（上游已移入插件）、microsoft-office（Hermes 自带种子），以及 Hermes 来源的 claude-code、codex、computer-use（Hermes 自带种子有同名）。其余是机器学习、创作、游戏类，从没部署过，需要逐条判断留不留。
3. **三条有上游更新**（23:21，`skills check --all --json`，262 条：259 条最新，3 条有更新，0 错误）：
   - hermes-agent：上游 main 只改了一行（桌面应用的界面文字「Gateways」改成「Machines」）。这一行在最新正式版 v1.0.5（12-16 13:28 UTC 发布）里还没有，跟主干就是跟没发布的改动，所以不更新。
   - hindsight-coding-agent 两条：有意不跟主干，库条目也不在任何一端部署，由安装器管。
4. **Claude 上 3 个 Orca 技能和 Hindsight 两条不归库管。** Orca 三条是指向 `~/.agents/skills` 的链接，由 Orca 安装；Hindsight 两条由它的安装器写。都有自己的安装者，属于正常例外，但 skills.md 只写了 Hindsight，没写 Orca。另外 Skills Manager 自己的数据库里「发现但未管理」的条目有 140 条，其中有指向 `~/.hermes/skills/.archive/` 的旧归档，以及 grok、qwen 两个工具的技能目录，这两个工具不在四端之内。

## B 体系还缺的机制

5. **没有任何东西自动检查更新。** Skills Manager 应用的自动检查（数据库里的 `auto_update_check_interval`）是 off，上次运行是 12-15 01:58；Claude 的官方插件市场自动更新也关着；没有定时任务。今天的更新都是人叫了才做。按共用规则，检查应当只读、确定性、只报新出现的问题；建一个前要先答「必须无人看守地起跑吗、沉默会不会让问题不被发现」，这一条两问都答「是」。
6. **没有一条命令能说出四端现在是否一致。** 今晚的盘点是我临时写脚本拼出来的（遍历目录、对照锁文件和清单、按名解析）。skills.md 要求的「一个来源、其他从它推导」，在 opencode 白名单和 Hermes 散装目录上都还靠人手维护；opencode 白名单今天至少改了 5 次，每次都是手写。
7. **验收只到「读得到」。** 12-16 20:4x 以后入库的 20 条（16 条上游包、read-memories、3 个 Owned 包），四端只证明了能加载，没有一条在真实任务里跑过；skills.md 的验收条款对 Owned 包要求每端跑一次真实任务，三个新 Owned 包都没跑。

## 建议顺序

1. 先修 A1 里与 superpowers 冲突的两条（撤掉 Hermes 的旧改编版，让按名解析落到插件）：今天决定的遗漏，影响每次调用。
2. A1 其余：Hermes 自写的 3 个按今晚的办法收进 personal-agent-skills 入库；19 个上游已删的，能对应库条目的换成库版或直接删除，没有对应的删除；14 个商店装的，与已移出库的同类（pytorch-fsdp、serving-llms-vllm）卸掉，其余保留由商店管。每一条删除都要你逐条点名。
3. A2：71 条未部署的，按「已被替代」「从没用过」「留作候选」三类给你清单，逐条定。
4. B5、B6：做一个只读的一致性检查（四端实际加载的技能对库与白名单），每天跑一次，只在出现新问题时报。做之前先查现成的（skill-stack-doctor、Skills Manager 自带的自动检查、`hermes skills check`），够用就不造。
5. B7：挑每端最常用的几条，跑一次真实任务。

## 进展

- 12-16 23:59：A1 里与 superpowers 冲突的两条已修。owner「先修这两条」后，用 `hermes curator archive` 把 Hermes 的旧改编版 writing-plans、subagent-driven-development 归档，`superpowers:` 前缀的调用落到插件 7.1.0。Hermes 上不归库管的实目录从 42 个减到 40 个。详见 handover 第 66 条。
- 12-17 03:2x：A1 其余已按 owner「全按建议」处理完。Hermes 实目录 40→12，只剩 Hermes 自带 6 个和商店装的 6 个，各有自己的更新渠道；卸 8、归档 17、收进库 3（提交 939b2a54，12-17 03:24 按 owner「推送」推到 origin，`2a6bba21..939b2a54`，ls-remote 读回 939b2a54）。详见 handover 第 67 条。
- 12-17 03:31：A2 已按 owner「全按建议」处理，库里移出 51 条未部署条目，库 265→214，部署 501 不变。剩下未部署的 20 条是有意留的（2 条 Hindsight 有 grok 链接、18 条候选）。详见 handover 第 68 条。
- 12-17 07:2x：B5、B6 的核对已写好并测过（`skills-consistency-design-20261217.md`），顺带修了 opencode 白名单里 notion-meeting-intelligence 被拒的问题；还没定放哪、怎么每天跑，详见 handover 第 69 条。
- 12-17 10:42：B5、B6 已接进 `hindsight-daily-audit` 第 9 步，每天 09:17 跑；第一次实际运行在 12-18。详见 handover 第 73 条。
