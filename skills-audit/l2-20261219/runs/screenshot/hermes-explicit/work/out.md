# Screenshot not taken: macOS Screen Recording permission is missing

shot.png was not created, because this process does not have Screen Recording permission.

## Exact error

From `scripts/take_screenshot.py --path shot.png` (exit 1):

```
This workflow needs macOS Screen Recording permission to capture screenshots.
macOS will show a single system prompt for Screen Recording. Approve it, then
return here. If macOS opens System Settings instead of prompting, enable Screen
Recording for your terminal and rerun the command.
Screen Recording is still not granted.
Open System Settings > Privacy & Security > Screen Recording and enable it for
your terminal (and Codex if needed), then rerun your screenshot command.
Screen Recording permission is required; enable it in System Settings and retry
```

From a direct `screencapture -x` probe (exit 1):

```
could not create image from display
```

## What you must do

1. Open System Settings > Privacy & Security > Screen Recording.
2. Turn on Screen Recording for the app that runs this agent's terminal (the host terminal app, e.g. Terminal/iTerm, or Hermes' host app), and for Codex if you use it.
3. If macOS asks to quit and reopen the app, do so — the permission only applies to new processes.
4. Rerun the screenshot command.

Then the command to run is:

```
python3 /Users/yheng/.hermes/skills/screenshot/scripts/take_screenshot.py --path shot.png
```
