# HyperFrames 标题卡项目：Q4 Review

## 创建了什么

在当前目录用 `hyperframes init . --skip-skills --skill=hyperframes`（CLI 0.10.46）新建项目，并把默认 10 秒占位页改成 6 秒标题卡。

| 文件 | 内容 |
| --- | --- |
| `index.html` | 根合成 `main`，1920×1080，`data-duration="6"`，只挂一个场景 `card`（`compositions/card.html`），时间线为空 |
| `compositions/card.html` | 场景 `card`：深色底 `#0e1116`，Inter 900 的「Q4 Review」居中（200px，米白 `#f4f1ea`），下方一条 520×6 的珊瑚色短线 `#e8795a`；文字绑定变量 `headline`（默认 `Q4 Review`） |
| `hyperframes.json`、`meta.json`、`package.json`、`AGENTS.md`、`CLAUDE.md` | `init` 生成的项目配置与说明，未改动 |

动效（全部在 `card` 时间线里，`paused` 时间线，可逐帧复现）：

- 0 s：标题从下方 28px 落回原位，0.9 s，`power4.out`。标题在第 0 帧就已可见，首帧不是空背景。
- 0.15 s：短线以中心为原点从 0 横向展开到满宽，0.8 s，`power3.out`。
- 5.4 s：整个内容淡出并上移 24px，0.45 s，`power2.in`。

没有音轨（标题卡，未要求声音）。

## Check 结果

命令：`node <skills>/hyperframes/scripts/plugin-cli.mjs check --json`（在项目目录内执行）。

总体 `ok: true`，退出码 0，0 个错误，0 个警告，1 条提示：

| 项目 | 结果 | 说明 |
| --- | --- | --- |
| lint | ok | 0 错误 0 警告 |
| runtime | ok | 0 错误 0 警告 |
| layout | ok | 6 秒内抽 10 个时间点，无溢出、重叠或裁切问题 |
| motion | ok | 未启用（没有运动素材） |
| contrast | ok | 4 处文字检查全部通过 |
| craft | ok | 首帧不空，画面有变化 |
| audio | ok | 1 条 info：`audio_none`（片中没有声音） |

首次 check 报过 2 条警告，都已处理：

1. `nested_structure_needs_subcomposition`：内容原在根合成里嵌套多层 div。改成场景文件 `compositions/card.html` 后消失。
2. `first_frame_empty`：第 0 帧只有背景。标题改为在 0 s 已可见后消失。

另外用 `snapshot` 抽了 0 s、3 s、5.7 s 三帧看过：标题居中清晰，3 s 时短线已展开，5.7 s 处于淡出。

## 渲染核查（抽帧）

`snapshot` 抽帧后逐帧看过：

- 0 s、0.5 s、3 s、5 s：标题「Q4 Review」完整在画面内，左右各留约 24% 空白，上下也不贴边；没有裁切、重叠或折行。0.5 s 时短线已展开，5 s 时标题和短线都稳定显示。
- 5.7 s：处于淡出，文字变暗但仍能辨认，这是设计内的转场帧。
- 缩到 390 px 宽（手机比例）：标题仍清晰可读，约 205 px 宽、字高约 36 px；短线缩到 1–2 px 会偏细，但标题卡本身不靠它传达信息。

这个产物是固定 1920×1080 的视频，没有单独的移动端布局；手机端只会等比缩小或加黑边，所以没有「响应式尺寸」可测，上一条只是缩小后的可读性检查。

报告文件：`.hyperframes/artifacts/checks/9f356aeb-0008-4824-a079-a4b58ccad51b.json`
