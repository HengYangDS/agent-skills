# cua-driver 只读窗口盘点

结果：cua-driver 0.79.3，2026-12-20，只用 list_apps / list_windows / get_window_state（读无障碍树，不截图）查询，未点击、未输入、未改动任何应用。desktop 截图因 direct_capture_consent_required 未做（那会弹系统授权框），窗口清单不受影响。

## 当前屏幕上有窗口的应用（当前 Space，space_id 32）

只有一个：ChatGPT（pid 1559，bundle com.openai.codex；list_apps 标为 active，即前台应用）。

它的屏幕上窗口有三个（z_index 越大越靠前）：

| z_index | window_id | layer | 标题 | 尺寸与位置 |
| --- | --- | --- | --- | --- |
| 2 | 158 | 3 | ChatGPT | 1132 x 2137，x 298，y -526（超出屏幕的浮动窗口；无障碍树里带「通知 alt+T」） |
| 1 | 290 | 0 | (空标题) | 1728 x 32，x 0，y 33 |
| 0 | 138 | 0 | 本机设置调优 | 1728 x 1084，x 0，y 33 |

## 最前窗口的标题

**ChatGPT**（window_id 158，layer 3，z_index 2）。

cua-driver 的 list_windows 规则是取最大的整数 z_index。注意：不带 pid 的 list_windows 只返回 layer 0 和 layer 8 窗口，所以那里只看到 290（空标题）和 138（本机设置调优）；带 pid 1559 才列出 layer 3 的 158。另外用 CoreGraphics 的屏幕窗口顺序独立核对过，应用窗口里 158 确实排在最前。

## 其他有窗口但不在当前屏幕上的应用（list_windows 返回的离屏 / 其他 Space / 最小化窗口）

- 贝锐向日葵（pid 29684）：向日葵远程控制
- Google Chrome（pid 1565）：5 个窗口，其中 1 个有标题（下载 Android Studio 和应用工具 - A…开发者 | Android Developers），其余空标题
- Otty（pid 87857）：2 个，含 yheng@yheng-macbook-pro:~
- skills-manager（pid 72508）：2 个，含 Skills Manager
- Ollama（pid 92371）：Ollama
- 企业微信（pid 18658）：3 个，含 企业微信
- Claude（pid 1561）：3 个，含 Claude
- 微信（pid 13570）：3 个，含 微信
- ChatGPT Computer Use（pid 3124）：2 个（Enable ChatGPT with Messages Permissions / Calendar Permissions）
- WindowManager（pid 1014）：8 个 Gesture Blocking Overlay
- textunderstanding（pid 1054）：1 个，空标题
- Raycast（pid 2189）：Main Window（layer 8）
- 闪连 VPN（pid 2193）：闪连 VPN
- 邮件（pid 1564）：2 个，含 Github — Tsinghua

## 备注

开始前 cua-driver 守护进程未运行，`cua-driver call` 报 "Cua Driver daemon is not running …"。我以 `cua-driver serve --no-overlay` 启动了它（不带光标浮层），查询结束后已用 `cua-driver stop` 停掉，恢复原状。
