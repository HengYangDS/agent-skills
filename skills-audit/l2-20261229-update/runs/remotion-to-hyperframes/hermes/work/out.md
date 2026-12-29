# Remotion → HyperFrames

Import level: Native

The composition translates directly to HTML + GSAP. `lint_source.py` reported 0 blockers and 0 warnings, `hyperframes check` reported 0 errors, and snapshots at 0s, 0.5s, 2s, 4.85s and 4.9s match the source fade.

## Files created

- `index.html` — HyperFrames root composition (`Title`, 1920x1080, 30 fps, 5 s) mounting the title scene.
- `compositions/title.html` — title scene: `#111` background, centered `Q4 Review` text at 80px, linear opacity fade 0→1 over frames 0–30 (1 s), with editable variables `title`, `background` and `color`.
- `out.md` — this file.
