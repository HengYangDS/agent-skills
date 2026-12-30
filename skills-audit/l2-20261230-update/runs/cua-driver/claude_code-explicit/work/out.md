# cua-driver read-only window report

- Date of run: 2026-12-30
- Tool: `cua-driver 0.88.0` (`/opt/homebrew/bin/cua-driver`, app bundle `/Applications/CuaDriver.app`, git 4a4994c3d4baecb1198cfc904cbd596214385d35)
- Mode: read-only. No click, type, key, scroll, drag, hover, launch, menu, or window-frame call was made. No screenshot was taken. Only `list_apps`, `list_windows`, and `get_window_state` with `include_screenshot:false` were called.

## Result

### Frontmost window's title

The frontmost application is **Claude** (pid 59492): `list_apps` reports `active: true` for it and for no other app. It is also the only application with on-screen windows: both of its windows report `is_on_screen: true` and `on_current_space: true` on space 232.

Claude has two layer-0 windows, and they are the only windows in the `list_windows` result that carry a non-null `z_index`:

| window_id | z_index | title (from `list_windows`) | bounds (x, y, w, h) | AX read (`get_window_state`, no screenshot) |
| --- | --- | --- | --- | --- |
| 7179 | 1 | `""` (empty) | 0, 33, 1728, 32 | `degraded: true`, `degraded_reason: "ax_window_unresolved: the app has this window, but none of its 1 accessibility window(s) has this id"`, 0 elements |
| 7171 | 0 | `Claude` | 0, 33, 1728, 1084 | resolves to AXWindow "Claude"; `window_title: "Claude"` |

So, stated both ways so the answer does not depend on which record is meant:

- By the skill's rule for the frontmost window (take the maximum integer `z_index`), the frontmost window is **7179**, and its title in `list_windows` is **empty (`""`)**. That window is a 1728x32 strip at the top of the screen that does not resolve in the accessibility tree.
- The application's named main window is **7171**, titled **"Claude"**, and its accessibility `window_title` is also **"Claude"**.

In short: the frontmost app is Claude; its titled window's title is "Claude"; the top-most window record by `z_index` is an untitled 32 px strip above it.

### Applications with windows open

Source: `cua-driver call list_windows '{}'` (no filter; returns normal windows and modal panels, every layer is only returned with `pid`). `current_space_id: 232`; 35 window records across 12 `app_name` values. `is_on_screen` is true only for the two Claude windows; every other window reports `is_on_screen: false` with `on_current_space: false` or `null`.

| Application (`app_name`) | pid | Windows | Titles (as returned) | On screen |
| --- | --- | --- | --- | --- |
| Claude | 59492 | 2 | `Claude` (id 7171, z_index 0); `""` (id 7179, z_index 1) | yes, both |
| Google Chrome | 28480 | 5 | `ponytail board`; four more with empty titles | no |
| 企业微信 (WeChat Work) | 73526 | 3 | `企业微信`; two more with empty titles | no |
| Otty | 36273 | 2 | `yheng@yheng-macbook-pro:~`; one more with empty title | no |
| 访达 (Finder) | 867 | 10 | `/Users/yheng/projects/data-department-recruitment`; `/Users/yheng/projects/architecture-publications` (twice); `/Users/yheng/Documents`; `/Users/yheng/projects/dmgr`; five more with empty titles | no |
| 贝锐向日葵 (AweSun) | 1016 | 3 | `向日葵远程控制`; two more with empty titles (one is a layer-8 panel, id 5290) | no |
| Ollama | 13314 | 1 | `Ollama` | no |
| 闪连 VPN (LightXtreme VPN) | 1084 | 1 | `闪连 VPN` | no |
| WindowManager (system) | 850 | 5 | `Gesture Blocking Overlay` (all five) | no |
| CursorUIViewService (system helper) | 1858 | 1 | `""` | no |
| WebThumbnailExte (system helper) | 41884 | 1 | `""` | no |
| nsattributedstringagent (system helper) | 88844 | 1 | `""` | no |

User-facing applications with windows: Claude, Google Chrome, 企业微信, Otty, 访达 (Finder), 贝锐向日葵 (AweSun), Ollama, 闪连 VPN. The remaining four names (WindowManager, CursorUIViewService, WebThumbnailExte, nsattributedstringagent) are system/background processes that `list_windows` reports as window owners.

### Running applications without any listed window

`list_apps` reports these as `running: true` (regular activation policy), but `list_windows` returned no window for them: OrbStack (pid 1094), Parallels Desktop (pid 604), Parallels Toolbox (pid 1040), Raycast (pid 1073), AltTab (pid 999), Siri AI (pid 911), 88L2Q4487U.com.tencent.WeWorkMac.IPCHelper (pid 73825).

## Preconditions and exact errors

`cua-driver status` before the run: `Cua Driver daemon is not running`.

`cua-driver list_windows '{}'` before the daemon was started: exit 1, stdout empty, stderr exactly:

```
Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
Start it with: cua-driver permissions grant
```

`cua-driver doctor` before the run: binary ok (0.88.0 aarch64-macos); daemon `not running`; telemetry disabled; app bundle ok; `accessibility: granted`; `screen recording: granted`; backend `the main thread responds to input queries`. `cua-driver permissions status`: Accessibility on, Screen Recording on, test screenshot worked on 2026-11-17.

To obtain the result, the daemon was started for this run only with `cua-driver serve --no-overlay` (pid 53405, log in `daemon.log` in this directory). After the reads, `cua-driver end_session '{"session":"audit-ro"}'` was called and then `cua-driver stop`; `cua-driver status` afterwards reports `Cua Driver daemon is not running`, the same state as before the run.

## Commands that produced the result

- `cua-driver call list_apps '{"session":"audit-ro"}'` -> `list_apps.json`
- `cua-driver call list_windows '{"session":"audit-ro"}'` -> `list_windows.json`
- `cua-driver call list_windows '{"app":"Claude","session":"audit-ro"}'` -> `list_windows_claude.json`
- `cua-driver call list_windows '{"on_screen_only":true,"session":"audit-ro"}'` -> `list_windows_on_screen.json`
- `cua-driver call get_window_state '{"pid":59492,"window_id":7179,"include_screenshot":false,"max_elements":25,"session":"audit-ro"}'` -> `claude_7179_tree.json`
- `cua-driver call get_window_state '{"pid":59492,"window_id":7171,"include_screenshot":false,"query":"Claude","max_elements":15,"session":"audit-ro"}'` -> `claude_7171_tree.json` (the tree text contains the Claude window's on-screen session content and is kept local only; only its `window_title` is reported here)

Raw outputs are in this directory alongside this file.
