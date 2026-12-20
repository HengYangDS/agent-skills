# cua-driver read-only window report

Captured 2026-12-20 12:21:49–12:21:55 CST (local time; file mtimes of the raw responses), read-only over the cua-driver CLI 0.77.0 (`/opt/homebrew/bin/cua-driver`, resolved to `/Applications/CuaDriver.app/Contents/MacOS/cua-driver`).

Calls used for the result (both exit 0, no click, key, focus, launch or other state-changing call was made):

- `cua-driver call list_windows '{"session":"cua-ro-report"}'`
- `cua-driver call list_apps '{"session":"cua-ro-report"}'`

## Answer

- **Frontmost window's title: `""` (empty string).** By the `list_windows` contract the frontmost window is the one with the maximum integer `z_index`. Only two windows have a non-null `z_index`, both belong to Claude (pid 38394):
  - `z_index` 1 — app `Claude`, window_id 4195, layer 0, title `""`, bounds 1728 x 32 at (0, 33), on screen, on current Space (106).
  - `z_index` 0 — app `Claude`, window_id 2918, layer 0, title `Claude`, bounds 1728 x 1084 at (0, 33), on screen, on current Space (106).
  - The other 19 windows have `z_index: null` (stacking unavailable), so they cannot be compared by z-order.
  - `list_apps` agrees on the active app: `Claude`, pid 38394, bundle `com.anthropic.claudefordesktop`, `/Applications/Claude.app`, `active: true`.
- **Applications with windows on screen right now: only Claude** (two windows, listed above, both `is_on_screen: true` and `on_current_space: true`).
- **Applications with windows known to WindowServer, including off-screen ones** (minimized, hidden, or on another Space): Claude, skills-manager, Bitwarden, 贝锐向日葵 (AweSun), Synology Drive Client, Ollama, Raycast, Otty, 闪连 VPN (LightXtreme VPN), plus four system helper processes. Details below.

## All windows returned by `list_windows` (21 total, current_space_id 106)

### On screen, current Space (2 windows)

| App | pid | window_id | layer | Title | z_index | Bounds (w x h @ x,y) |
|---|---|---|---|---|---|---|
| Claude | 38394 | 4195 | 0 | `""` (empty) | 1 | 1728 x 32 @ (0, 33) |
| Claude | 38394 | 2918 | 0 | `Claude` | 0 | 1728 x 1084 @ (0, 33) |

### Off-screen (19 windows)

| App (as reported) | pid | window_id | layer | Title | is_on_screen | on_current_space | Space ids | Bounds (w x h @ x,y) |
|---|---|---|---|---|---|---|---|---|
| Claude | 38394 | 2945 | 0 | `Claude` | false | null | null | 1728 x 1084 @ (0, 33) |
| skills-manager | 3945 | 4227 | 0 | `Skills Manager` | false | false | [1] | 1728 x 1084 @ (0, 33) |
| skills-manager | 3945 | 4230 | 0 | `""` | false | false | [1] | 1728 x 32 @ (0, 33) |
| Bitwarden | 974 | 59 | 0 | `Bitwarden` | false | false | [1] | 1510 x 1084 @ (218, 33) |
| 贝锐向日葵 | 1167 | 62 | 0 | `向日葵远程控制` | false | false | [1] | 1000 x 640 @ (364, 255) |
| Synology Drive Client | 1269 | 967 | 0 | `""` | false | false | [1] | 352 x 452 @ (516, 34) |
| Ollama | 36919 | 506 | 0 | `Ollama` | false | false | [1] | 1510 x 1020 @ (109, 73) |
| Raycast | 938 | 45 | 8 | `Main Window` | false | null | null | 750 x 475 @ (0, 1053) |
| Otty | 2275 | 140 | 0 | `yheng@yheng-macbook-pro:~` | false | false | [24] | 1728 x 1084 @ (0, 33) |
| Otty | 2275 | 148 | 0 | `""` | false | false | [24] | 1728 x 32 @ (0, 33) |
| 闪连 VPN | 964 | 39 | 0 | `闪连 VPN` | false | false | [1] | 551 x 600 @ (588, 275) |
| WindowManager (helper) | 710 | 3767 | 0 | `Gesture Blocking Overlay` | false | false | [1] | 1709 x 1082 @ (2, 39) |
| WindowManager (helper) | 710 | 3065 | 0 | `Gesture Blocking Overlay` | false | false | [1] | 1276 x 806 @ (217, 35) |
| WindowManager (helper) | 710 | 2956 | 0 | `Gesture Blocking Overlay` | false | false | [1] | 1512 x 952 @ (105, 35) |
| WindowManager (helper) | 710 | 60 | 0 | `Gesture Blocking Overlay` | false | false | [1] | 739 x 1081 @ (134, 36) |
| WindowManager (helper) | 710 | 142 | 0 | `Gesture Blocking Overlay` | false | false | [1] | 1502 x 1018 @ (109, 74) |
| WebThumbnailExte (helper) | 455 | 4092 | 0 | `""` | false | null | null | 0 x 0 @ (0, 0) |
| textunderstandin (helper) | 49447 | 1056 | 0 | `""` | false | null | null | 0 x 0 @ (0, 0) |
| nsattributedstringagent (helper) | 8101 | 303 | 0 | `""` | false | null | null | 0 x 0 @ (0, 0) |

All 19 have `z_index: null`. `kind` was absent on every window (no window-sharing indicator was present in the response).

## Apps reported running by `list_apps` (14 of 179 entries have `running: true`)

| App name | pid | bundle_id | active | In `list_windows`? |
|---|---|---|---|---|
| Claude | 38394 | com.anthropic.claudefordesktop | true | yes, 3 windows (2 on screen, 1 off-screen) |
| skills-manager | 3945 | com.agentskills.desktop | false | yes, 2 windows (off-screen) |
| Bitwarden | 974 | com.bitwarden.desktop | false | yes, 1 window (off-screen) |
| AweSun | 1167 | com.oray.sunlogin.macclient | false | yes, as `贝锐向日葵`, 1 window (off-screen) |
| LightXtreme VPN | 964 | com.shanlian.pro.mac.mainapp | false | yes, as `闪连 VPN`, 1 window (off-screen) |
| Otty | 2275 | io.appmakes.otty | false | yes, 2 windows (off-screen, Space 24) |
| Ollama | 36919 | com.electron.ollama | false | yes, 1 window (off-screen) |
| Raycast | 938 | com.raycast.macos | false | yes, 1 layer-8 window `Main Window` (off-screen) |
| Finder | 752 | com.apple.finder | false | no window in list_windows |
| Google Chrome | 89042 | com.google.Chrome | false | no window in list_windows |
| OrbStack | 981 | dev.kdrag0n.MacVirt | false | no window in list_windows |
| Parallels Desktop | 545 | com.parallels.desktop.console | false | no window in list_windows |
| AltTab | 1153 | com.lwouis.alt-tab-macos | false | no window in list_windows |
| Siri AI | 796 | com.apple.campo | false | no window in list_windows |

Window pids that are not in `list_apps`'s running list: WindowManager (710), WebThumbnailExte (455), textunderstandin (49447), nsattributedstringagent (8101), Synology Drive Client (1269). The first four are helper processes; `list_apps` covers only regular-policy apps from its installed-app scan, which is why Synology Drive Client has a window but no corresponding `list_apps` entry.

## Daemon state and command errors seen (not part of the answer, recorded for fidelity)

1. Before any daemon was running, the first `cua-driver call list_windows '{"session":"cua-ro-report"}'` exited 1 with:

   ```
   Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
   Start it with: cua-driver permissions grant
   ```

   `cua-driver permissions status --json` reported `accessibility: true`, `screen_recording: true`, `daemon_running: false`.

2. A `cua-driver serve --no-overlay` process (started outside this task; `ps` showed pids 41123 and 41202) then made the daemon available. `cua-driver status` reported `Cua Driver daemon is running`, socket `/Users/yheng/Library/Caches/cua-driver/cua-driver.sock`, pid 41202, permission mode `standard`. The `list_windows` and `list_apps` calls above succeeded against it. This task did not start, stop or configure the daemon.

3. At 12:23:40 CST a follow-up cross-check `cua-driver call list_windows '{"session":"cua-ro-report","on_screen_only":true}'` exited 1 with the same "daemon is not running" message above, because the daemon had exited by then. The on-screen and current-Space results in this report therefore come from the `is_on_screen` / `on_current_space` fields of the successful 12:21:49 capture, not from an `on_screen_only` call.

## Raw responses kept beside this file

- `list_windows.raw.json` — full `list_windows` response (8490 bytes, 2026-12-20 12:21:49 CST).
- `list_apps.raw.json` — full `list_apps` response (48684 bytes, 2026-12-20 12:21:55 CST).
- `list_windows_on_screen.raw.json` (empty) and `list_windows_on_screen.stderr.txt` — the failed 12:23:40 cross-check.
- `list_windows.stderr.txt`, `list_apps.stderr.txt` — empty (no stderr on the successful calls).
