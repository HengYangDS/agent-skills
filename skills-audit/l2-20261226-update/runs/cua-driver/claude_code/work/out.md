# cua-driver read-only window report

- Captured: 2026-12-26 13:31 CST (+0800), with `cua-driver 0.86.0` on macOS.
- Read-only calls used: `cua-driver call list_apps '{"session":"audit-ro"}'`, `cua-driver call list_windows '{"session":"audit-ro"}'`, `cua-driver call list_windows '{"session":"audit-ro","pid":<pid>}'`, and `cua-driver call list_windows '{"session":"audit-ro","on_screen_only":true}'`. All exited 0 with empty stderr; no permission error occurred. No click, typing, launch, activation, or other change was performed.
- The daemon was not running when this task started; it was started only to serve these read-only calls, and was stopped again afterwards.

## Answer

- Applications with a window currently visible on screen (on the current Space, `current_space_id` 199): **Claude only** (pid 34686, `com.anthropic.claudefordesktop`).
- Frontmost application: **Claude** (pid 34686), the only entry with `active: true` in `list_apps`.
- Frontmost window title: **empty string `""`**.
  - `list_windows` without a pid returns only layer 0 and layer 8 windows. Among its on-screen windows, the maximum `z_index` is 1, belonging to Claude window 3653 (layer 0, title `""`, bounds x=0, y=33, width=1728, height=32).
  - `list_windows` with `pid: 34686` returns every layer. Among its on-screen windows, the maximum `z_index` is 2, belonging to Claude window 3661 (layer 3, title `""`, bounds x=514, y=1041, width=84, height=77). A read-only `get_window_state` shows it is an `AXWindow` holding one `AXButton` whose id is `InputSource` and whose value is the Doubao input-method name `com.bytedance.inputmethod.doubaoime.pinyin`.
  - Claude's only on-screen window with a non-empty title is window 3637: title `Claude`, layer 0, `z_index` 0, bounds x=0, y=33, width=1728, height=1084.
  - So whichever layer range is counted, the topmost on-screen window has no title; the title `Claude` belongs to the main window one step below it.

## On-screen windows (all from `list_windows`, unfiltered and `on_screen_only:true`)

| App | pid | window_id | layer | z_index | Bounds (x, y, w, h) | Title |
| --- | --- | --- | --- | --- | --- | --- |
| Claude | 34686 | 3653 | 0 | 1 | 0, 33, 1728, 32 | `""` (empty) |
| Claude | 34686 | 3637 | 0 | 0 | 0, 33, 1728, 1084 | `Claude` |
| Claude (visible only in all-layer pid query) | 34686 | 3661 | 3 | 2 | 514, 1041, 84, 77 | `""` (empty) |

## Applications owning windows that are not on screen right now

These windows have `is_on_screen: false` in the fresh `list_windows` snapshot (minimized, hidden, or on another Space).

### Running regular apps (present in `list_apps`)

| App | pid | Windows (window_id, layer, title, size) |
| --- | --- | --- |
| Claude | 34686 | Normal (layer 0): 3649 `""` 900x700; 3648 `""` 900x700; 3816 `Claude` 1728x1084. All-layer pid query also returns 3923 (layer 103, `""`, 259x35) and 3643 (layer 1000, `""`, 1728x1117). |
| Google Chrome for Testing | 98439 | Normal (layer 0): 5185 `about:blank` 756x556. It was running with this window at the second snapshot; it was absent from the first snapshot taken minutes earlier. |
| OrbStack | 14840 | Normal (layer 0): 5074 `Updating OrbStack` 400x146; 4854 `OrbStack` 1510x1059. |
| Ollama | 1912 | Normal (layer 0): 82 `Ollama` 1510x1020. |
| Raycast | 1061 | Layer 8 panel: 47 `Main Window` 750x475. |
| Finder / 访达 | 871 | Normal (layer 0): 2336 `/Users/yheng/projects/openai-responses-proxy-rust/rust/crates/serving` 1728x1084; 2342 `""` 1728x52. All-layer pid query also returns 1773 (layer 103, `""`, 144x21). |
| AweSun / 贝锐向日葵 | 1011 | Normal (layer 0): 75 `向日葵远程控制` 1000x640; 76 `""` 68x97. |
| LightXtreme VPN / 闪连 VPN | 1067 | Normal (layer 0): 49 `闪连 VPN` 63x98. |
| AltTab | 995 | Returned only by the all-layer pid query: 53 (layer 100, `""`, 1728x1084); 52 (layer 101, `""`, 1439x266). Not in the unfiltered list. |
| Siri AI (process name `Siri`) | 920 | Returned only by the all-layer pid query: 36 (layer 23, `""`, 640x57). Not in the unfiltered list. |

### Running regular apps with no window in any query

| App | pid | Result |
| --- | --- | --- |
| Google Chrome | 66412 | `list_windows` with `pid: 66412` returned zero windows on every layer. |
| Parallels Desktop | 610 | `list_windows` with `pid: 610` returned zero windows on every layer. |

### Other window-owning processes (helpers / system agents, not regular entries in `list_apps`)

| Process | pid | Windows (window_id, layer, title, size) |
| --- | --- | --- |
| 豆包输入法 | 51591 | Normal (layer 0): 4695 `超级联想` 0x0; 4694 `超级联想` 0x0. |
| WebThumbnailExte | 89594 | Normal (layer 0): 239 `""` 0x0. |
| WindowManager | 835 | Normal (layer 0): 4927 `App Icon Window` 66x82; 4905 `App Icon Window` 66x82; 1306, 88, 68, 1026, 204 `Gesture Blocking Overlay` (sizes 915x436, 1501x1082, 161x158, 63x98, 68x97). |
| nsattributedstringagent | 50179 | Normal (layer 0): 5009 `""` 0x0. |
| nsattributedstringagent | 32488 | Normal (layer 0): 334 `""` 0x0. |

All windows in the off-screen section have `on_current_space: false` or `null` and `z_index: null`; none is on screen. The unfiltered snapshot contained 27 windows in total (2 on-screen, 25 off-screen), plus the higher-layer windows listed above that only the per-pid queries return.
