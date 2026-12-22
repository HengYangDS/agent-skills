# Q4 Review slideshow deck

## Files created

- `index.html` — the single HyperFrames composition with three top-level slides (`q4-results` at 0–10 s, `what-went-well` at 10–20 s, `next-quarter` at 20–30 s), the `application/hyperframes-slideshow+json` island, and the GSAP timelines.
- `assets/vendor/gsap.min.js` — local GSAP 3.15.0 bundle.
- `assets/vendor/hyperframe.runtime.iife.js` — local HyperFrames runtime bundle, loaded by `index.html` so `hyperframes present` receives the scene bridge and resolves the three `sceneId`s.
- `out.md` — this file.

## Check result

Command: `node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs check --json` (HyperFrames CLI 0.10.58, run from this directory).

- Exit code: `0`
- `ok`: `true` (`browserSkipped: false`)
- `lint`: ok, 0 errors, 0 warnings, 0 info
- `runtime`: ok, 0 errors, 0 warnings, 0 info
- `layout`: ok, 0 errors, 0 warnings, 0 info
- `motion`: ok, 0 errors, 0 warnings, 0 info
- `contrast`: ok, 0 errors, 0 warnings, 0 info
- `craft`: ok, 0 errors, 1 warning (`film_silent`: the 30 s composition has no sound source; expected for a silent slideshow deck)
- `audio`: ok, 0 errors, 0 warnings, 1 info (`audio_none`: no clip plays audio)

## Present verification

`hyperframes present --no-open --port 3312` served the deck; the slideshow component resolved all three scenes (`q4-results`, `what-went-well`, `next-quarter`), showed the `1 / 3` counter, and arrow-key navigation moved to slide 2 (`slide-well` visible at 15 s) and slide 3 (`slide-next` visible at 25 s). The server was stopped after verification.

Run it with:

```
hyperframes present /tmp/l2-20261222-appupdate/runs/slideshow/claude_code/work
```
