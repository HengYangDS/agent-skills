# Remotion → HyperFrames import

Import level: **Native** — the Remotion composition is plain React driven by `interpolate(useCurrentFrame())`, so it was translated to HTML + a paused GSAP timeline (the `remotion-to-hyperframes` skill's Native path; `lint_source.py src` found 0 blockers and 0 warnings). It is not Hosted or Media.

## Files created

- `index.html` — root composition `Title`: 1920×1080, 30 fps, `data-duration="5"` (150 frames / 30 fps), mounts the `title` scene host and registers the root timeline.
- `compositions/title.html` — the scene: an `AbsoluteFill` equivalent (`#root`, flex-centred, 80 px, `#111111` background, `#ffffff` text) holding `Q4 Review`, plus the GSAP timeline that fades it in linearly from 0 to 1 over 1 s (frames 0–30 at 30 fps) and then holds.
- `TRANSLATION_NOTES.md` — translation details and what was not verified.
- `out.md` — this file.
- `.hyperframes/` — state written by `hyperframes check` and `hyperframes snapshot` (check report and snapshots at 0.5 s, 2 s, 4.85 s).

## Editable in Studio

- The title text, background colour and text colour are variables (`title` string, `bg` and `ink` colours, defaults `Q4 Review`, `#111111`, `#ffffff`) declared on the scene root; the text is bound with `data-var-text` and the colours via `var(--bg)` / `var(--ink)`.
- The scene is one clip on track 0 (`data-start="0"`, `data-duration="5"`); timing and the fade-in tween stay editable as GSAP in `compositions/title.html`.

## Verification

- `hyperframes lint`: 0 errors, 0 warnings.
- `hyperframes check --json`: ok across lint, runtime, layout, motion, contrast, audio; one craft warning that frame 0 is background only, which matches the source's opacity 0 at frame 0.
- Snapshots at 0.5 s (half opacity), 2 s and 4.85 s (fully opaque) look as expected.
- Not done: frame-by-frame SSIM diff against a Remotion baseline render — none was supplied and Remotion was not installed.
