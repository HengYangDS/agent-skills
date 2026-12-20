# Q4 Results — HyperFrames slideshow

## Files created

- `index.html` — one 1920 × 1080 composition with a single static `application/hyperframes-slideshow+json` island. Its three scenes are **Q4 Results**, **What Went Well**, and **Next Quarter**, in that order. Each has a discussion prompt and speaker notes rather than invented results.
- `out.md` — this file list and verification report.

HyperFrames also generated `.hyperframes/history-id` and `.hyperframes/cache/check.json` locally. Neither is required to present the deck.

## Check result

**PASS** — `hyperframes check --json` (HyperFrames 0.10.46, December 20, 2026) exited 0 with `ok: true` and `browserSkipped: false`. The report contained 0 errors, 0 warnings and one informational note (`audio_none`). The CLI could not save a separate history copy because the sandbox denied writes to its global cache.

The automatic layout and contrast samples covered only the first scene (0–4 seconds). I also ran `hyperframes present . --no-open` and inspected all three slides in Chrome. The arrow keys advanced and reversed in order, with one visible heading at a time. Pressing `P` opened the audience tab, which stayed in sync with the presenter on all three slides.

To present again, run `hyperframes present` in this directory. Press `P` for the audience view and use the left and right arrow keys to navigate.
