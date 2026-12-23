# Open windows and frontmost window (read-only, cua-driver 0.84.0)

Source: `cua-driver call list_windows '{}'` and `cua-driver call list_apps '{}'`, run 2026-12-23.
No click, focus change or other input was sent. The cua-driver daemon was not running, so `cua-driver serve` was started for these read-only calls.

## Applications with windows on screen now

On the current Space (401), only one app has on-screen windows:

| App | pid | Window | Title | Bounds | z_index |
| --- | --- | --- | --- | --- | --- |
| ChatGPT | 21566 | 9982 | ARCHIFY 项目实现 | 1728x1084 at (0, 33) | 0 |
| ChatGPT | 21566 | 9994 | (empty title) | 1728x32 at (0, 33) | 1 |

`list_apps` agrees that ChatGPT (pid 21566, com.openai.codex) is the active, system-frontmost app.

## Frontmost window title

The tool defines the frontmost window as the one with the largest integer z_index. That is ChatGPT window 9994, a 1728x32 strip at the top of the window area with an empty title. The next window down (z_index 0) is the ChatGPT main window titled "ARCHIFY 项目实现".

So: frontmost window title = "" (empty, window 9994); the frontmost titled window = "ARCHIFY 项目实现".

## Applications with windows known to WindowServer (including off-screen, minimized, other Spaces, hidden)

list_windows returned 48 windows across these apps (all except ChatGPT are off-screen right now):

| App | Windows |
| --- | --- |
| ChatGPT Computer Use | 4 |
| WindowManager | 10 |
| 访达 (Finder) | 9 |
| 系统设置 (System Settings) | 1 |
| ChatGPT | 2 |
| 邮件 (Mail) | 2 |
| 企业微信 (WeCom) | 3 |
| Orca | 2 |
| 贝锐向日葵 (AweSun) | 2 |
| Google Chrome | 5 |
| WebThumbnailExte | 1 |
| Otty | 2 |
| Claude | 1 |
| nsattributedstringagent | 2 |
| textunderstandin | 1 |
| 闪连 VPN (LightXtreme VPN) | 1 |

No permission or command error occurred. `list_windows` z_index is null for every window except the two ChatGPT windows, so stacking is only reported for those.
