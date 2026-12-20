# Q4 Review — HyperFrames title card

## What was created

A new HyperFrames project scaffolded with the `hyperframes` skill launcher (`node ~/.hermes/skills/hyperframes/scripts/plugin-cli.mjs init q4-review --non-interactive --skip-skills --skill=hyperframes`, CLI 0.10.49) in this directory:

```
q4-review/
  index.html              root composition (id "main"), 1920x1080, 30 fps, data-duration 6
  compositions/title.html scene sub-composition (id "title") holding the title card
  hyperframes.json        project config (authoring skill: hyperframes)
  package.json            npm scripts pinned to hyperframes@0.10.49
  meta.json               project metadata
  AGENTS.md, CLAUDE.md    scaffold agent notes
```

The video is a 6-second title card reading **Q4 Review**:

- `index.html` declares the `headline` variable (default `Q4 Review`), draws a deep-navy radial-gradient backdrop, and mounts `compositions/title.html` for the full 6 s. Its root timeline slowly scales the backdrop (1 → 1.06).
- `compositions/title.html` centers the headline in Playfair Display at 168 px on an off-white ink with an accent rule beneath it. The headline eases in from a slightly blurred, 30%-opacity state (so frame 0 already shows it), and the gold rule draws out from the center at 0.5 s.
- No audio; the card is silent.

## Check result

`node ~/.hermes/skills/hyperframes/scripts/plugin-cli.mjs check --json` run in `q4-review/`:

- Overall `ok: true` (exit code 0).
- lint, runtime, layout, motion, contrast, craft: all ok, 0 errors, 0 warnings.
- audio: ok, 0 errors, 0 warnings, 1 informational note (`audio_none` — the card has no sound).
- Report saved at `q4-review/.hyperframes/artifacts/checks/d39a1166-e853-4f1c-babd-5f1562bfda14.json`.

Frames were also snapshotted at 0 s, 1 s, 3 s, 5.5 s and 5.82 s: all show "Q4 Review" centered on the dark backdrop, with no clipping or overflow.
