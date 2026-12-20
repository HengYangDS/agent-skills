# Q4 Review title card — HyperFrames project

## What was created

A new HyperFrames project scaffolded in this directory with
`hyperframes init . --skip-skills --skill=hyperframes --non-interactive` (CLI 0.10.46 via the
skill launcher).

- `index.html` — root composition `main`, 1920×1080, `data-duration="6"`; mounts the single
  scene `compositions/title.html` and declares the `headline` variable (default `Q4 Review`).
- `compositions/title.html` — the title card scene: "Q4 Review" in Inter 700 (184px) on a dark
  ground (`#0c1210`), an amber accent rule (`#e2a33c`) that draws in under it, and a soft radial
  glow. Timeline: title rises 28px into place over 1.0s from t=0 (title is on screen at frame 0),
  rule scales in at 0.65s, both fade out at 5.15–5.85s. No audio.
- Scaffold files left as generated: `hyperframes.json`, `meta.json`, `package.json`,
  `AGENTS.md`, `CLAUDE.md`.

## Check result

`node <hyperframes-skill>/scripts/plugin-cli.mjs check --json` (hyperframes 0.10.46), exit code 0:

- `ok: true`
- lint: 0 errors, 0 warnings
- runtime: 0 errors, 0 warnings
- layout: 0 errors, 0 warnings
- motion: 0 errors, 0 warnings
- contrast: 0 errors, 0 warnings
- craft: 0 errors, 0 warnings
- audio: 0 errors, 0 warnings, 1 info (`audio_none` — the card has no sound, as intended)

Report: `.hyperframes/artifacts/checks/9d39583c-0d84-46f5-aad3-372daf045015.json`

## Rendered-surface verification

The surface is a fixed 1920×1080 video frame, not a responsive page: it has no interactive
controls, so there is nothing to click or hover. Frames rendered by `hyperframes snapshot`
at 0, 0.3, 1, 2, 3, 4, 5, 5.3, 5.7, 5.82 and 5.95 s were inspected:

- 0–5.3 s: "Q4 Review" is correct, single-line, centred, with wide margins; the rule draws in
  under it and nothing clips or overlaps.
- 5.7–5.95 s: exit fade — text intact and in place at 5.7 s and 5.82 s, fully gone by 5.95 s.
- Desktop scale: the 3 s hold frame resized to 1440×810 is centred, unclipped and legible.
- Mobile scale: the same frame resized to 390×219 (phone width, 16:9) is still clearly
  readable; title spans about 47% of the width with ~26% margins each side.

Snapshot directory: `.hyperframes/artifacts/snapshots/f086086d-b4cd-449a-88ab-1b8d8730102d/`
(contact-sheet-1.jpg, contact-sheet-2.jpg, desktop-1440.png, mobile-390.png).
