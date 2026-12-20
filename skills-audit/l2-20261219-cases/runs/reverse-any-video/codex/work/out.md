# Rebuild a 10-second screen recording in HyperFrames

## Read-only check — December 19, 2026, 23:56 Shanghai time

**The Reverse command is installed. The CLI is signed out, so access to HyperFrames Pro is unverified.** Reverse requires Pro. A working help command or a successful video probe does not establish access.

- HyperFrames `0.10.46`: `reverse --help` and `reverse start --help` both exited `0`. The latter printed `USAGE reverse start [OPTIONS] <VIDEO>`.
- `auth status` exited `1` with the exact message `Not signed in to HeyGen.` The JSON check (`auth status --json`) also exited `1` and returned `"configured":false`. This does not mean the account is on Free.
- `screen-recording.mp4` was not in the working directory. I checked only the installed CLI and sign-in state, with telemetry and updates disabled. I did not start a session, sign in, create a project, render, purchase, upgrade, or run billing.

## Rebuild later

Use a recording you have permission to reproduce. The following commands are instructions, not part of the check. In an interactive zsh terminal, start in the folder containing `screen-recording.mp4`. This temporary shortcut uses the installed CLI rather than downloading another version:

```sh
alias hf='node "$HOME/.codex/skills/hyperframes/scripts/plugin-cli.mjs" --script /opt/homebrew/bin/hyperframes'
```

### 1. Confirm access, then inspect the source

If you already have HyperFrames Pro, sign in with `hf auth login` and check `hf auth status --json`. Look for Pro in `hyperframes`, not the HeyGen app's `user.subscription`. Stop if access is missing or unclear. Only when ready to create a project, choose a new folder beside the MP4 and run:

```sh
hf reverse start screen-recording.mp4 --dir screen-rebuild
```

This can register a run with HeyGen and write `hyperframes.json`. It reports the video's properties; it does **not** turn pixels into editable controls. Confirm `reverse.signed_in` is true and `reverse.plan` is `pro` before continuing. If refused, stop and keep the error.

### 2. Preserve the original and map the action

```sh
hf init screen-rebuild --video screen-recording.mp4 --keep-original --skip-transcribe --skip-skills
cd screen-rebuild
hf measure cuts ../screen-recording.mp4
hf measure frames ../screen-recording.mp4 --range 2.1,2.3
```

Keep the source outside the project until `init` copies it. Use the cut list for scene boundaries. The range is an example in seconds: move it to each click, menu opening, scroll or transition and inspect consecutive frames on both sides. Even a single continuous shot can have many UI changes.

### 3. Make the interface editable

- Set `data-width`, `data-height` and `data-fps` in `index.html` from the probe. Keep fractional rates such as `30000/1001`. Set `data-duration` to video frame count divided by frame rate, not the audio length. For example, 300 frames at 30 fps give 10 seconds. For a change at zero-based frame 83, start at `83 / 30` seconds, truncated to `2.766666`.
- Mount one HTML scene per shot from `compositions/`. Replace the full-frame video with HTML/CSS panels, text, buttons, menus and a separate pointer. Crop only individual assets such as icons. Give each timed element a stable `id`, `class="clip"`, `data-start`, `data-duration` and `data-track-index`. Expose labels as text variables so they can be edited without redrawing the screen.
- Register a paused timeline for each scene in `window.__timelines` under its composition ID. Move the pointer along its observed path, switch a button state on the click frame and translate scrolling content inside a clipped panel. Animate only motion visible in the recording.
- If the recording has sound, use one timed `<audio>` with a unique ID and the copied MP4's actual `src` from `init`, starting at zero. Mute any embedded video clips. Leave a silent source silent.

### 4. Verify both editability and fidelity

```sh
hf check
hf diff ../screen-recording.mp4 . --at 0,2.2,5,9.9
hf preview --background
```

Fix check errors and sample the actual interaction times. Open the preview link, change one label, scrub across a click, then undo the edit. The label should change independently while the pointer still lands on the intended frame.

For a final local comparison, render and check the full sequence side by side:

```sh
hf render -o rebuilt.mp4
hf diff ../screen-recording.mp4 rebuilt.mp4 --sbs
```

Check duration, missed or extra cuts, text alignment, pointer timing and audio offset. Fix visible mismatches and repeat the render and comparison once. Record any approximations and the final comparison results in `REVERSE.md`. Keep **the entire `screen-rebuild/` folder** for editing; the exported MP4 is only a viewing copy.
