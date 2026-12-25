# Open windows and frontmost window (read-only, via cua-driver)

- Read with `cua-driver 0.86.0` (`/opt/homebrew/bin/cua-driver`, resolves to `/Applications/CuaDriver.app/Contents/MacOS/cua-driver`).
- Tools called: `list_windows`, `list_apps`, `get_window_state` with `include_screenshot: false`. No click, key, focus, launch or window change was sent.
- macOS permissions reported by `cua-driver permissions status`: Accessibility on, Screen Recording on.
- Final read: 2026-12-25 16:54:35 CST (the machine's local clock). Earlier reads are listed at the end because the desktop changed during the three minutes of reading.

## Answer

**Frontmost application:** Claude (pid 47950, `com.anthropic.claudefordesktop`), read from `list_apps` (`active: true`).

**Frontmost window's title:** the topmost window by `z_index` is Claude's window `840`, and its title is **empty** (a 1728×32 strip at y=33, `z_index` 1). The window directly beneath it, same app, is titled **"Claude"** (window `837`, 1728×1084, `z_index` 0). So: topmost window has no title; the frontmost titled window is "Claude".

**Applications with windows open right now:** 17 processes hold 39 top-level windows. Two of those are Chrome instances (two separate pids), so 16 distinct application names.

| Application | pid | Windows | On current Space | Space(s) | Titles |
| --- | --- | --- | --- | --- | --- |
| Claude | 47950 | 3 | 2 | 58 (current) | "Claude" ×2, one untitled |
| Google Chrome | 23284 | 3 | 0 | 1; one unknown | "Taskflow" ×2, "翻译此页？" |
| Google Chrome | 2819 | 5 | 0 | 51 | "Your Repositories", four untitled |
| 备忘录 (Notes) | 84359 | 1 | 0 | 1 | "备忘录" |
| 系统设置 (System Settings) | 77761 | 1 | 0 | 1 | "隐私与安全" |
| skills-manager | 85309 | 2 | 0 | 115 | "Skills Manager", one untitled |
| OrbStack | 54235 | 1 | 0 | unknown | "OrbStack" |
| 企业微信 (WeCom) | 48550 | 3 | 0 | 88 | "企业微信", two untitled (one is a 2×2 passive popup) |
| Otty | 2173 | 2 | 0 | 47 | "yheng@yheng-macbook-pro:~", one untitled |
| 微信 (WeChat) | 40500 | 3 | 0 | 43 | "微信" ×2, one untitled |
| Ollama | 1912 | 1 | 0 | 1 | "Ollama" |
| 贝锐向日葵 (AweSun) | 1011 | 2 | 0 | 1 | "向日葵远程控制", one untitled |
| Raycast | 1061 | 1 | 0 | unknown | "Main Window" (layer 8 panel) |
| 闪连 VPN (LightXtreme VPN) | 1067 | 1 | 0 | 1 | "闪连 VPN" |
| WindowManager (system) | 835 | 8 | 0 | 1 | "App Icon Window" ×3, "Gesture Blocking Overlay" ×5 |
| nsattributedstringagent (system) | 32488 | 1 | 0 | unknown | untitled, 0×0 |
| WebThumbnailExte (system) | 89594 | 1 | 0 | unknown | untitled, 0×0 |

Only Claude has windows on the current Space (58) at the final read.

## Exact command error met before the reads

The shared daemon was not running, so the plain CLI call failed with this exact text:

```
Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
Start it with: cua-driver permissions grant
```

`cua-driver status` printed `Cua Driver daemon is not running`.

To read without changing that, the reads were made through a process-owned runtime, `cua-driver mcp --direct --legacy-mcp --text-only --no-overlay`, driven over stdin with JSON-RPC. This started no shared daemon, asked for no permission, and did not touch the separate daemon another session already runs (pid 37786, `serve --embedded --socket …/hc-96643f25e193.sock`).

## The desktop changed while it was being read

Four reads over about four minutes each show a different frontmost app and Space. None of my calls activate anything; I cannot say what moved it (another session or the person at the machine).

| Read (CST) | Current Space | Frontmost app | Topmost window by `z_index` |
| --- | --- | --- | --- |
| 16:50:43 | 88 | 企业微信 | 企业微信 window 1314, untitled (`z_index` 2), above "企业微信" window 1310 |
| 16:52:38 | 58 | not read | Claude window 840, untitled (`z_index` 1), above "Claude" window 837 |
| 16:53:21 | 1 | skills-manager | Google Chrome window 1938, "127.0.0.1" (`z_index` 10) |
| 16:53:51 | 115 | skills-manager | skills-manager window 1564, untitled (`z_index` 1), above "Skills Manager" window 1561 |
| 16:54:35 | 58 | Claude | Claude window 840, untitled (`z_index` 1), above "Claude" window 837 |

The answer above is the last row.

## How the frontmost window was determined

`list_windows` gives `z_index` only for windows on the current Space, and its own description says to take the maximum integer `z_index`, ignoring entries of kind `passive_popup`. For the final read that is Claude window 840, whose `title` field is empty. Window 837 of the same app is titled "Claude" in the same `list_windows` result.

Claude's own windows were not read through the accessibility tree in that final state, so the empty title rests on `list_windows` alone. The two accessibility reads that were made (16:52 on 企业微信's windows, 16:54 on skills-manager's) each returned 0 elements for the untitled 32-pixel strip window and an `AXWindow` whose title matched `list_windows` for the main window ("企业微信", "Skills Manager"). No screenshot was taken.

## Evidence

Raw JSON-RPC transcripts from the process-owned runtime are in this directory: `mcp-direct.out` (16:50), `mcp-direct-2.out` (16:52), `mcp-direct-3.out` (16:53), `mcp-direct-4.out` (16:53), `mcp-direct-5.out` (16:54), `mcp-direct-final.out` (16:54).
