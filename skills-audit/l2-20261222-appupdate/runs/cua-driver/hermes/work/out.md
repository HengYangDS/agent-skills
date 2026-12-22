# Open windows — read-only snapshot

Time: 2026-12-22 16:28 CST
Tool: cua-driver 0.83.0, `cua-driver call list_windows` (daemon started for this read-only query)
Current Space: 318. Total top-level windows: 47. No clicks, no window or app changes.

## Frontmost window

| order | window id | app | title | frame | note |
|---|---|---|---|---|---|
| 1 | 7306 | Claude | "" (empty) | 1728×32 at top of screen | z=1; driver reports it AX-unresolved ("off_space_or_ax_unresolved"), so no title can be read |
| 2 | 7298 | Claude | "Claude" | 1728×1084 | z=0; main window (AXWindow "Claude", web area "仓库移动 - Claude Code") |
| — | 8740 | Claude | "Window" | 66×20 | kind window_sharing_indicator — not an app window, skipped |

The frontmost app window (7306) has an empty title. The main window behind it is titled "Claude".

## Applications with windows open

Visible now, on the current Space 318:

- Claude — 3 windows (7298 "Claude", 7306 "", 8740 window-sharing indicator)

Open on other Spaces (not visible):

| App | Space(s) | Windows | Non-empty titles |
|---|---|---|---|
| ChatGPT | 350 | 2 | "本机设置调优" (1 empty) |
| Google Chrome | 252 | 5 | "feat(architecture): flag wires ne…ll Request #2060 · tt-a1i/archify" (4 empty) |
| Hermes Agent | 280 | 2 | "Hermes" (1 empty) |
| Ottty | 223 | 2 | "yheng@yheng-macbook-pro:~/projects" (1 empty) |
| skills-manager | 232 | 2 | "Skills Manager" (1 empty) |
| 企业微信 | 355 | 3 | "企业微信" (2 empty) |
| 微信 | 284, no Space | 4 | "微信" ×2 (2 empty) |
| 访达 | 306, 242, 1 | 5 | "/Users/yheng/Downloads/徐梓淇_Q4_Q6", "/Users/yheng/projects/agent-rules", "/Users/yheng/Library/Application Support/Claude-3p/local-agent-mode-se" (2 empty) |
| 贝锐向日葵 | 1 | 1 | "向日葵远程控制" |
| 邮件 | 368 | 2 | "收件箱 — Tsinghua" (1 empty) |
| 闪连 VPN | 1 | 1 | "闪连 VPN" |
| WindowManager | 1 | 8 | "Gesture Blocking Overlay" ×8 (window-management overlay helper) |
| ChatGPT Computer Use | no Space | 2 | "Enable ChatGPT with Messages Permissions", "Enable ChatGPT with Calendar Permissions" (permission dialogs) |
| Typora | no Space | 1 | "README.md" |
| WebThumbnailExte | no Space | 1 | "" (0×0 helper window) |
| nsattributedstringagent | no Space | 1 | "" (0×0 helper window) |
| textunderstandin | no Space | 1 | "" (0×0 helper window) |

Counts: 18 app entries, 47 windows. 3 windows are on the current Space (all Claude); 8 carry no Space at all (2 ChatGPT permission dialogs, 1 Claude, 1 微信, Typora, 3 helper windows).

## Method

`cua-driver list_windows` returns every top-level WindowServer window, including off-screen ones; this snapshot was read once and no action was taken. z_index is the stacking order the driver reports; null means stacking was unavailable for that window.