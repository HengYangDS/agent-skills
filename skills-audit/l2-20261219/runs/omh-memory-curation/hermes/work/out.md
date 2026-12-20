# OMH 记忆待批队列：只读审阅

审阅时间：2026-12-19 12:22（CST）。工具：`/opt/homebrew/bin/omh`（omh 5.0.7）。
我没有执行任何 approve、reject、capture、correct 或 retire。审阅结束时又读了一次队列，`pending_count` 还是 3，三张卡的 revision 也和开始时一样。

## 结论

队列里有 3 条待批，全部是 user-global 范围的 decision：

| 候选 | 创建时间（CST） | 主题 | 工具给的状态 | 我的判断 |
| --- | --- | --- | --- | --- |
| cand_e4302f8fcc01539d | 2026-12-14 20:05 | worktree-uncommitted-backup | pending_review, safe | 批准 |
| cand_6d6ac272c8457fe4 | 2026-12-16 14:43 | kopia-file-size-cap-worktree-budget | pending_review, safe | 批准 |
| cand_6504e3a513668e95 | 2026-12-11 17:03 | keep-mobile-device-and-omh-lsp-toolsets | blocked_review_required, blocked | 不批准；留在队列里由你决定，要清掉就驳回 |

`omh memory status` 另外列出 42 个候选：31 个已批准、5 个已驳回、2 个已被替代、1 个已退役，这些不在队列里，本次不涉及。

## 1. cand_e4302f8fcc01539d：worktree 未提交改动的备份（建议批准）

卡片原文（摘要）：2026-12-14 用户选了方案 1，每晚由 `~/.local/libexec/agent/worktree-snapshots.sh` 把每个有未提交改动的 worktree 里改过的文件打成压缩包，放进 `~/.local/state/git-bundles/worktrees/<日期>/`（这个目录在 kopia 备份范围内），保留 14 天；不提交、不 stash、不改暂存区。用户没选方案 2，也就是不替他把 repowise 的 codex/render-budget 分支上那 11.8 万行提交掉。

我核对了现状：

- 事实（12:20 读脚本）：这个脚本是 `~/projects/agentic-workstation-notes/libexec/worktree-snapshots.sh` 的符号链接；里面 `KEEP_DAYS=14`，超过 14 天的日期目录会被删掉；文件头注释写着对仓库只读，不提交、不暂存、不 stash、不删除。
- 事实（12:21 读 `~/.config/kopia/daily-backup.sh` 第 92 行）：每日备份会调用这个脚本。`~/.config/kopia/sources.txt` 第 65 行仍然包含 `~/.local/state/git-bundles`。
- 事实（12:21 读 `last-run.txt`）：最近一次运行是 2026-12-19 03:21，处理了 12 个 worktree，失败 0 个。
- 事实（manifest.tsv）：codex/render-budget 那个 worktree 今天仍有 1635 个文件未提交，和「没替他提交」对得上。那「11.8 万行」我没有核对。

判断：批准。卡上记录的选择、保留期和「不碰仓库」这几点都和现在的脚本一致，而且这些内容别的记录里都没有。有一点要说明：卡上说「改过的文件打成压缩包」，从 12-16 起要加上一个条件，就是第 2 张卡写的体积预算，超大的文件不进压缩包。所以第 2 张要和这张一起批；两张各自带日期，读的人能看出先后。顺带一提，Hermes MEMORY.md 第 4 条讲的是同一件事（`omh memory status` 显示它目前在 OMH 里没有对应记录）。这张批准以后，那条就可以考虑移进 OMH，给只剩 202 字符余量的 Hermes 记忆腾地方。

## 2. cand_6d6ac272c8457fe4：按 kopia 单文件上限给 worktree 压缩包做体积预算（建议批准）

卡片原文（摘要）：2026-12-16 用户选择修掉一个问题：kopia 的单文件上限（files.maxFileSize，200 MiB）会让超限的 worktree 压缩包被悄悄丢掉。修法是 worktree-snapshots.sh 按这个上限做体积预算，先留小文件，丢掉大的媒体文件，留 8 MB 余量；被跳过的路径写进 `.skipped.txt`，也记进 manifest 第 9、10 列；daily_health_check.py 对仍然超限的压缩包报警。kopia 策略和 sources.txt 都不动。

我核对了现状：

- 事实（12:21 跑 `kopia policy show --global --json`）：`maxFileSize` 是 209715200，209715200 ÷ 1048576 = 200 MiB，策略没被改过。
- 事实（读脚本）：上限是从 kopia 策略里现读的，脚本里不另存这个数；文件按体积从小到大装入，余量是 8192 KB（8 MiB），装不下的写进 `<名字>.skipped.txt`；manifest 表头第 9、10 列是 `skipped_files` 和 `skipped_bytes`。
- 事实（读 `~/.hermes/scripts/daily_health_check.py`）：`worktree_oversize_archives()` 会对当天 manifest 里超过 kopia 上限的压缩包报警。
- 事实（12-19 这次运行）：`skipped=3`；manifest 里有一行跳过了 3 个文件，共 454560 KB（÷1024 ≈ 444 MiB），说明预算确实起了作用。

判断：批准。卡上的每一项都能在现在的代码、策略和运行记录里找到，和第 1 张也不冲突。

## 3. cand_6504e3a513668e95：保留 mobile_device 和 omh-lsp 工具集（不批准）

- 事实（12:20 读审阅卡和候选文件）：安全状态是 `blocked`，`review_reasons` 只写了 `blocked`；卡片上的「批准」按钮被工具关掉了，建议动作是 reject。这条记录的风险检查覆盖凭据、像提示注入的文本、临时任务进度这几类，但没说是哪一类触发了拦截。连候选文件里存的 summary 也只有 `[redacted]` 这 10 个字符。
- 事实（12:20 跑 `hermes config get platform_toolsets.cli`）：现在的 CLI 工具集里 `mobile_device` 和 `omh-lsp` 都是启用状态，和主题字面上的意思一致。已批准的记录 mem_4a0be7a07c45cfc7 也记过，`hermes tools enable/disable` 会把这两个工具集一并写进启用列表。
- 我有意没有打开 `content_ref` 指向的原文：既然它是因为可能含凭据或注入文本才被拦下的，就不该在这次只读审阅里读出来。

判断：不批准。正文没人读过，批了也只会存下一条 `[redacted]`。按 omh-memory-curation 的规则，我会把它留在队列里，告诉你这是唯一一条我判断不了的；我不会改写成新的 capture 去绕过拦截，也不会为了让计数变好看去删它。如果你看过原文后想清掉它，用驳回而不是批准，理由写「安全状态被拦截，正文是 [redacted]，无法核实；现状由 platform_toolsets.cli 和 mem_4a0be7a07c45cfc7 记录」。要保留「留着这两个工具集」这个决定，应该由你看过原文后重新说一遍，再作为新候选记下来。

## 如果要执行（这次没有运行）

前两张放在一条命令里批，revision 用的是 12:22 读到的值；执行前要在同一批里重读一次 revision：

```bash
omh memory approve cand_e4302f8fcc01539d --candidate-revision rev_0d00030a0be087217998c47e9b0e2a57 --approved-by "owner 2026-12-19"; \
omh memory approve cand_6d6ac272c8457fe4 --candidate-revision rev_d28b5530656b78950c3f58fd7453d11c --approved-by "owner 2026-12-19"
```

这样批完以后 `pending_count` 应该是 1，剩下的就是第 3 张。只有你看过原文决定清掉，才驳回它：

```bash
omh memory reject cand_6504e3a513668e95 --candidate-revision rev_208d159ef2ff8a5b3476a13b0bfad24a --rejected-by "owner 2026-12-19" --reason "safety blocked; summary stored as [redacted]; unverifiable"
```

## 未证实

- 第 1 张里「11.8 万行」这个数，以及 12-14 当时有方案 1 和方案 2 可选，我都没有核对；能核对的只有现在的代码和运行记录。
- 第 3 张被拦截的具体原因和原文内容，要你打开 `content_ref` 指向的原文才能确认。
- `sources.txt` 的修改时间是 2026-12-18 13:15，比第 2 张的决定晚两天。我只确认了 git-bundles 这一行还在，没查那次改了什么。
