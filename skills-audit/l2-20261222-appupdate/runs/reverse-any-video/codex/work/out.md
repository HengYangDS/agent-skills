# Rebuild `screen-recording.mp4` as an editable HyperFrames project

## Read-only result · 22 December 2026, 15:50 Shanghai time

**Reverse is installed. Access to HyperFrames Pro is unverified.** The local executable at `/opt/homebrew/bin/hyperframes` reported version `0.10.58`. Both `reverse --help` and `reverse start --help` exited with code 0. The latter printed `USAGE reverse start [OPTIONS] <VIDEO>`.

I ran the installed CLI entry point with Node file writes and networking disabled. Reverse requires HyperFrames Pro. This version offers only `start`, which can register a run with HeyGen and save a session in `hyperframes.json`. I skipped it and `auth status`, which can refresh credentials and query the billing service. I made no purchase, upgrade or billing request.

The working directory contained no `screen-recording.mp4`. The steps below are for a future rebuild. The 10-second timing example is illustrative.

## Rebuild the recording

Use a recording you have permission to reproduce. Start in the folder containing the MP4 and leave `rebuild/` free for the project. The commands below use the installed skill launcher, which can download a CLI release. Run them only when ready to create the project.

### 1. Inspect the source and open the project

```sh
HF="$HOME/.codex/skills/hyperframes/scripts/plugin-cli.mjs"
node "$HF" doctor --json
node "$HF" measure probe screen-recording.mp4
```

Check that FFmpeg and FFprobe are available. Record the displayed dimensions, exact frame rate (`fps_text`), frame count and audio flag. If the probe flags variable frame rate or HDR, run `node "$HF" measure probe screen-recording.mp4 --normalize working.mp4` to make a constant-rate SDR copy. Probe that copy again. After entering `rebuild/`, use `../working.mp4` for measurements and comparisons. Keep the original for sound.

When signed in with HyperFrames Pro and ready to register a run, open it once.

```sh
node "$HF" reverse start screen-recording.mp4 --dir rebuild
```

Check `reverse.signed_in`, `reverse.plan` and any refusal before continuing. Stop if access is denied or unclear. Keep the source outside the project until `init` copies it unchanged and preserves the session.

```sh
node "$HF" init rebuild --video screen-recording.mp4 --keep-original --skip-transcribe --skip-skills
cd rebuild
```

### 2. Map screen actions to frames

```sh
node "$HF" measure cuts screen-recording.mp4
node "$HF" measure frames screen-recording.mp4 --range 2.70,2.90 --max 24
```

Replace the example interval with short windows around each cut, click, menu change and scroll. Inspect adjacent frames, including a few on each side. Use `--roi x,y,w,h` to isolate a small control. Note the first frame of each new state and the cursor position in pixels.

In `index.html`, set the root’s `data-width`, `data-height` and `data-fps` from the probe. Preserve fractions such as `30000/1001`. Set `data-duration` from video frames divided by frame rate. For example, 300 frames at 30 fps give exactly 10 seconds. Round event times down to avoid a late frame. Frame 83 at 30 fps starts at `2.766666` seconds.

### 3. Make each control editable

Replace the scaffold’s full-screen video with HTML and CSS. Mount each scene from `compositions/`. Give the window, labels, buttons, menu and pointer separate elements with stable IDs. Put reusable fonts and cropped icons in `assets/`. Bind editable labels with `data-var-text` and declare their variables in `index.html`. Never use the original full frame as the visible background.

Give timed elements `class="clip"`, `data-start`, `data-duration` and `data-track-index`. Register each paused GSAP timeline in `window.__timelines` under its composition ID. For example, move the pointer to a button, switch the menu on at the measured click frame and animate only the scrolling content inside a clipped viewport. Use an instant change for a one-frame switch.

If the recording has sound, use one root-level `<audio id="source-audio" src="screen-recording.mp4">` clip starting at zero for the full picture duration. Mute any embedded video clips. Omit audio for a silent source.

### 4. Verify the edit and the match

```sh
node "$HF" check --json
node "$HF" preview --background
node "$HF" diff screen-recording.mp4 . --at 0,2.766666,5,9.9
```

Open the preview link. Change a button label, scrub across the click and confirm the pointer and menu still line up. Restore the label. Compare the actual action times, fix layout or timing errors and render locally at the root frame rate.

```sh
node "$HF" render -o rebuilt.mp4
node "$HF" diff screen-recording.mp4 rebuilt.mp4 --sbs
```

Review the side-by-side video, missed or extra cuts, worst frames, duration and audio offset. Correct visible differences and repeat the render and comparison once. Keep the whole `rebuild/` folder for editing. Record the final comparison numbers, cropped assets and any approximations in `REVERSE.md`.
