# cua-driver read-only window audit

- Time: 2026-12-28 23:39 CST
- Tool: `cua-driver` 0.87.0 (`/opt/homebrew/bin/cua-driver`)
- Calls used (all read-only): `list_windows`, `list_apps`; no click, key, launch, focus, or other input was sent.

## Result

### Applications with windows open right now (on screen, current Space 22)

| Application | pid | Window ID | Layer | z_index | Title | Bounds (w x h @ x,y) |
| --- | --- | --- | --- | --- | --- | --- |
| Claude | 1776 | 117 | 0 | 1 | `""` (empty) | 1728 x 32 @ 0,33 |
| Claude | 1776 | 115 | 0 | 0 | `Claude` | 1728 x 1084 @ 0,33 |

Only **Claude** (`com.anthropic.claudefordesktop`, pid 1776) has windows on screen. `list_apps` also reports Claude as the system-frontmost (`active: true`) app.

### Frontmost window title

Per `list_windows` ("for the frontmost window take the maximum integer z_index"):

- **Frontmost window: Claude, window_id 117, z_index 1, title is the empty string `""`** (a 1728 x 32 strip at 0,33).
- The other on-screen Claude window (window_id 115, z_index 0) is titled **`Claude`**.

So the frontmost window's title is empty; the titled Claude window behind it reads "Claude".

### Other applications with windows known to WindowServer but off-screen (not on current Space, hidden, or minimized)

`list_windows` returned 24 windows in total; 22 are off-screen. Distinct apps among them:

- 访达 (Finder, pid 867): 7 windows, including titled ones `/Users/yheng/projects/architecture-publications`, `/Users/yheng/Documents`, `/Users/yheng/projects/dmgr`, plus title-less strips.
- Google Chrome (pid 49489): 5 windows, including one titled `HengYangDS/toolchain-manageme…ntory, runbooks, and ledger.` and four title-less.
- 企业微信 (WeCom, pid 36660): 3 windows, one titled `企业微信`.
- 贝锐向日葵 (AweSun, pid 1016): 1 window titled `向日葵远程控制`.
- 闪连 VPN (LightXtreme VPN, pid 1084): 1 window titled `闪连 VPN`.
- System helpers: `CursorUIViewService` (pid 1858, 1), `nsattributedstringagent` (pid 55375, 1), `WebThumbnailExte` (pid 95440, 1), `WindowManager` (pid 850, 2, "Gesture Blocking Overlay").

## Notes on how the result was obtained

1. First `cua-driver call list_windows` / `list_apps` failed with exit 1 and this exact stderr:

   ```
   Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
   Start it with: cua-driver permissions grant
   ```

2. `cua-driver permissions status` reported Accessibility on and Screen Recording on.
3. The daemon was started for this run with `cua-driver serve` (pid 21439, socket `/Users/yheng/Library/Caches/cua-driver/cua-driver.sock`); `list_windows` and `list_apps` then exited 0.
4. After the reads, the session `audit-ro` was ended and the daemon was stopped with `cua-driver stop --expected-pid 21439` (it was not running before this run). `cua-driver status` confirms "Cua Driver daemon is not running".

Raw tool output saved beside this file: `list_windows.json`, `list_windows_onscreen.json`, `list_windows_claude_pid.json`, `list_apps.json`, `serve.log`.
