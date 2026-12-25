# cua-driver read-only window report

Observed 2026-12-25 10:07–10:11 CST (UTC+08:00) on macOS (Darwin 27.3.0), cua-driver 0.85.0.
Only read-only cua-driver calls were used: `list_windows`, `list_apps`, `check_permissions`, and bounded `get_window_state` reads. No click, type, focus, launch, move or scroll action was sent.

## Frontmost window

cua-driver's rule for `list_windows` is that the frontmost window is the one with the highest integer `z_index`.

- Highest `z_index` is **2**: `UserNotificationCenter` (pid 2868), window_id 468, layer 8 (a system panel), on screen, bounds 410x342 at (659,147). Its **title is empty (`""`)**.
- Next is `z_index` 1: `Claude` (pid 2020), window_id 101, layer 0, on screen, bounds 1728x32 at (0,33), title empty (`""`).
- Next is `z_index` 0: `Claude` (pid 2020), window_id 98, layer 0, on screen, bounds 1728x1084 at (0,33), title **"Claude"**.

So by cua-driver's `z_index` rule the frontmost window's title is empty (an untitled `UserNotificationCenter` panel). Among regular layer-0 application windows, the top window is Claude's untitled 32px strip (window 101); the topmost titled application window is **"Claude"** (window 98). `list_apps` reported no active application (`active: []` for all entries).

## Applications with windows open

Final `list_windows` read at 2026-12-25 10:11:13 CST: 19 window records, current_space_id 26.

### On screen, on the current Space

| Application | PID | Window ID | Layer | z_index | Title | Bounds (x, y, w, h) |
| --- | --- | --- | --- | --- | --- | --- |
| UserNotificationCenter | 2868 | 468 | 8 | 2 | `""` (empty) | 659, 147, 410, 342 |
| Claude | 2020 | 101 | 0 | 1 | `""` (empty) | 0, 33, 1728, 32 |
| Claude | 2020 | 98 | 0 | 0 | Claude | 0, 33, 1728, 1084 |

### Off screen (not on current Space, minimized or hidden; `z_index` null)

| Application (as reported) | PID | Window ID | Layer | Title | Bounds (x, y, w, h) |
| --- | --- | --- | --- | --- | --- |
| 贝锐向日葵 (AweSun) | 1011 | 75 | 0 | 向日葵远程控制 | 364, 255, 1000, 640 |
| 贝锐向日葵 (AweSun) | 1011 | 76 | 0 | `""` (empty) | 15, 370, 68, 102 |
| 闪连 VPN (LightXtreme VPN) | 1067 | 49 | 0 | 闪连 VPN | 15, 496, 63, 97 |
| Ollama | 1912 | 82 | 0 | Ollama | 218, 73, 1510, 1020 |
| 系统设置 (System Settings) | 89522 | 364 | 0 | 登录项 | 15, 619, 75, 161 |
| Google Chrome for Testing | 58235 | 472 | 0 | about:blank | 0, 1116, 756, 556 |
| Raycast | 1061 | 47 | 8 | Main Window | 0, 1053, 750, 475 |
| UserNotificationCenter | 2868 | 467 | 8 | `""` (empty) | 734, 222, 260, 192 |
| WindowManager (helper) | 835 | 433 | 0 | App Icon Window | -7, 735, 66, 82 |
| WindowManager (helper) | 835 | 205 | 0 | App Icon Window | -7, 423, 66, 82 |
| WindowManager (helper) | 835 | 199 | 0 | App Icon Window | -7, 549, 66, 82 |
| WindowManager (helper) | 835 | 88 | 0 | Gesture Blocking Overlay | 15, 370, 68, 102 |
| WindowManager (helper) | 835 | 68 | 0 | Gesture Blocking Overlay | 15, 496, 63, 97 |
| WindowManager (helper) | 835 | 204 | 0 | Gesture Blocking Overlay | 15, 619, 75, 161 |
| nsattributedstringagent (helper) | 32488 | 334 | 0 | `""` (empty) | 0, 0, 0, 0 |
| WebThumbnailExte (helper) | 89594 | 239 | 0 | `""` (empty) | 0, 0, 0, 0 |

### Applications that have windows

- Regular applications: **Claude**, **贝锐向日葵 / AweSun**, **闪连 VPN / LightXtreme VPN**, **Ollama**, **系统设置 / System Settings**, **Raycast**, **Google Chrome for Testing**.
- System agents and helpers that also returned windows: **UserNotificationCenter**, **WindowManager**, **nsattributedstringagent**, **WebThumbnailExte**.

### Running applications with no window in the final `list_windows` read

From `list_apps` at 10:11:24 CST: Finder (pid 871), Google Chrome (pid 2819), OrbStack (pid 1080), Otty (pid 2173), Parallels Desktop (pid 610), AltTab (pid 995), Siri AI (pid 920).

## Notes on the run

- The first `cua-driver call list_windows` at 10:07:43 CST succeeded after the daemon was started for this run. Before that, the daemon was not running; `cua-driver call list_windows` exited 1 with: `Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. \`call\` does not start it automatically.` `cua-driver permissions status --json` reported accessibility true, screen_recording true, input_monitoring true.
- The window list changed during the run: Google Chrome for Testing (pid 58235, window 472, "about:blank") was absent from the 10:07:43 read and present in the 10:11:13 read. The table above is the 10:11:13 snapshot.
- A desktop screenshot was attempted read-only and refused with `direct_capture_consent_required`; no capture was forced and the window listing does not depend on it.
