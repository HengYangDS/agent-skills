# cua-driver read-only window report

## Result

Snapshot taken 2026-12-29 14:23:32 CST with `cua-driver` 0.87.0 (`/opt/homebrew/bin/cua-driver`), session label `l2-cua-readonly`. No clicks, keystrokes, focus changes or other input were sent; only `list_windows` and `list_apps` were called. Both calls succeeded with exit code 0; there was no permission or command error.

- Current Space at read time: `60` (`current_space_id` from `list_windows`).
- System-frontmost app at read time (`list_apps`, `active: true`): **Google Chrome** (pid 49489).
- **Frontmost window by the tool's rule (maximum integer `z_index`):** Google Chrome, `window_id` 1513, `z_index` 3, layer 0, on-screen, 1728x41 at (0, 33). Its title is the empty string `""`. `list_windows` tags this entry `kind: "passive_popup"` (a nonmodal popup, which the tool says to skip when choosing an input window).
- **Topmost window with a non-empty title:** Google Chrome, `window_id` 1511, `z_index` 0, layer 0, on-screen, 1728x996 at (0, 121), title **`DMXAPI令牌日志查询工具（含API）`**. Between it and the popup sits one more Chrome window, `window_id` 1517, `z_index` 1, title `""` (1728x124 at (0, 33), not tagged as a popup).

So: the literal frontmost entry has an empty title; the frontmost titled window is Chrome's `DMXAPI令牌日志查询工具（含API）`.

## Applications with windows open

`list_windows` without a filter returned 37 top-level windows (all layer 0; the tool returns normal windows and panel-sized layer-8 modals) across 13 app names. Only Google Chrome had windows on-screen on the current Space; every other entry was reported `is_on_screen: false` and `on_current_space: false` (on another Space or hidden). "Window" here is what WindowServer reports, so it includes small helper, overlay and untitled chrome windows, not only user-facing main windows.

| App (as reported) | pid | Windows | On-screen | Window titles reported |
| --- | --- | --- | --- | --- |
| Google Chrome | 49489 | 4 | 4 | `DMXAPI令牌日志查询工具（含API）` (wid 1511, z 0); `""` x3 (wid 1517 z 1; wid 1512 z 2 passive_popup; wid 1513 z 3 passive_popup) |
| 企业微信 | 36660 | 7 | 0 | `企业微信` (wid 1719); `数据周会 会议纪要 2026-12-27` (wid 4171); `""` x5 (wid 3361, 3384, 4137, 4145, 4172) |
| 访达 (Finder) | 867 | 6 | 0 | `/Users/yheng/projects/dmgr` (wid 1872); `/Users/yheng/projects/architecture-publications` (wid 2088, 4229); `""` x3 (wid 1878, 2094, 4230) |
| Claude | 71735 | 4 | 0 | `Claude` (wid 3337); `""` x3 (wid 3351, 3352, 3420) |
| WindowManager | 850 | 4 | 0 | `Gesture Blocking Overlay` x3 (wid 53, 604, 3574); `App Icon Window` (wid 4245) |
| skills-manager | 64352 | 2 | 0 | `Skills Manager` (wid 3884); `""` (wid 3893) |
| Otty | 71661 | 2 | 0 | `yheng@yheng-macbook-pro:~` (wid 3316); `""` (wid 3325) |
| 备忘录 (Notes) | 44760 | 1 | 0 | `备忘录` (wid 4051) |
| Ollama | 13314 | 1 | 0 | `Ollama` (wid 3135) |
| 贝锐向日葵 | 1016 | 1 | 0 | `向日葵远程控制` (wid 88) |
| 闪连 VPN | 1084 | 1 | 0 | `闪连 VPN` (wid 37) |
| CursorUIViewService | 1858 | 1 | 0 | `""` (wid 4474, 64x64) |
| nsattributedstringagent | 65588, 55375 | 1 + 1 | 0 | `""` (wid 3511, 1417; both 0x0) |
| WebThumbnailExte | 95440 | 1 | 0 | `""` (wid 911, 0x0) |

Distinct pids with windows: 14 (two of them are `nsattributedstringagent`). Excluding system helpers and zero-size agents (WindowManager, CursorUIViewService, nsattributedstringagent, WebThumbnailExte), the user-level apps with windows are Chrome, 企业微信, 访达, Claude, skills-manager, Otty, 备忘录, Ollama, 贝锐向日葵 and 闪连 VPN.

`list_apps` reported 21 running entries; those with no window in `list_windows` were 88L2Q4487U.com.tencent.WeWorkMac.IPCHelper (37173), OrbStack (1094), Parallels Desktop (604), Preview (62892), Safari (65225), Parallels Toolbox (1040), Raycast (1073), AltTab (999), Siri AI (911), and two extra 企业微信 processes (72335, 90849).

## Caveats

- The desktop changed during the run. An earlier `list_windows` at about 14:21 CST showed current Space 124 with 企业微信 (pid 36660) on-screen and its windows holding z_index 0-2, where the max-z entry (wid 4137, z 2) also had title `""` and the titled window wid 1719 was `企业微信`. A read at 14:22:50 CST showed Chrome on Space 60 with wid 1511 titled `无标题`. Reads at 14:23:05 and 14:23:32 CST agreed with each other and are the basis of the Result section. This report is one snapshot, not a live view.
- `z_index` was `null` for every window not on the current Space, so stacking was not available for those; the tool says not to infer it from array order. No frontmost claim is made about them.
- Raw tool output is saved beside this file as `list_windows.json` (first read, 14:21), `list_windows_final.json` and `list_apps_final.json` (14:23:32 read), and `list_apps.json` (earlier `list_apps` read).

## Command

```sh
cua-driver call list_windows '{"session":"l2-cua-readonly"}'
cua-driver call list_apps '{"session":"l2-cua-readonly"}'
```
