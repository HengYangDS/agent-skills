# Q4 Review — HyperFrames title card

## What was created

- Project: `q4-review/` in this directory, scaffolded with `hyperframes init q4-review --skip-skills --non-interactive` (HyperFrames CLI 0.10.46).
- Files from the scaffold: `index.html`, `hyperframes.json`, `meta.json`, `package.json`, `AGENTS.md`, `CLAUDE.md`.
- Edits to `q4-review/index.html`:
  - Root `#root[data-composition-id="main"]`: `data-duration` changed from `10` to `6` (1920x1080).
  - Title clip `#title`: text `Title` → `Q4 Review`, `data-duration` `10` → `6`, `data-start="0"`.
  - Added a short entrance animation: the title is already visible at 0 s and animates from opacity 0.6 / scale 0.96 to opacity 1 / scale 1 over 0.8 s (GSAP timeline registered on `window.__timelines["main"]`).

## Check result

Command: `hyperframes check --json` run inside `q4-review/` (exit code 0).

- `ok: true`
- lint: 0 errors, 0 warnings, 0 info
- runtime: 0 errors, 0 warnings, 0 info
- layout: 0 errors, 0 warnings, 0 info (duration 6 s, 10 samples)
- contrast: 0 errors, 0 warnings, 0 info (5/5 samples passed)
- craft: 0 errors, 0 warnings, 0 info
- audio: 0 errors, 0 warnings, 1 info — `audio_none` ("The film has no sound"), expected for a silent title card.

The report was saved by the CLI at `q4-review/.hyperframes/artifacts/checks/` (latest run).

Visual spot check: `hyperframes snapshot --at 0,3` shows white "Q4 Review" centered on black at 3 s.
