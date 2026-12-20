# 当前打开的窗口（只读）

来源：`cua-driver list_windows`（cua-driver 0.77.0），2026-12-19 读取。共 40 条窗口记录，涉及 18 个 app_name。该命令列出 WindowServer 知道的全部顶层窗口，包括不在当前 Space、已最小化或隐藏的窗口。

## 最前窗口

最前的应用窗口属于 **Claude**，标题为 **Claude**（pid 38394，window_id 2918，z_index 12）。

说明：z_index 最大的一项是 Claude 的 `window_sharing_indicator`，标题 `Window`（z_index 13）；cua-driver 说明它不是应用自身的窗口，挑最前窗口时应跳过。跳过它后，整数 z_index 最大的是 Claude 的 `Claude` 窗口。

## 有窗口的应用及标题

- **Claude**：`Claude`（当前 Space、屏上，z_index 12）；`Claude`（另一 Space，未显示）；`Window`（窗口共享指示，非应用窗口）
- **Hermes Agent**：`Hermes`（当前 Space、屏上，z_index 6）
- **Ollama**：`Ollama`（当前 Space、屏上，z_index 9）
- **系统设置**：`隐私与安全`（当前 Space、屏上，z_index 3）
- **Google Chrome**：`about:blank`（当前 Space、屏上，z_index 0）；`[Proposal]: Catch wires that hug …e · Issue #1882 · tt-a1i/archify`（未显示）；另有 4 个标题为空的窗口（未显示）
- **WindowManager**：`App Icon Window` ×4、`Gesture Blocking Overlay` ×4（均在当前 Space、屏上）；`Gesture Blocking Overlay` ×1（不在当前 Space）
- **ChatGPT**：`Computer Use Controls`、`Computer Use`、`配置优化任务`、一个空标题窗口（均未显示）
- **ChatGPT Computer Use**：`Enable ChatGPT with Messages Permissions`、`Enable ChatGPT with Calendar Permissions`（均未显示）
- **Bitwarden**：`Bitwarden`（不在当前 Space）
- **贝锐向日葵**：`向日葵远程控制`（不在当前 Space）
- **Synology Drive Client**：一个空标题窗口（不在当前 Space）
- **备忘录**：`备忘录`（不在当前 Space）
- **邮件**：`归档 — Google (所有邮件)`（不在当前 Space）、一个空标题窗口
- **Raycast**：`Main Window`（layer 8，未显示）
- **Otty**：`yheng@yheng-macbook-pro:~`（不在当前 Space）、一个空标题窗口
- **闪连 VPN**：`闪连 VPN`（不在当前 Space）
- **nsattributedstringagent**：2 个空标题、0×0 的窗口（辅助进程）
- **textunderstandin**：1 个空标题、0×0 的窗口（辅助进程）

## 备注

- 本次只调用了只读的 `list_windows`，没有点击、输入或改变任何窗口/应用状态。
- 第一次调用前 cua-driver 守护进程未运行，终端报：`Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock.` 随后以 `cua-driver serve --no-overlay` 启动本机守护进程再查询，查询完成后已停止该进程。
