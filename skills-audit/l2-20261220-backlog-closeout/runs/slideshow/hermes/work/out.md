# HyperFrames slideshow deck

## Files created

- `index.html` — the single composition with three top-level scenes and the slideshow island:
  - `q4-results` — "Q4 Results", 0–12 s
  - `what-went-well` — "What Went Well", 12–26 s, fragments at 13.0 / 15.7 / 18.2 s
  - `next-quarter` — "Next Quarter", 26–38 s
  - Root wrapper `#deck` (`data-composition-id="deck"`, `data-root="true"`, 38 s) mounts the three
    scenes; the loader script for the HyperFrames runtime is at the end of `<body>`.
- `out.md` — this file.

Run it with: `hyperframes present .` (press P, or click Present, for the audience tab).

## Check result

`hyperframes check --json --no-cache` → `ok: true` (exit 0, 0 errors)

| Section   | ok   | errors | warnings |
| --------- | ---- | ------ | -------- |
| lint      | true | 0      | 0        |
| runtime   | true | 0      | 0        |
| layout    | true | 0      | 0        |
| motion    | true | 0      | 0        |
| contrast  | true | 0      | 0        |
| craft     | true | 0      | 4        |

Craft warnings (not errors): no sound source; two dead-stretch warnings for the deliberate slide
holds (12.00–23.88 s and 26.00–35.00 s); one line_unread warning on the slide-2 closing state.

## Present check (browser)

- `hyperframes present --no-open --port 3411` serves `/`, `/player.js`, `/slideshow.js` and
  `/composition/index.html` with HTTP 200.
- In the browser the slideshow resolves all 3 slides (`show.slides` = q4-results 0–12,
  what-went-well 12–26 with fragments [13,15.7,18.2], next-quarter 26–38), counter shows `1 / 3`,
  and ArrowRight moves to slide 2 (`2 / 3`).
