# cua-driver read-only window report

Captured: 2026-12-23 10:24:13 CST (local time), current Space id 401. Driver: cua-driver 0.84.0 at `/opt/homebrew/bin/cua-driver`.

Method: read-only `list_windows` and `list_apps` calls only. No clicks, typing, focus changes, launches, or window actions were performed. The daemon was not running at first: `cua-driver status` printed `Cua Driver daemon is not running`, and `cua-driver call list_windows` exited 1 with `Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. call does not start it automatically. Start it with: cua-driver permissions grant`. I started `cua-driver serve --no-overlay` for these read-only calls; `cua-driver permissions status` reported Accessibility on and Screen Recording on.

## Applications with windows on screen now

Only **ChatGPT** (pid 21566) has on-screen windows on the current Space. `list_windows` returned two layer-0 windows for it:

| window_id | title | z_index | bounds (x, y, width, height) |
| --- | --- | --- | --- |
| 9994 | `""` (empty title) | 1 | 0, 33, 1728, 32 |
| 9982 | `ARCHIFY 项目实现` | 0 | 0, 33, 1728, 1084 |

`list_apps` marks ChatGPT (pid 21566, bundle id `com.openai.codex`) as the active (system-frontmost) app.

## Frontmost window's title

cua-driver's documented rule is to take the maximum integer `z_index`. That is window_id 9994, whose title is **empty** (`""`); it is a 1728×32 strip.

The frontmost window with a non-empty title, and the main ChatGPT window directly beneath 9994, is window_id 9982, titled **`ARCHIFY 项目实现`**.

Note: querying every layer for pid 21566 also returned a layer-3 window, window_id 9985, title `ChatGPT`, `z_index` 2, bounds 1132×2137 at (298, -526). The default `list_windows` call and the `on_screen_only: true` call both omitted it and returned only the two layer-0 windows above. Counting every layer, 9985 is above both.

## Other applications with windows listed off-screen

The unfiltered `list_windows` call returned 50 windows in 18 app/process groups (16 distinct `app_name` values). Apart from the two ChatGPT windows above, every window had `is_on_screen: false` (other Space, hidden, or auxiliary).

| app_name as returned | pid | windows | sample titles |
| --- | --- | --- | --- |
| Google Chrome | 75533 | 2 | `无标题`, `about:blank` |
| ChatGPT Computer Use | 22473 | 4 | `Software Cursor`, `Enable ChatGPT with Messages Permissions`, `Enable ChatGPT with Calendar Permissions` |
| WindowManager | 1014 | 10 | `App Icon Window`, `Gesture Blocking Overlay` |
| 访达 (Finder) | 89624 | 9 | `/Users/yheng`, `/Users/yheng/Documents`, `/Users/yheng/projects/agent-rules` |
| 系统设置 (System Settings) | 24883 | 1 | `登录项` |
| 邮件 (Mail) | 84723 | 2 | `收件箱 — Tsinghua` |
| 企业微信 | 77151 | 3 | `企业微信` |
| Orca | 16877 | 2 | `Orca` |
| 贝锐向日葵 (AweSun) | 29684 | 2 | `向日葵远程控制` |
| Google Chrome | 91043 | 5 | `Assigned to me · Issues` |
| WebThumbnailExte | 30657 | 1 | (no title) |
| Otty | 68308 | 2 | `yheng@yheng-macbook-pro:~/projects` |
| Claude | 50734 | 1 | `Claude` |
| nsattributedstringagent | 63858 | 1 | (no title) |
| textunderstandin | 1054 | 1 | (no title) |
| 闪连 VPN (LightXtreme VPN) | 2193 | 1 | `闪连 VPN` |
| nsattributedstringagent | 23462 | 1 | (no title) |
