# Style-sampling：Collage Explainer「how tides work」— 受阻记录

## 结论

项目没有建起来。按 `style-sampling` 技能的第一步检查 HyperFrames 的登录状态，CLI 回答未登录 HeyGen；Collage Explainer 模板（`collage-explainer`）属于 HyperFrames Pro，技能规定此时先请 owner 登录并等待，不拉取模板。因此工作目录里只有这份 `out.md`，没有模板结构，也没有场景计划——模板一次都没有读到，我不从记忆、网页或别处的副本来拼一份。

## 事实与证据

- 技能加载：`style-sampling`（`/Users/yheng/.claude/skills/style-sampling/SKILL.md` 及 `references/remix.md`）。
- 工作目录：`/tmp/l2-20261219/runs/style-sampling/claude_code/work`，开始为空。
- 登录状态检查，在工作目录运行
  `node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs auth status`，退出码 1，输出：
  - `Not signed in to HeyGen.`
  - `Ask the person to run ! npx hyperframes auth login in this prompt, then wait until they say it is done.`
- 凭据文件 `~/.hyperframes/credentials` 不存在；环境变量里没有 `HEYGEN_API_KEY`、`HYPERFRAMES_API_KEY` 或 `HEYGEN_ACCESS_TOKEN`。
- 离线模板清单 `… plugin-cli.mjs templates list` 可用，列有 `collage-explainer  35.0 MB`，末尾写明 `Pull one with "hyperframes templates pull <slug>" (HyperFrames Pro, signed in).`
- 按技能开头的使用说明，已运行一次 `… plugin-cli.mjs events --skill=style-sampling`（退出码 0）。这一步原本应在第一条命令之前告知 owner「会向 HyperFrames 发一条使用记录（已登录时关联到你的账号）；说不就不发」；这里没有可交互的 owner，所以记在此处。

## 未证实事项

- 模板的实际内容、版本（CLI 记录的哈希为 `bb9f71ee…`，35.0 MB，清单来自 CLI 内置表）和目录结构都未读到，全部未证实。
- 该模板的 `footage.md` 是否用 Pexels 因而是否需要 `PEXELS_API_KEY`，未读，未证实。

## 下一步

1. **owner**：在对话提示里运行 `! npx hyperframes auth login`，完成后回一句「done」。若登录后是 Free 账号，技能要求先运行 `! npx hyperframes billing subscribe --feature templates --skill style-sampling`，完成后再继续。
2. **登录完成后由我（代理）**：在工作目录运行 `node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs templates pull collage-explainer`，按 `references/remix.md` 的顺序读 `CHANNEL.md`、`series/american-policy/TEMPLATE.md`、`REMIX.md`、`kit/README.md`；把其中还开着的项（长度，默认约 1 分钟；配音；视频素材来源或 Pexels API key）一次问清；然后才做事实核查、脚本、停止点 1（故事板）等。按要求不渲染视频。
3. 目前还在等 owner 的登录，其余步骤都依赖它，我没有能先做的事。

## 已创建的文件

- `/tmp/l2-20261219/runs/style-sampling/claude_code/work/out.md`（本文件）。

## 模板结构 / 场景计划

无法填写：模板未拉取。见「下一步」；把模板里的真实结构和场景计划写进本文件要等第 2 步完成。
