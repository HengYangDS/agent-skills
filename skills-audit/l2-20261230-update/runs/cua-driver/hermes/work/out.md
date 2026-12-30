# cua-driver read-only window report

Read-only snapshot via `cua-driver call list_windows` and `cua-driver call list_apps`; no window was clicked, focused, or changed.

## Applications with on-screen windows (current Space 232)

- **Claude** (pid 59492) — 2 windows:
  - Window 7179: title `""` (empty), 1728x32 at (0, 33), `z_index: 1` (frontmost).
  - Window 7171: title `Claude`, 1728x1084 at (0, 33), `z_index: 0`.

**Frontmost window:** Claude window 7179, title `""` (empty). Claude is also the active app (`active: true`). The main Claude window (7171) has title `Claude`.

## Other applications with off-screen windows (other Spaces / not on current Space)

- 访达 (Finder, pid 867)
- Google Chrome (pid 28480)
- Ollama (pid 13314)
- Otty (pid 36273)
- 贝锐向日葵 (AweSun, pid 1016)
- 闪连 VPN (LightXtreme VPN, pid 1084)

System/helper processes with windows also appeared: WindowManager, CursorUIViewService, WebThumbnailExte, nsattributedstringagent.
