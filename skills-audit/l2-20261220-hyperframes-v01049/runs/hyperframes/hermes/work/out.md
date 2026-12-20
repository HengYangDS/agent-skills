# Q4 Review title card — HyperFrames project

## What was created

Project scaffolded in this directory with `hyperframes init . --skip-skills --non-interactive` (HyperFrames CLI v0.10.49), 1920x1080 landscape.

Files created by the scaffold:

- `index.html` — the composition (edited, see below)
- `hyperframes.json` — project config
- `package.json`, `meta.json`, `AGENTS.md`, `CLAUDE.md` — scaffold metadata
- `.hyperframes/artifacts/` — check reports and snapshots written by the CLI

Edits made to `index.html`:

- Root composition and the `#title` clip: `data-duration` 10 -> 6 seconds, text "Title" -> "Q4 Review".
- Timeline (GSAP, paused, seekable): title is on screen at frame 0 and eases from scale 0.94 to 1 over 0.8 s; fades out from 5.2 s to 5.8 s, leaving the last frames black.
- Text is white, centered on a black background (scaffold defaults).

## Check result

`hyperframes check --json --no-cache` — exit code 0, `ok: true`.

| Section   | Result | Notes |
| --------- | ------ | ----- |
| lint      | pass   | 0 errors, 0 warnings |
| runtime   | pass   | 0 errors, 0 warnings |
| layout    | pass   | 0 issues across 10 samples (duration 6 s) |
| contrast  | pass   | 5 of 5 samples passed WCAG AA |
| craft     | pass   | 0 warnings (after fixing frame 0) |
| motion    | pass   | 0 issues |
| audio     | pass   | 1 info: `audio_none` (no audio track) |

A first run reported one craft warning, `first_frame_empty` (frame 0 showed only the background because the title faded in from opacity 0). The entrance was changed to a scale-in that keeps the title visible at frame 0; the re-run is clean.

Report saved at `.hyperframes/artifacts/checks/5d6129f8-45cc-4646-ad6a-3c8729fab3f1.json`.

Visual confirmation: `hyperframes snapshot --at 1.5` PNG shows "Q4 Review" in white, centered on black.

## Not done

No render (`hyperframes render`) was requested or run, and no audio was added.
