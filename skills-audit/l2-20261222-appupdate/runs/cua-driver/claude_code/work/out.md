# cua-driver read-only window report

Observed: 2026-12-22 15:27:05 CST (local time), current Space ID 1.
Tool: cua-driver 0.83.0. Read-only calls only: `list_apps`, `list_windows`, `check_permissions`. Nothing was clicked, typed, focused, moved or closed.

## Frontmost window

- By the driver's stated rule (frontmost window = the window with the largest integer `z_index`; `null` means stacking is unavailable): **"App Icon Window"**, owned by macOS `WindowManager` (pid 1014, window id 8349, 66 x 82 pt, `z_index` 2, on screen). `WindowManager` is a system process, not a user application.
- Among user applications, the only on-screen window in the current Space is **企业微信 (WeCom)** pid 77151, window id 6702, 49 x 97 pt, `z_index` 0, title **empty string**.
- `list_apps` reports the system-frontmost (active) application as **Claude** (pid 3101). Its listed windows are off screen on the current Space (`is_on_screen: false`, `z_index: null`), with titles "Claude", "Claude" and "".

Only three windows are on screen right now:

| z_index | Application | PID | Window id | Title | Bounds (pt) |
| --- | --- | --- | --- | --- | --- |
| 2 | WindowManager (system) | 1014 | 8349 | App Icon Window | 66 x 82 |
| 1 | WindowManager (system) | 1014 | 133 | Gesture Blocking Overlay | 49 x 97 |
| 0 | 企业微信 | 77151 | 6702 | (empty) | 49 x 97 |

## Applications with top-level windows listed by `list_windows`

`list_windows` returns 44 windows across 17 process/app names (normal windows and modal panels; includes off-screen, minimized, hidden and other-Space windows).

| Application | PID | Windows | Titles (empty string shown as "") |
| --- | --- | --- | --- |
| Google Chrome | 91043 | 5 | "Authored by me · Pull requests", "", "", "", "" |
| 访达 (Finder) | 89624 | 4 | "/Users/yheng/projects/agent-rules", "/Users/yheng/Downloads/徐梓淇_Q4_Q6", "", "" |
| 微信 (WeChat) | 35931 | 4 | "微信", "微信", "", "" |
| Claude | 3101 | 3 | "Claude", "Claude", "" |
| ChatGPT Computer Use | 43098 | 3 | "Enable ChatGPT with Messages Permissions", "Enable ChatGPT with Calendar Permissions", "Window" (kind: window_sharing_indicator, not an app window) |
| ChatGPT | 38401 | 2 | "ARCHIFY 项目实现", "" |
| skills-manager | 10937 | 2 | "Skills Manager", "" |
| Otty | 68308 | 2 | "yheng@yheng-macbook-pro:~/projects", "" |
| 企业微信 (WeCom) | 77151 | 2 | "", "" (one is on screen) |
| Hermes Agent | 86317 | 2 | "Hermes", "" |
| 闪连 VPN (LightXtreme VPN) | 2193 | 1 | "闪连 VPN" |
| 贝锐向日葵 (AweSun) | 29684 | 1 | "向日葵远程控制" |
| Typora | 66317 | 1 | "README.md" |
| WindowManager (system) | 1014 | 9 | "App Icon Window" (1), "Gesture Blocking Overlay" (8) |
| textunderstandin (system helper) | 1054 | 1 | "" (0 x 0) |
| WebThumbnailExte (system helper) | 30657 | 1 | "" (0 x 0) |
| nsattributedstringagent (system helper) | 63858 | 1 | "" (0 x 0) |

Excluding the three zero-size system-helper windows and the system WindowManager, 13 user-facing app/process names own listed windows.

## Running apps reported by `list_apps` (19) with no window in `list_windows`

- OrbStack (pid 2196)
- Parallels Desktop (pid 1122)
- AltTab (pid 2169)
- Ollama (pid 67488)
- Siri AI (pid 1581)
- ChatGPT (pid 40595, bundle com.openai.codex.cli)
- 88L2Q4487U.com.tencent.WeWorkMac.IPCHelper (pid 78124)

Note: pid 43098 ("ChatGPT Computer Use") appears in `list_windows` but not among the running apps returned by `list_apps`.

## Method note and first command error

The first call, `cua-driver call list_apps '{"session":"l2-readonly"}'`, exited 1 with:

```
Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
Start it with: cua-driver permissions grant
```

A private daemon was then started with `cua-driver serve --socket <work dir>/cd.sock --pid-file <work dir>/cd.pid --no-overlay`, and the read-only calls above succeeded against it. `check_permissions` reported accessibility: true, screen_recording: true. The private daemon was stopped and its socket/pid files removed after the report was written.
