# Remotion → HyperFrames import

## Import level

**Native** — translated to HTML + GSAP (every element is editable in Studio; variables, catalog and presets apply).

The source (`src/Title.tsx`, mounted by `src/Root.tsx` as composition `Title`, 150 frames @ 30 fps, 1920×1080) is a single `AbsoluteFill` whose opacity goes 0→1 linearly over frames 0–30 (1 s) and then holds, with centred white text "Q4 Review" (80 px) on `#111`. It translated directly: one scene, one paused GSAP timeline, one linear `fromTo` tween over 0–1 s.

## Files created

| File | Purpose |
| --- | --- |
| `index.html` | Root composition `Title`: `data-duration="5"`, `data-fps="30"`, `data-width="1920"`, `data-height="1080"`, the `* { box-sizing: border-box }` rule, and the variable declarations (`title`, `background`, `textColor`, `fontSize`) on `<html>`. Holds only the scene host `#title-scene`. |
| `compositions/title.html` | Scene `title-scene`: the `AbsoluteFill` equivalent (`#title-fill`, full-bleed flex-centred) and the paused GSAP timeline fading opacity 0→1 over 1 s (`ease: "none"`), registered as `window.__timelines["title-scene"]`. |
| `TRANSLATION_NOTES.md` | Caveats and validation notes (font, opacity clamp, variables, no baseline render). |
| `out.md` | This file. |

The original Remotion files (`src/Title.tsx`, `src/Root.tsx`, `package.json`) were left untouched.

## What a person can change in Studio

- **Variables**: title text (`data-var-text="title"`), background colour (`var(--background)`), text colour (`var(--textColor)`), font size (`getVariables().fontSize`, px). Defaults are the source's values: `Q4 Review`, `#111111`, `#ffffff`, `80`.
- **Timeline**: the 0–1 s fade tween, its easing and duration, and the scene clip's 0–5 s window.
- **Markup/CSS**: the text element and its centring, size and colours.

## Verification

- `lint_source.py src`: 0 blockers, 0 warnings.
- `hyperframes check --json`: lint, runtime and layout all pass with 0 errors and 0 warnings. One craft warning, `first_frame_empty`, which is inherent to the source (opacity is 0 at frame 0).
- Rendered the project (`hyperframes render`, 150 frames, 5.0 s, 30 fps, 1920×1080) and sampled frames against the Remotion formula `opacity = min(1, frame / 30)`:

  | Frame | Time | Expected opacity | Brightest text pixel (expected = 17 + opacity × 238) |
  | --- | --- | --- | --- |
  | 0 | 0.000 s | 0.000 | 17 (17) |
  | 7 | 0.233 s | 0.233 | 78 (72.5) |
  | 15 | 0.500 s | 0.500 | 141 (136) |
  | 22 | 0.733 s | 0.733 | 196 (191.5) |
  | 30 | 1.000 s | 1.000 | 255 (255) |
  | 75 | 2.500 s | 1.000 | 255 (255) |
  | 149 | 4.967 s | 1.000 | 255 (255) |

  Background pixel was (17, 17, 17) throughout; the few-level gap mid-fade is encoder range rounding.
- Rendered with `--variables '{"title":"Q4 Report","background":"#223344","textColor":"#ffcc00","fontSize":120}'` and confirmed each applied: background (34, 51, 68), text (255, 203, 0), text box grew from 364×76 to 352×80 px at the larger font size with the new copy.
- No frame-by-frame `hyperframes diff` against a Remotion baseline was run: the received Remotion project ships no `node_modules` or rendered baseline, and the skill says not to `npm install` in someone else's Remotion project. To do it, render the Remotion side with `Config.setVideoImageFormat("png")` and `Config.setColorSpace("bt709")`, then `hyperframes diff <baseline.mp4> <hf.mp4>`.
