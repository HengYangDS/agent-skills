# Translation notes

- Import level: **Native** (HTML + GSAP). `lint_source.py src` reported 0 blockers, 0 warnings.
- `src/Title.tsx` `interpolate(frame, [0, 30], [0, 1])` at 30 fps is translated to a paused GSAP timeline: `fromTo("#root", {opacity: 0}, {opacity: 1, duration: 1, ease: "none"}, 0)`. Remotion's default `extrapolateRight: "extend"` would push opacity past 1 after frame 30; CSS clamps it to 1, and GSAP holds the end value, so both stay fully opaque from 1 s to the end of the 5 s composition.
- The source sets no `font-family`, so both renderers use the browser default serif face; no font was substituted.
- `"Q4 Review"` is bound to the `title` variable (`data-var-text`); background `#111111` and text colour `#ffffff` are `bg` and `ink` variables read through `var(--bg)` / `var(--ink)`.
- The source has no props, sequences, audio or media, so nothing was dropped.
- Frame-by-frame diff against the Remotion render was not run: no baseline render was supplied and `node_modules` is absent, so Remotion was not installed or rendered here. Verification was `hyperframes lint` (0 errors), `hyperframes check --json` (all audits ok; one craft warning: frame 0 is only the background because the source starts at opacity 0) and snapshots at 0.5 s, 2 s and 4.85 s showing the fade-in then hold.
