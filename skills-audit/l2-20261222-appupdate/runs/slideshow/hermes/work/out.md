# HyperFrames slideshow deck

Deck with three slides: Q4 Results, What Went Well, Next Quarter.

## Files created

- `index.html` — the composition: three top-level scenes (`q4-results`, `what-went-well`, `next-quarter`, 10 s each, 0–10 / 10–20 / 20–30 s, 1920×1080) with the `application/hyperframes-slideshow+json` island listing all three slides with presenter notes.
- `hyperframes.json`, `package.json`, `meta.json`, `AGENTS.md`, `CLAUDE.md` — scaffold from `hyperframes init --example blank --skill=slideshow`.
- `.hyperframes/artifacts/checks/` — check report saved by the CLI.

## Check result

`hyperframes check --json`: `ok: true`, lint/runtime/layout/motion/contrast clean; only one info finding (`audio_none`, no sound in the deck).

`hyperframes present --no-open --port 3417` served the deck: `GET /` returned 200 with the island's three slide ids, `GET /composition/index.html` returned 200.
