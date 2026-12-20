# Remotion `src/Title.tsx` → HyperFrames

## Import level

**Native** — the composition was translated to HTML + GSAP (the highest level the skill defines), with times in seconds (`frame / fps`).

All parts were imported at Native:

| Part | Level | What a person can change in the HyperFrames desktop app |
| --- | --- | --- |
| Title (`Q4 Review`, fade-in, centered layout) | Native | Text, background color, text color and font size through variables; the fade timing and layout through the GSAP timeline |

## Files created

| File | Purpose |
| --- | --- |
| `index.html` | Root composition: `data-composition-id="Title"`, 1920×1080, 30 fps, 5 s (150 frames), `* { box-sizing: border-box }`, variables declaration, mounts the scene |
| `compositions/title.html` | Scene `title`: full-frame flex-centered fill, opacity fade-in 0 → 1 over 1 s (frames 0–30 at 30 fps), paused GSAP timeline registered as `window.__timelines["title"]` |
| `TRANSLATION_NOTES.md` | What mapped directly and the differences/assumptions (extrapolation clamp, page background behind the fade, default font, added variables) |
| `out.md` | This file |

Tool-generated, not authored: `.hyperframes/` (check report and snapshot artifacts written by the HyperFrames CLI).

## Source files left untouched

`package.json`, `src/Root.tsx`, `src/Title.tsx`.

## Verification

- `lint_source.py src` — 0 blockers, 0 warnings, 0 infos.
- `hyperframes check --json` — `ok: true`. One craft warning, `first_frame_empty` (frame 0 is transparent because the source's fade starts at opacity 0), left as-is for fidelity; one info, `audio_none` (the source has no audio).
- `hyperframes snapshot --at 0,0.5,1,2.5,4.9` — frame 0 black, 0.5 s partially faded, 1 s onward fully opaque with "Q4 Review" centered in `#111` at 80 px.
- `hyperframes render --format png-sequence --variables '{"title":"Q3 Recap","background":"#203040","text-color":"#ffcc00","font-size":120}'` — 150 frames; frame 61 shows all four overrides applied. The temporary output was deleted afterwards.
- Not done: frame-by-frame `hyperframes diff` against a Remotion render. No baseline video was supplied and the skill says not to run `npm install` in someone else's Remotion project.
