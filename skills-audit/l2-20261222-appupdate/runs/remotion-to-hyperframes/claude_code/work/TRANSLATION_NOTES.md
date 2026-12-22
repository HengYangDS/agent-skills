# Translation notes

Source: `src/Title.tsx` + `src/Root.tsx` (Remotion 4.0.0, composition `Title`, 150 frames @ 30 fps = 5 s, 1920×1080).
Import level: **Native** (translated to HTML + GSAP).

Nothing was dropped or approximated. Points worth knowing:

- **Font**: the source sets no `fontFamily`, so Remotion leaves the browser default; the HyperFrames scene also sets none and renders the same browser-default serif (Times). Neither side names a font, so no font substitution applies.
- **Opacity after the fade**: `interpolate(frame, [0, 30], [0, 1])` keeps extrapolating past 1 after frame 30 in Remotion, but CSS clamps opacity to 1. The GSAP tween holds at 1 after 1 s, which is visually identical.
- **Variables**: the source has no props. Title text, background colour, text colour and font size were exposed as `data-composition-variables` (defaults equal the source's hard-coded values) so the composition stays editable in Studio and through `render --variables`.
- **`check` warning `first_frame_empty`**: frame 0 is background only because the source fades in from opacity 0. Kept as in the source.
- **No baseline render**: the received Remotion project has no `node_modules` and no rendered baseline, so no `hyperframes diff` against an original MP4 was run (the skill says not to `npm install` in someone else's Remotion project). Output frames were instead compared numerically with the Remotion formula.
