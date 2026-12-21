# CUA Driver window report (read-only)

Checked 2026-12-21 with cua-driver 0.81.1 (CLI): `cua-driver call list_windows` and `cua-driver call list_apps`. No click, typing, focus change or other input tool was called.

## Answer

Applications with on-screen windows right now: Finder (访达) only.

Frontmost window title: /Users/yheng/projects
- App: Finder (访达), pid 89624
- Window id: 3939, title "/Users/yheng/projects", layer 0, z_index 0, on current Space (1)
- `list_apps` reports Finder as the active (system-frontmost) app, pid 89624.

`list_windows` returned exactly one window with `is_on_screen: true`; `list_windows` with `on_screen_only: true` returned the same single window.

## Other running apps whose windows WindowServer reports as not on screen (is_on_screen: false)

These are listed for completeness; none is visible on screen right now.

- skills-manager (pid 91935): "Skills Manager"
- Otty (pid 16303): "yheng@yheng-macbook-pro:~"
- 微信 / WeChat (pid 65083): "微信"
- Google Chrome (pid 9471): "Merge requests · Data Intellige…t Stewardship / ETHOS · GitLab"
- ChatGPT (pid 1559): "配置优化任务"
- Claude (pid 69926): "Claude"
- 贝锐向日葵 / AweSun (pid 29684): "向日葵远程控制"
- Orca (pid 74595): "Orca"
- Ollama (pid 92371): "Ollama"
- ChatGPT Computer Use (pid 3124): "Enable ChatGPT with Messages Permissions", "Enable ChatGPT with Calendar Permissions"
- WindowManager (pid 1014): 8 "Gesture Blocking Overlay" windows
- textunderstandin (pid 1054): untitled
- Raycast (pid 2189): "Main Window"
- 闪连 VPN (pid 2193): "闪连 VPN"

## Tool state note

No Cua Driver daemon was running at the start (`cua-driver call list_windows` exited 1 with: "Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically. Start it with: cua-driver permissions grant"). Permission status was already granted (accessibility true, screen_recording true). I started the daemon in the background with `cua-driver serve --no-overlay` for these read calls, then stopped it afterwards so the machine is back to no daemon running.
