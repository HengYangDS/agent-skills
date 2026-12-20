# Import: src/Title.tsx → HyperFrames

Import level: **Native** (translated to HTML + GSAP, fully editable in Studio).

`lint_source.py src` reported 0 blockers and 0 warnings, so the Remotion source could be translated rather than hosted or rendered to media.

## Files created

- `index.html` — root composition `Title`: 1920×1080, 30 fps, 5 s (150 frames / 30), `box-sizing: border-box`, and one scene host (`#title`, track 0, 0–5 s).
- `compositions/title.html` — the single scene `title`: the `AbsoluteFill` as `#title-fill` (absolute inset 0, `#111` background, white 80px text centered), with a paused GSAP timeline fading opacity 0→1 over 1 s linear (`interpolate(frame, [0, 30], [0, 1])` at 30 fps).
- `TRANSLATION_NOTES.md` — the few things that changed or are only approximate.
- `out.md` — this file.

## What stays editable in Studio

- Headline text: variable `headline` (default "Q4 Review"), bound with `data-var-text` on `#title-fill`.
- Timing: the scene clip's `data-start` / `data-duration` and the fade tween in `compositions/title.html`.
- Position/layering: `#title` host on the root timeline.

## Verification

- `hyperframes check --json`: ok, 0 errors / 0 warnings (lint, runtime, layout).
- `hyperframes snapshot --at 0,0.5,1,4.9`: frame 0 black, 0.5 s text at ~50% opacity, 1 s and 4.9 s fully opaque — matches the Remotion fade.
- Frame-by-frame `diff` against a Remotion render was not run (no Remotion render was produced in this directory).
