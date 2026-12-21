# Collage Explainer episode — "How tides work"

## Status

- HyperFrames sign-in: signed in on **Free**. `templates pull collage-explainer` was refused: creator templates are a HyperFrames Pro feature, so the official Collage Explainer template files were **not pulled** and nothing from the kit is used.
- To unlock: run `npx hyperframes billing subscribe --feature templates --skill style-sampling` (the CLI opens the page and waits), then re-run this setup.
- Because the template was unavailable, the project below is a hand-built scaffold that follows the Collage Explainer style description (cut-paper collage, torn edges, newsprint cards, bold caption overlay). It is **not** the official template and no video was rendered.

## Template structure (Collage Explainer, slug `collage-explainer`, series `american-policy`)

As documented by the style-sampling skill, a pulled template would sit in this project as:

```
templates/
  collage-explainer/
    CHANNEL.md                       # channel identity, caption skin, title look, rights
    series/
      american-policy/
        TEMPLATE.md                  # what an episode is, runtime, slots, fit
        REMIX.md                     # step table / process
        voice.md                     # narration rules and script anatomy
        frame.md                     # shot framing rules
        editing.md                   # component list and creator precedent
        footage.md                   # what to show per line, sources, licences
        sound.md                     # music/sfx rules
        kit/                         # starter project + tools, fonts, sound, assets
          README.md
```

Actual reference docs kept: `index.html`, `STORYBOARD.md`, `CLAUDE.md`, `LOG.md`, `GAPS.md`.

## Scene plan — "How tides work" (60 s short cut, 1920x1080)

| # | Time | Scene | On-screen text / key facts | Source / component |
|---|------|-------|----------------------------|--------------------|
| 1 | 0–5 s | Cold open | "The sea keeps time with the Moon." | collage cut-out + torn paper |
| 2 | 5–9 s | Title beat | "How tides work" | paper card, numeral 01 |
| 3 | 9–21 s | Gravity | Two bulges: near side pulled toward the Moon, far side left behind; the difference across Earth lifts the tide | NOAA / NWS tide education |
| 4 | 21–35 s | Twice a day | Earth spins through both bulges; high tide every 12 h 25 min; two high and two low per 24 h 50 min lunar day | NOAA tide education |
| 5 | 35–49 s | Spring / neap | New and full Moon → spring tides (aligned pull); quarter Moons → neap tides; Sun's tide-raising force ≈ 46% of the Moon's | NOAA / NWS |
| 6 | 49–57 s | Coastline | Depth, bays, funnelling set timing and height; Bay of Fundy range ≈ 16 m | NOAA / NWS |
| 7 | 57–60 s | End card | "Tides: a clock made of water." | paper card |

Estimates: no voice was generated, so all times are estimated stand-ins and the scene plan is a draft for storyboard approval.

## Files created

- `index.html` — HyperFrames composition (`data-composition-id="main"`, 1920x1080, 60 s) with 7 timed scene clips and GSAP reveal timeline. `lint`: 0 errors, 8 warnings (sub-composition/nesting suggestions).
- `STORYBOARD.md` — frame-by-frame plan in storyboard-format (outline status, voiceover guide, reads).
- `CLAUDE.md` — project notes and the rule that changes go through the style-sampling skill.
- `LOG.md` — steps taken.
- `GAPS.md` — template access gap.
- `out.md` — this summary.

Not done: template pull (Pro required), research pass with cited sources, voice, footage, shot build, render.

## Rendered-surface check (HyperFrames snapshot, 1920x1080)

- Snapshotted frames at 2, 7, 15, 28, 42, 52, 58 s through the HyperFrames runtime; inspected the contact sheet.
- Fixed: scene 1/6 headline overlapped the sea band, scene 3 labels were on the wrong side of the bulges, scene 4 land cut-out covered the Earth, scene 5 labels overflowed their cards and the frame edge, caption contrast raised.
- Still open: photo/illustration cards are empty placeholders (no footage downloaded), captions remain small, 8 lint warnings (nested clips; split into sub-compositions later).
- Mobile: the composition is a fixed 1920x1080 canvas with no responsive layout; nothing mobile-specific to test.
