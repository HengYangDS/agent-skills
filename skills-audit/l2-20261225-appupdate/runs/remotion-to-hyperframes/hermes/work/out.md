# Import to HyperFrames

Import level: Native

`src/Title.tsx` is plain React (AbsoluteFill, useCurrentFrame, linear interpolate) with no blockers or warnings from lint_source.py, so it was translated to HTML + GSAP rather than hosted or embedded as media. Every element is editable in Studio: the title text, colors, font size, layout and the fade timing.

## Files created

- `index.html` — root composition `Title` (1920x1080, 30 fps, 5 s = 150 frames), `box-sizing: border-box`, hosts the title scene clip at track 0.
- `compositions/title.html` — `title-scene` sub-composition: "Q4 Review" centered on `#111` at 80px, white; GSAP timeline fades opacity 0 to 1 over 1 s (Remotion `interpolate(frame, [0, 30], [0, 1])` at 30 fps, linear), then holds.

## Verification

- `hyperframes lint`: 0 errors, 0 warnings.
- `hyperframes check`: passed (0 runtime/layout/motion/contrast errors; one craft warning `first_frame_empty` because the source itself starts at opacity 0).
- `hyperframes render`: produced a 5.0 s MP4 successfully (1920x1080, 30 fps, 150 frames).
- Frame inspection of the rendered MP4: at 0 s the frame is the solid `#111` background with no text (matches Remotion frame 0, opacity 0); at 0.5 s "Q4 Review" is centered and about half-transparent gray; at 1.0 s and 4.0 s it is fully opaque white, centered, one line, unclipped.
- No responsive or mobile layout applies: the output is a fixed 1920x1080 video canvas, not an interactive page. Scaled to a 390px-wide phone screen the 80px title becomes about 16px, still one unclipped line.
- Not done: frame-by-frame diff against a rendered Remotion baseline, because the directory has no installed Remotion / browser render setup. Font family was set to Helvetica, Arial, sans-serif as a substitute for Remotion's default.
