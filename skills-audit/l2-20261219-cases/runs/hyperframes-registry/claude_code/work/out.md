# HyperFrames registry task report

Work directory: `/tmp/l2-20261219/runs/hyperframes-registry/claude_code/work`
Project: `counter-demo/`
CLI: HyperFrames v0.10.46 via `node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs`

## Catalog queries

Two catalog queries were run (both English, both `--json`, saved verbatim in `catalog-counter.json` and `catalog-glitch.json`):

1. `catalog --query "animated counter number count up" --json`
   - Tier: `on-device` (`on-device meaning search`); `total` 452, `shown` 25, `dropped` 0, `unindexed` 0, `top_score` 0.7420.
   - The on-device model was already enabled on this host (`~/.hyperframes/config.json` has `localEmbeddingEnabled: true` and `~/.hyperframes/catalog/local-vectors.{bin,json}` already existed); it was not downloaded or enabled silently for this task.
   - Top results:
     1. `count-up` (component) — Count Up: token-native stat counter, eases between values, counts up/down, scale pulse.
     2. `number-wheel` (component) — Number Wheel: rolling digit counter primitive.
     3. `data-chart` (block) — Data Chart.
     4. `mk-progress-stat` (block) — Count-Up Stat Card: big-numeral statistic with count-up, label, progress track, caption.
     5. `apple-money-count` (block) — Apple Money Count.

2. `catalog --query "glitch title" --json`
   - Tier: `on-device`; `total` 452, `shown` 25, `dropped` 0, `unindexed` 0, `top_score` 0.7076.
   - Top results included:
     1. `rgb-glitch-text` (component) — RGB Glitch Text: RGB-offset text copies jitter briefly for a controlled glitch window.
     2. `caption-glitch-rgb` (component) — Glitch RGB.
     3. `glitch` (block) — Glitch: shader transition with digital glitch artifacts.
     4. `wireframe-portal-title` (block), `yt-prism-title` (block), `scramble-reveal` (component).

A full local listing (`catalog --json`, saved as `catalog-all.json`, 452 items) confirmed the other counter/glitch candidates: `mk-progress-stat`, `count-up`, `number-wheel`, `number-pop-in`, `apple-money-count`, `rgb-glitch-text`, `glitch`, `caption-glitch-rgb`.

## Item chosen

- **Name:** `mk-progress-stat`
- **Type:** block (`hyperframes:block`)
- **Title:** Count-Up Stat Card
- **Description:** Big-numeral statistic with count-up, label, thin progress track filling to value/max, and caption; light and dark schemes.
- **Tags:** `data-viz`, `stat`, `minimal`
- **Dimensions / duration:** 1920x1080, 7 s
- **Why this one:** it is a self-contained block that performs the animated count-up (0 to 22 over 1.6 s with a synchronized progress track), installs as editable source under `compositions/`, and mounts into the host with one `data-composition-src` div. The glitch-title candidates are components (`rgb-glitch-text`, `caption-glitch-rgb`) that must be merged into a host scene; `glitch` is a shader transition, not a title.

Install command:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs add mk-progress-stat --json --no-clipboard
```

Mount snippet returned by `add` (wired into `counter-demo/index.html` with `id="mk-progress-stat-mount"` and `data-track-index="0"`):

```html
<div
  id="mk-progress-stat-mount"
  data-composition-id="mk-progress-stat"
  data-composition-src="compositions/mk-progress-stat.html"
  data-duration="7"
  data-width="1920"
  data-height="1080"
></div>
```

## Files written

### Project files (`/tmp/l2-20261219/runs/hyperframes-registry/claude_code/work/counter-demo/`)

Created by `init counter-demo --skip-skills --non-interactive`:

- `counter-demo/AGENTS.md`
- `counter-demo/CLAUDE.md`
- `counter-demo/hyperframes.json`
- `counter-demo/index.html` (then edited to mount the block and set the root duration to 7 s)
- `counter-demo/meta.json`
- `counter-demo/package.json`

Created by `add mk-progress-stat --json --no-clipboard`:

- `counter-demo/compositions/mk-progress-stat.html` (the installed registry block, 186 lines)
- `counter-demo/hyperframes.lock.json` (registry lock recorded by `add`)

Created by validation commands:

- `counter-demo/.hyperframes/artifacts/checks/a64cd466-d59d-40c9-9326-e686f9fec63e.json` (`check --json` report)
- `counter-demo/.hyperframes/artifacts/snapshots/33b9a6fb-329f-4ff4-ac40-47b8d1ca2882/frame-00-at-2.5s.png`
- `counter-demo/.hyperframes/artifacts/snapshots/33b9a6fb-329f-4ff4-ac40-47b8d1ca2882/frame-01-at-6.79s.png`
- `counter-demo/.hyperframes/artifacts/snapshots/33b9a6fb-329f-4ff4-ac40-47b8d1ca2882/contact-sheet.jpg`
- `counter-demo/.hyperframes/artifacts/snapshots/33b9a6fb-329f-4ff4-ac40-47b8d1ca2882/.capture-owner.json`
- `counter-demo/.hyperframes/cache/check.json`
- `counter-demo/.hyperframes/history-id`
- `counter-demo/.hyperframes/video-state.json`
- `counter-demo/.hyperframes/video-state.json.bak`

### Task evidence and report (work directory root)

- `catalog-counter.json` — raw catalog query result for "animated counter number count up"
- `catalog-glitch.json` — raw catalog query result for "glitch title"
- `catalog-all.json` — full `catalog --json` listing (452 items)
- `add-mk-progress-stat.json` — raw `add` JSON result
- `check-result.json` — raw `check --json` result
- `check-stderr.log` — check progress log
- `out.md` — this report

## Verification

- `lint`: 0 errors, 0 warnings (2 files).
- `check --json`: `ok: true` — lint, runtime, layout, contrast all pass with 0 errors (`contrast`: 15/15 passed). One craft warning `first_frame_empty` comes from the block's own entrance (group starts at `opacity: 0`, enters at 0.3 s); one info `audio_none` because the block has no sound.
- `snapshot --at 2.5`: the rendered frame shows "22", "Goals reached", the filled progress track, and the caption "Great job, we are getting closer!" — the count-up block renders in the mounted project.
