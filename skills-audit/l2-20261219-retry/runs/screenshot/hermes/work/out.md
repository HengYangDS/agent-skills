# Screenshot failed

Command run:

    screencapture -x shot.png

Exit code: 1
Stderr (exact):

    could not create image from display

No image file was created.

## What you need to do

macOS is blocking screen capture because the process running Hermes (the
terminal app / binary) does not have Screen Recording permission.

1. Open System Settings → Privacy & Security → Screen & System Audio Recording.
2. Enable the switch for the app that hosts this Hermes session (Terminal,
   iTerm, or the Hermes app/binary).
3. When macOS asks to quit and reopen the app, do so (permission only takes
   effect after a restart).
4. Re-run the screenshot request.

If the app is not listed, add it manually with the "+" button, or trigger
the capture once and approve the prompt that appears.
