# Primary display capture failed

`/usr/sbin/screencapture -x -m -t png ./shot.png` exited with status 1 and printed

```text
could not create image from display
```

The permission helper reported

```text
Screen capture checks are blocked in the sandbox; rerun with escalated permissions.
```

The read-only macOS permission check returned `{"requested":false,"screenCapture":false}`. This session lacks screen capture access. The sandbox may also limit access.

## What to do

1. Open **System Settings → Privacy & Security → Screen & System Audio Recording** (called **Screen Recording** on some macOS versions). Enable screen recording for the app that runs the command, such as Terminal if you run it there, or Codex if you use the desktop app.
2. Quit and reopen that app if macOS prompts you. In an authorized Terminal window, run the following commands to save the primary display as `shot.png` in the requested directory.

   ```sh
   cd /private/tmp/l2-20261219/runs/screenshot/codex/work && /usr/sbin/screencapture -x -m -t png ./shot.png
   ```
