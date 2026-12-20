# HyperFrames title card: Q4 Review

## What was created

Scaffolded with `hyperframes init . --skip-skills --non-interactive` (HyperFrames CLI 0.10.46) in this directory:

- `index.html` — main composition, 1920x1080, `data-duration="6"` (6 s), one clip `#title` ("Q4 Review").
  - Timeline: title slides in from y=24 to y=0 over 0.6 s, then scales 1 → 1.04 (1–3 s) and back to 1 (3–6 s).
  - The scaffold's default 10 s duration and "Title" placeholder were replaced; a letterSpacing tween was dropped because lint rejected it as a layout property.
- `hyperframes.json`, `meta.json`, `package.json`, `AGENTS.md`, `CLAUDE.md` — scaffold generated.

## Check result

Command: `hyperframes check --json` → exit 0, `ok: true`.

| Area | Result |
| --- | --- |
| lint | ok, 0 errors / 0 warnings |
| runtime | ok |
| layout | ok, 0 issues (10 samples across 6 s) |
| contrast | ok, 5/5 samples passed |
| craft | ok, 0 findings |
| audio | info only: `audio_none` (no sound in the film) |

No errors or warnings. No snapshots or render were produced.
