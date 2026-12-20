# cua-driver read-only window report

Tool: cua-driver 0.77.0 (`/opt/homebrew/bin/cua-driver`), macOS.
Method: read-only calls only — no click, type, key, focus, launch or menu action was issued.

- The daemon was not running (`cua-driver status`), and `cua-driver call` refuses to run without one, so one was started with `cua-driver serve --no-overlay`.
- Windows: `cua-driver call list_windows '{"session":"l2-cua"}'` (raw result: `list_windows.json`, 40 window records).
- Running apps: `cua-driver call list_apps '{"session":"l2-cua"}'` (raw result: `list_apps.json`, 22 running entries).

## Frontmost window

- **Title: Claude**
- App: Claude (pid 38394), window_id 2918, z_index 12, on screen on the current Space (1728 × 1084).
- Basis: per cua-driver's `list_windows` description, the frontmost window is the one with the maximum integer `z_index` (null means stacking is unavailable and must not be inferred from array order). Claude's window 2918 has the unique maximum, 12.
- Corroboration: `list_apps` reports Claude (pid 38394, `com.anthropic.claudefordesktop`) as the only running app with `active: true` (system-frontmost app).

## Applications with windows open — visible on screen, on the current Space

(`is_on_screen: true`, `on_current_space: true`)

| App | On-screen windows | Titles (z_index) |
| --- | --- | --- |
| Claude | 1 | Claude (12) |
| Ollama | 1 | Ollama (9) |
| Hermes Agent | 1 | Hermes (6) |
| 系统设置 (System Settings) | 1 | 隐私与安全 (3) |
| Google Chrome | 1 | about:blank (0) |
| WindowManager (macOS system UI, pid 710) | 8 | App Icon Window ×4 (z 11, 8, 5, 2); Gesture Blocking Overlay ×4 (z 10, 7, 4, 1) |

So 5 user-facing apps have a visible window on the current Space: Claude, Ollama, Hermes Agent, System Settings, Google Chrome. WindowManager is macOS system UI, not a user app.

## Applications with windows listed by WindowServer but not on screen

(`is_on_screen: false` — other Space, hidden, or minimized; these have `z_index: null`)

| App (pid) | Windows | Titles |
| --- | --- | --- |
| Bitwarden (974) | 1 | Bitwarden |
| ChatGPT (17767) | 2 | 配置优化任务; (untitled, 1728 × 32) |
| ChatGPT Computer Use (18227) | 2 | Enable ChatGPT with Messages Permissions; Enable ChatGPT with Calendar Permissions |
| Claude (38394) | 1 | Claude (window_id 2945, 1728 × 1084) |
| Google Chrome (33197) | 5 | [Proposal]: Catch wires that hug …e · Issue #1882 · tt-a1i/archify; 4 untitled |
| Google Chrome for Testing (32275) | 1 | Toast |
| Google Chrome for Testing (60554) | 2 | 翻译此页？; 🐴 Toast |
| Otty (2275) | 2 | yheng@yheng-macbook-pro:~; (untitled, 1728 × 32) |
| Raycast (938) | 1 | Main Window (layer 8) |
| Synology Drive Client (1269) | 1 | (untitled) |
| nsattributedstringagent (8101) | 1 | (untitled, 0 × 0) |
| nsattributedstringagent (52470) | 1 | (untitled, 0 × 0) |
| textunderstandin (49447) | 1 | (untitled, 0 × 0) |
| 备忘录 (Notes, 13321) | 1 | 备忘录 |
| 贝锐向日葵 (AweSun, 1167) | 1 | 向日葵远程控制 |
| 邮件 (Mail, 92720) | 2 | 归档 — Google (所有邮件); (untitled, 1728 × 88) |
| 闪连 VPN (LightXtreme VPN, 964) | 1 | 闪连 VPN |
| WindowManager (710) | 1 | Gesture Blocking Overlay |

## Running apps with no window in `list_windows`

From `list_apps` (`running: true`, `active: false`): Parallels Desktop (545), Finder (752), Siri AI (796), OrbStack (981), AltTab (1153), ChatGPT (18082, `com.openai.codex.cli`).

## Totals

- `list_windows`: 40 window records across 19 `app_name` values (16 named apps, plus WindowManager, nsattributedstringagent and textunderstandin).
- Windows on screen on the current Space: 13 (Claude 1, Ollama 1, Hermes Agent 1, 系统设置 1, Google Chrome 1, WindowManager 8).
- Windows not on screen: 27.
- Frontmost window title: **Claude**.

## Notes

- Window titles are reproduced verbatim, including the `…` and `null`-free renderings as returned by cua-driver; "(untitled)" means cua-driver returned `title: null`.
- Several on-screen windows have small bounds (for example Hermes 171 × 139, 系统设置 89 × 160, Ollama 170 × 166), matching the size of WindowManager's strip items; cua-driver still reports them with `is_on_screen: true` and an integer `z_index`. The report keeps cua-driver's fields as returned.
- No screen capture was taken and no window state was changed. `cua-driver list_apps`/`list_windows` are read-only. The only side effect was starting the cua-driver daemon to serve the two calls; the session was ended and the daemon stopped afterwards, so the daemon is again not running as it was before.
