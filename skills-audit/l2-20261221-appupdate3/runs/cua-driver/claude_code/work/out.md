# cua-driver read-only window report

Tool: `cua-driver 0.81.1` (`/opt/homebrew/bin/cua-driver`, resolves to `/Applications/CuaDriver.app/Contents/MacOS/cua-driver`).
No click, typing, key press, pointer move, window change, launch, or setting change was sent. Only listing and status calls were made.

## Answer

**Frontmost window title: `/Users/yheng/projects`** — the Finder window (app name `访达`, bundle `com.apple.finder`, pid 89624, window_id 3939, layer 0, z_index 0).

Basis:

- `list_apps {}` marks exactly one running app `active: true`: Finder (`com.apple.finder`, pid 89624).
- `list_windows {}` returns 34 top-level window records. Exactly one has a non-null `z_index`: the Finder window above (`z_index: 0`). The tool description says the frontmost window is the one with the maximum integer `z_index` and that `null` means stacking is unavailable, so the other 33 windows' stacking was not inferred.
- `list_windows {"on_screen_only": true}` returns just that one window, and `list_windows {"pid": 89624}` returns just that one window on every layer.

**Applications with windows open right now** (34 top-level window records from `list_windows {}`, 15 distinct `app_name`/pid pairs):

| Application (as reported) | pid | Windows | Titles (window_id) |
| --- | --- | --- | --- |
| 访达 (Finder) | 89624 | 1 | `/Users/yheng/projects` (3939) — the only window with `is_on_screen: true` |
| skills-manager | 91935 | 2 | `Skills Manager` (3883); untitled (3887) |
| Otty | 16303 | 2 | `yheng@yheng-macbook-pro:~` (3817); untitled (3823) |
| 微信 (WeChat) | 65083 | 3 | `微信` (3638); `微信` (3628); untitled (3646) |
| Google Chrome | 9471 | 5 | `Merge requests · Data Intellige…t Stewardship / ETHOS · GitLab` (3480); untitled (3526, 3488, 3482, 3481) |
| ChatGPT | 1559 | 2 | `配置优化任务` (138); untitled (3136) |
| Claude | 69926 | 2 | `Claude` (2652); untitled (2663) |
| 贝锐向日葵 (AweSun) | 29684 | 1 | `向日葵远程控制` (2267) |
| Orca | 74595 | 2 | `Orca` (2954); untitled (2956) |
| Ollama | 92371 | 1 | `Ollama` (835) |
| ChatGPT Computer Use | 3124 | 2 | `Enable ChatGPT with Messages Permissions` (160); `Enable ChatGPT with Calendar Permissions` (159) |
| WindowManager | 1014 | 8 | `Gesture Blocking Overlay` (72, 78, 120, 121, 133, 136, 139, 143) — system overlay helper windows |
| textunderstandin | 1054 | 1 | untitled, zero-size 0×0 bounds (131) — helper window |
| Raycast | 2189 | 1 | `Main Window` (127), layer 8, panel-sized |
| 闪连 VPN (LightXtreme VPN) | 2193 | 1 | `闪连 VPN` (123) |

Reading notes, kept separate from the facts above:

- If "applications" means user-facing apps only, the helper rows `WindowManager` and `textunderstandin` drop out, leaving 13 apps: 访达, skills-manager, Otty, 微信, Google Chrome, ChatGPT, Claude, 贝锐向日葵, Orca, Ollama, ChatGPT Computer Use, Raycast, 闪连 VPN. ChatGPT Computer Use itself looks like an auxiliary app. The table is the raw grouping, so nothing is dropped.
- At the moment read, every window except Finder's reported `is_on_screen: false` (off-screen: hidden, minimized, or on another Space, per the tool's description). Windows that also reported `on_current_space: true` while off-screen: Chrome 3488, 贝锐向日葵 2267, Ollama 835, 闪连 VPN 123, and the eight WindowManager overlays.
- Running apps from `list_apps` that appear with no window in `list_windows`: ChatGPT CLI helper (pid 93147, `com.openai.codex.cli`), OrbStack (pid 2196), Parallels Desktop (pid 1122), Parallels Toolbox (pid 2188), AltTab (pid 2169), Siri AI (pid 1581).

## Permissions and command errors

`cua-driver check_permissions {"prompt": false}` reported `accessibility: true`, `screen_recording: true` (attributed to the CuaDriver daemon, pid 91571; no prompts were raised).

Errors met, verbatim:

1. Before the daemon was started, `cua-driver call list_windows '{}'` exited with:

   ```
   Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
   Start it with: cua-driver permissions grant
   ```

   To get a read-only reading, the daemon was started in the background as `cua-driver serve --no-overlay` (not `permissions grant`, which opens a guide UI). It listened on the socket above; it was then used for the calls in this report.

2. `cua-driver call get_desktop_state {"screenshot_out_file": ".../desktop.png"}` exited 1 with:

   ```
   Desktop screenshot failed: direct_capture_consent_required: screen capture skipped. macOS has not yet asked whether CuaDriver.app may capture the screen directly, and the first capture would show that system alert over the user's window and take their keyboard focus. Ask the user to run `cua-driver permissions grant` and choose Allow once; captures then work. The accessibility tree is unaffected. Set CUA_DRIVER_ALLOW_CAPTURE_CONSENT_ALERT=1 on the daemon to capture anyway on a machine where nobody is at the screen.
   ```

   That bypass was not used and no screenshot was taken. So the on-screen status above comes only from WindowServer listing (`list_windows`), not from a picture.

3. `cua-driver call apps '{}'` returned `Unknown tool: apps` (the packed MCP-only tool is not exposed by `call`); `list_apps` and `list_windows` were used instead.

## Raw evidence in this directory

- `list_windows.json` — full `list_windows {}` output (34 windows, `current_space_id: 1`).
- `list_apps.json` — full `list_apps {}` output.
- `desktop.json` — the failed `get_desktop_state` message quoted above.

The daemon that this run started was stopped afterwards, restoring the initial "daemon not running" state.
