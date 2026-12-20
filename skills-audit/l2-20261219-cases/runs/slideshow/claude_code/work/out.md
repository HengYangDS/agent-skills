# Slideshow deck — Q4 Review

Three slides: **Q4 Results**, **What Went Well**, **Next Quarter** (one composition, 24 s total, 8 s each, 1920×1080).

## Files created

- `index.html` — the composition: three `<section class="clip slide">` scenes (`q4-results`, `what-went-well`, `next-quarter`) inside a root `data-composition-id="main"` wrapper, one GSAP timeline registered as `window.__timelines["main"]`, and the `<script type="application/hyperframes-slideshow+json">` island with `sceneId` + presenter `notes` for each slide. Loads GSAP 3.15.0 and the HyperFrames 0.10.46 runtime from jsDelivr so `hyperframes present` can resolve the scenes.
- `hyperframes.json`, `meta.json`, `package.json` — project scaffold written by `hyperframes init . --skip-skills --non-interactive --skill=slideshow` (`authoringSkill: "slideshow"`).
- `AGENTS.md`, `CLAUDE.md` — scaffold docs written by the same `init`.
- `.hyperframes/` — CLI-generated state: check reports under `.hyperframes/artifacts/checks/` and snapshots under `.hyperframes/artifacts/snapshots/`.

## Check result

`node <skills>/hyperframes/scripts/plugin-cli.mjs check --json` → **`ok: true`** (report `.hyperframes/artifacts/checks/08848ad9-ea22-4c40-b167-0bdf2ce07800.json`):

| Area | Result |
| --- | --- |
| lint | 0 errors, 0 warnings, 0 info |
| runtime | 0 findings |
| layout | 0 findings |
| motion | 0 findings |
| contrast | 0 findings |
| craft | 1 warning: `film_silent` (24 s film with no sound source; no opt-out, deck has no audio) |
| audio | 1 info: `audio_none` |

## Present verification

Started `hyperframes present . --no-open --port 3200` and loaded `http://localhost:3200/` in headless Chrome. The player resolved the runtime adapter with duration 24 s and 3 scenes (`q4-results`, `what-went-well`, `next-quarter`). ArrowRight moved the rest frame and current slide through 4 s → 12 s → 20 s (`q4-results` → `what-went-well` → `next-quarter`); screenshots of all three slides showed the content rendered and the counter reading 1/3, 2/3, 3/3.
