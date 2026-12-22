# Q4 Results

Run `hyperframes present .` from this directory. Press **P** to open the audience tab and use **←** and **→** to change slides.

## Files created

- [index.html](index.html) contains one 1920 × 1080 composition with one static `application/hyperframes-slideshow+json` island. The three slides are **Q4 Results**, **What Went Well**, and **Next Quarter**, in that order. Each includes a discussion question and presenter notes. No business figures were supplied.
- [assets/gsap.min.js](assets/gsap.min.js) is the unmodified GSAP 3.15.0 library bundled with HyperFrames. The deck loads it locally.
- [out.md](out.md) contains the file list and verification results.

HyperFrames also generated its own project state and check reports under `.hyperframes/`.

## Verification

**Passed** with HyperFrames 0.10.58. Both `hyperframes check --json` and `hyperframes check --json --strict --no-cache` exited with code 0 and reported `ok: true`, 0 errors and 0 warnings. The only informational finding was `audio_none`. The [strict check report](.hyperframes/artifacts/checks/ba179e7a-1ba0-4484-9962-a73fa4bbc372.json) covers the first four seconds, including 15 of 15 contrast checks.

**Live presentation passed** with `hyperframes present . --no-open`. In headless Chrome, pressing **P** opened the audience tab. Both tabs showed exactly one matching slide at each step of 1 → 2 → 3 → 2 → 1. I reviewed all three audience screenshots for clipping and overlap.
