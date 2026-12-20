# Window inventory unavailable

2026-12-19 23:24:34 UTC+08:00 · macOS · `cua-driver` 0.77.0

`cua-driver call list_windows '{}'` exited with code 1. It returned neither the applications with open windows nor the frontmost window title.

```text
Cua Driver daemon is not running on /Users/yheng/Library/Caches/cua-driver/cua-driver.sock. `call` does not start it automatically.
Start it with: cua-driver permissions grant
```
