# cua-driver read-only window report

Read at 2026-12-29 14:20 CST with `cua-driver list_windows` and `cua-driver list_apps` (read-only calls; nothing was clicked, focused, or changed). Current Space id: 124.

## Applications with windows open

Reported by `list_windows` (includes off-screen, minimized and other-Space windows):

- 访达 (Finder) — 6 windows
- skills-manager — 2 windows
- Google Chrome — 6 windows
- Claude — 4 windows
- 企业微信 (WeCom) — 7 windows
- Otty — 2 windows
- Ollama — 1 window
- 贝锐向日葵 (AweSun) — 1 window
- 闪连 VPN — 1 window
- WindowManager — 4 windows (system helper)
- nsattributedstringagent — 2 windows (system helper)
- WebThumbnailExte — 1 window (system helper)
- CursorUIViewService — 1 window (system helper)

On-screen windows on the current Space are only 企业微信's (3 on-screen windows, including a passive popup).

## Frontmost window

- System-frontmost (active) application: 企业微信 (pid 36660).
- Topmost window by z_index: 企业微信 window_id 4137, z_index 2, title "" (empty; a 1728x44 strip at x=0, y=33). It is untitled and has no resolved accessibility tree.
- Topmost titled window: "企业微信", window_id 1719, z_index 0 (1728x1084 at x=0, y=33).

No permission or command error occurred; both cua-driver calls exited 0.
