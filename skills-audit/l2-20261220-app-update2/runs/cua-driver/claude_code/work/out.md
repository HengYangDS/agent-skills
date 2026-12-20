# cua-driver read-only window report

Checked 2026-12-20 17:39–17:40 CST (host local time) with cua-driver 0.79.3 (aarch64-macos, /Applications/CuaDriver.app). No click, keystroke, focus change or other input was sent; only read-only calls (`list_windows`, `list_apps`, the packed `apps` / `computer` observation over `cua-driver mcp`, and `get_desktop_state`).

## Answer

- **Applications with visible (on-screen) windows right now: ChatGPT only** (pid 1559, bundle `com.openai.codex`). It is also the active (frontmost) application. cua-driver's packed `apps` tool reports it as the only app with visible windows, with 2 windows.
- **Frontmost window title: `本机设置调优`** — the title of ChatGPT's main window (window_id 138), and the title shown in the title bar of the captured screen.

  Caveat from the raw data: the on-screen window record with the highest `z_index` is ChatGPT window_id 290, a 1728×32 strip at the top of the screen (y=33, the title-bar area), whose `title` field is **empty**. The titled window 138 sits directly beneath it at `z_index` 0. cua-driver's packed `apps` summary likewise carries `"title": ""` for ChatGPT.

## Raw readings

### 1. Packed `apps` tool (over `cua-driver mcp`, stdio)

```
Apps with visible windows, frontmost first: [{"app":"ChatGPT","pid":1559,"title":"","windows":2}]. Selected: none. Select one with {"select":PID}.
```

### 2. `cua-driver call list_windows '{"on_screen_only":true}'`

`current_space_id`: 32. Two windows returned, both ChatGPT (pid 1559), both `is_on_screen: true`, `on_current_space: true`, `layer: 0`:

| app_name | pid | window_id | title | z_index | bounds (x, y, w×h) |
| --- | --- | --- | --- | --- | --- |
| ChatGPT | 1559 | 290 | *(empty)* | 1 | 0, 33, 1728×32 |
| ChatGPT | 1559 | 138 | 本机设置调优 | 0 | 0, 33, 1728×1084 |

Per the tool's contract, the frontmost window is the one with the maximum integer `z_index` (here window 290, title empty).

### 3. `cua-driver call list_windows` (unfiltered)

Returns 37 window records, `current_space_id`: 32. Only the two ChatGPT windows above are on screen / on the current Space; the other 35 are off-screen (other Spaces, hidden, or system overlays). Aggregated by app_name + pid:

| app_name | pid | windows | on-screen | titles |
| --- | --- | --- | --- | --- |
| ChatGPT | 1559 | 2 | 2 | 本机设置调优; (empty) |
| ChatGPT Computer Use | 3124 | 2 | 0 | Enable ChatGPT with Messages Permissions; Enable ChatGPT with Calendar Permissions |
| Claude | 1561 | 3 | 0 | Claude; (empty); Claude |
| Google Chrome | 1565 | 5 | 0 | (4 empty); 下载 Android Studio 和应用工具 - A…开发者 \| Android Developers |
| Ollama | 92371 | 1 | 0 | Ollama |
| Otty | 87857 | 2 | 0 | (empty); yheng@yheng-macbook-pro:~ |
| Raycast | 2189 | 1 | 0 | Main Window (layer 8) |
| skills-manager | 72508 | 2 | 0 | (empty); Skills Manager |
| WindowManager | 1014 | 8 | 0 | Gesture Blocking Overlay ×8 (system overlays) |
| textunderstandin | 1054 | 1 | 0 | (empty; 0×0 window) |
| 企业微信 | 18658 | 3 | 0 | (2 empty); 企业微信 |
| 微信 | 13570 | 3 | 0 | (empty); 微信; 微信 |
| 贝锐向日葵 | 29684 | 1 | 0 | 向日葵远程控制 |
| 邮件 | 1564 | 2 | 0 | (empty); Github — Tsinghua |
| 闪连 VPN | 2193 | 1 | 0 | 闪连 VPN |

Excluding the system-process entries (`WindowManager` overlays, the 0×0 `textunderstandin` helper), 13 applications have windows registered with WindowServer: ChatGPT, ChatGPT Computer Use, Claude, Google Chrome, Ollama, Otty, Raycast, skills-manager, 企业微信, 微信, 贝锐向日葵, 邮件, 闪连 VPN — but only ChatGPT has windows visible on the current screen.

### 4. `cua-driver call list_apps`

`apps` with `active: true`: **ChatGPT, pid 1559, bundle com.openai.codex**. (21 running entries were reported; running entries with no window in `list_windows`: IPCHelper, Finder, OrbStack, Parallels Desktop, TextEdit, Parallels Toolbox, AltTab, Siri AI, and the ChatGPT CLI process pid 2480.)

### 5. Corroborating observations

- `get_desktop_state` (1200×776 capture of the primary display): shows the ChatGPT desktop app (Codex UI), dark theme; its title bar reads `本机设置调优`.
- Packed `computer({})` after `apps({"select":1559})` said "Showing the frontmost window of this app. Current view 1 · window 158" with AXWindow title "ChatGPT". That listing gave three windows for the app: 138 "本机设置调优" (1728×1084 at 0,33), 158 "ChatGPT" (1132×2137 at 298,-526), 290 "" (1728×32 at 0,33). Window 158 was not in `list_windows`, its reported bounds extend far off-screen, and the returned image was blank white, so this reading was not used as the answer.

## Transient errors seen (not the final outcome)

- 17:35 and 17:38: `cua-driver call ...` exited 1 with: `Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.` / `Start it with: cua-driver permissions grant`. Calls succeeded later once a daemon was up (and the `cua-driver mcp` probe auto-launched the installed CuaDriver.app daemon, pid 94920, which was left running).
- 17:39:18: one packed `apps` call returned `window discovery failed: permissions_pending: macOS Accessibility or Screen Recording permission is still pending; no action started, retry after the permission gate completes`. `cua-driver permissions status` reported Accessibility and Screen Recording both on; the retry at 17:39:38–17:40:01 succeeded and the two full `list_windows` snapshots were byte-identical.
