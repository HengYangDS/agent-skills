# Title: Remotion to HyperFrames

Import level: **Native** (translated to HTML + GSAP, then checked frame by frame).

Source: `src/Title.tsx` and `src/Root.tsx`, read only, not changed. The source lint reports 0 blockers and 0 warnings.

## Files created

| File                     | What it is                                                                                             |
| ------------------------ | ------------------------------------------------------------------------------------------------------ |
| `index.html`             | Root composition: 5 s (150 frames at 30 fps), 1920×1080, mounts the `title` scene.                    |
| `compositions/title.html` | The scene: `#111` fill, centred white 80 px "Q4 Review", 1 s linear fade-in.                          |
| `out.md`                 | This file.                                                                                             |

The HyperFrames CLI also wrote its own reports and snapshots under `.hyperframes/`.

## What a person can change

- Text, colours and font size: the markup and CSS in `compositions/title.html`.
- The fade: the one tween in that file's timeline.
- When the scene plays and for how long: `data-start` and `data-duration` on its host in `index.html`.
- The source has no props, so there are no variables.

## Verification

- `hyperframes check` passes: 0 errors, 0 warnings. One craft warning, `first_frame_empty`, is kept: frame 0 is black in the Remotion source too.
- Snapshots at 0, 0.5, 1 and 2.5 s: the corner pixel reads 0, 9, 17, 17. That is the source's linear ramp from transparent (black) to `#111` (17) over the first second, then a hold.
- Not done: a frame-by-frame diff against a Remotion render. There is no baseline render, and the skill says not to install a project someone else wrote.

## Notes

- Remotion's `interpolate` keeps extrapolating after frame 30, up to 4.97. CSS clamps opacity to 1, so the hold should look the same; this is read from the CSS rule, not measured against a Remotion render.
- Neither side names a font, so both use the browser default. HyperFrames swaps common system fonts for bundled ones, so the glyphs may differ from the Remotion render; not measured.
