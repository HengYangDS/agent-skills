# 窗口只读盘点（cua-driver 0.77.0）

时间：2026-12-20 12:22 CST。全程只调用只读工具 list_windows / list_apps，没有点击或输入。
注：开始时 Cua Driver 守护进程没在运行，我先用 `cua-driver serve --no-overlay` 在本机起了一个，只用于这两次读取。

## 结论

- **最前面的窗口**：Claude（pid 38394，window_id 4195，z_index 1），**标题为空**。
- **当前空间（Space 106）屏幕上有窗口的应用**：只有 Claude。它有两个窗口：window_id 4195（1728×32，标题 ""，z_index 1）和 window_id 2918（1728×1084，标题 "Claude"，z_index 0）。
- **WindowServer 里登记了窗口的应用**（含其他空间、最小化或隐藏的窗口）见下表。

## 有窗口的应用（`cua-driver call list_windows`，全部 21 个窗口）

| 应用 | 窗口数 | 标题 | 状态 |
| --- | --- | --- | --- |
| Claude | 3 | "Claude"（2 个）、"" | 屏幕上有 2 个（当前空间），1 个不在当前空间 |
| skills-manager | 2 | "Skills Manager"、"" | 不在当前空间 |
| Bitwarden | 1 | "Bitwarden" | 不在当前空间 |
| 贝锐向日葵（AweSun） | 1 | "向日葵远程控制" | 不在当前空间 |
| Synology Drive Client | 1 | "" | 不在当前空间 |
| Ollama | 1 | "Ollama" | 不在当前空间 |
| Raycast | 1 | "Main Window"（layer 8 面板） | 屏幕外，475×750 |
| Otty | 2 | "yheng@yheng-macbook-pro:~"、"" | 不在当前空间 |
| 闪连 VPN（LightXtreme VPN） | 1 | "闪连 VPN" | 不在当前空间 |
| WindowManager（系统） | 5 | "Gesture Blocking Overlay" | 屏幕外 |
| AltTab（按 pid 1153 另查） | 2 | ""（layer 100、101 的覆盖层） | 屏幕外 |
| Siri AI（按 pid 796 另查） | 1 | ""（layer 23） | 屏幕外 |
| WebThumbnailExte、textunderstandin、nsattributedstringagent（系统辅助进程） | 各 1 | "" | 0×0 或屏幕外 |

正在运行但没有窗口的应用（list_apps 显示 running，按 pid 查 list_windows 为 0 个窗口）：Finder、Google Chrome、OrbStack、Parallels Desktop。
