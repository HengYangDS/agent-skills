# Remotion → HyperFrames import

Import level: **Native** (Remotion `Title` translated to HTML + GSAP; every element editable in Studio).

Files created:

- `index.html` — root composition `Title`: 1920×1080, 30 fps, 5 s (150 frames); declares the `title` variable; mounts the scene clip.
- `compositions/title.html` — `title-scene` sub-composition: full-frame `#111` background, centered 80px `#fff` text bound to `data-var-text="title"` (default "Q4 Review"); paused GSAP timeline fades opacity 0→1 over 1 s (frames 0–30), then holds.

Source props mapped: `AbsoluteFill` → absolute-inset flex div; `interpolate(frame,[0,30],[0,1])` → `gsap.fromTo` with `ease:"none"`, duration 1 s.

Verification: `lint_source.py` reported 0 blockers; `hyperframes check` passed with 0 errors / 0 warnings; snapshots at 0s / 0.5s / 2s show text at full background (17), half opacity (136) and fully white (255). `hyperframes snapshot --review` (desktop 1920×1080 frames at 0.5–4.5 s, plus phone-width strip): title centered, unclipped, readable on both; no interactive elements exist in this composition.
