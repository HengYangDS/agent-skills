# Read-only cua-driver window report

Read at 2026-12-25 10:13 CST via `cua-driver call list_windows '{}'` (current_space_id 26; no clicks, focus changes, or input).

## Applications with windows open

All apps returned by list_windows (top-level windows WindowServer knows, including off-screen/minimized/other-Space windows), 18 windows total:

| Application | PID | Windows | On screen now | Titles |
|---|---:|---:|---:|---|
| WindowManager | 835 | 6 | 0 | "App Icon Window" x3, "Gesture Blocking Overlay" x3 |
| Claude | 2020 | 2 | 2 | "" (window 101), "Claude" (window 98) |
| UserNotificationCenter | 2868 | 2 | 1 | "" (windows 468 and 467) |
| 贝锐向日葵 | 1011 | 2 | 0 | "" (window 76), "向日葵远程控制" (window 75) |
| 系统设置 | 89522 | 1 | 0 | "登录项" |
| Ollama | 1912 | 1 | 0 | "Ollama" |
| Raycast | 1061 | 1 | 0 | "Main Window" |
| 闪连 VPN | 1067 | 1 | 0 | "闪连 VPN" |
| WebThumbnailExte | 89594 | 1 | 0 | "" |
| nsattributedstringagent | 32488 | 1 | 0 | "" |

On-screen right now (on the current Space): Claude (2 windows) and UserNotificationCenter (1 window, layer 8 panel).

## Frontmost window

Per cua-driver's rule (maximum integer z_index; null z_index not used to infer order):

- Application: UserNotificationCenter (pid 2868)
- window_id: 468, layer 8, is_on_screen: true, bounds 410x342 at x=659, y=147
- Title: "" (empty; the window has no title)

Only three windows carried an integer z_index: UserNotificationCenter 468 (z=2, title ""), Claude 101 (z=1, title ""), Claude 98 (z=0, title "Claude"). So the frontmost titled app window is Claude's window 98, titled "Claude".

## Notes

- list_windows succeeded. A later `cua-driver call list_apps '{}'` returned: "Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically. Start it with: cua-driver permissions grant" — so list_apps was not obtained; it was not needed for this report.
