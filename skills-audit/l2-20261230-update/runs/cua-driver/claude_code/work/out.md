# cua-driver read-only window report

Date of run: 2026-12-30 (host local date)

## Commands run (all read-only, no clicks, no state changes)

| Command | Exit code | stderr |
| --- | --- | --- |
| `cua-driver call list_windows '{}'` | 0 | empty |
| `cua-driver call list_apps '{}'` | 0 | empty |

Raw outputs are saved next to this file as `list_windows.json` and `list_apps.json`.
No permission or command error occurred. (`cua-driver status` reported "Cua Driver daemon is not running" before the calls; `cua-driver call` worked anyway.)

## Frontmost window

- Frontmost application: **Claude** (pid 59492, bundle `com.anthropic.claudefordesktop`); `list_apps` reports `active: true` for it and for no other app.
- Frontmost window per `list_windows`' own rule (take the maximum integer `z_index`): **window_id 7179, title `""` (empty)**, bounds 1728 x 32 at (0, 33), layer 0, on screen, on the current Space (232), `z_index` 1.
- The other on-screen Claude window is window_id 7171, title **`Claude`**, bounds 1728 x 1084 at (0, 33), layer 0, `z_index` 0.
- These two are the only windows in the list with `is_on_screen: true`, and the only two with a non-null `z_index`.

So: the frontmost app is Claude; the window with the highest z_index has an empty title, and the Claude main window titled "Claude" is right beneath it.

## Applications with windows open right now

### On screen, on the current Space (232)

| App | pid | Windows on screen | Titles |
| --- | --- | --- | --- |
| Claude | 59492 | 2 | `""` (untitled, 1728x32 strip, z_index 1); `Claude` (1728x1084, z_index 0) |

No other application has an on-screen window.

### Applications that have top-level windows known to WindowServer, but none on screen (other Space, minimized or hidden)

| App | pid | Windows listed | Non-empty titles |
| --- | --- | --- | --- |
| Google Chrome | 28480 | 5 | `Created by me · Issues` (4 other windows have empty titles) |
| Otty | 36273 | 2 | `yheng@yheng-macbook-pro:~` |
| Finder (shown as 访达) | 867 | 10 | `/Users/yheng/projects/architecture-publications` (twice), `/Users/yheng/projects/data-department-recruitment`, `/Users/yheng/projects/dmgr`, `/Users/yheng/Documents`; 5 untitled |
| Ollama | 13314 | 1 | `Ollama` |
| AweSun (shown as 贝锐向日葵) | 1016 | 3 | `向日葵远程控制`; the other two untitled (one is layer 8) |
| LightXtreme VPN (shown as 闪连 VPN) | 1084 | 1 | `闪连 VPN` |

### Window-owning system helper processes in the list (not regular apps)

| Process | pid | Windows listed | Titles |
| --- | --- | --- | --- |
| WindowManager | 850 | 5 | `Gesture Blocking Overlay` (x5) |
| CursorUIViewService | 1858 | 1 | untitled |
| WebThumbnailExte | 41884 | 1 | untitled |
| nsattributedstringagent | 88844 | 1 | untitled |

### Running regular apps that have no window in the `list_windows` output

OrbStack (1094), Parallels Desktop (604), Parallels Toolbox (1040), Raycast (1073), AltTab (999), Siri AI (911). These are reported `running: true` by `list_apps` but own no layer-0/layer-8 window in `list_windows`.

## Notes on how the list was filtered

- `list_windows` without `pid` returns layer-0 windows and visible modal layer-8 panels; layer values present in the output were 0 and 8.
- `list_apps` reported 13 running processes; 7 of them have windows in `list_windows` (Claude, Chrome, Otty, Finder, Ollama, AweSun, LightXtreme VPN).
- `z_index` was `null` for every window except the two on-screen Claude windows, so no other stacking order can be inferred.
