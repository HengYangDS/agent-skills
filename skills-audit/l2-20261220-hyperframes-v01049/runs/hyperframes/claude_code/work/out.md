# Q4 Review title card — HyperFrames project

## What was created

Project root: `/tmp/l2-20261220j/runs/hyperframes/claude_code/work`

Scaffolded with `hyperframes init . --skip-skills --skill=hyperframes --non-interactive` (HyperFrames CLI 0.10.49):

- `index.html` — root composition `main`, 1920×1080, `data-duration="6"`. Carries the dark navy gradient backdrop, a decorative SVG (gold hairline circles and rule) and a subtle gold radial glow.
- `compositions/components/titlecard-calm.html` — the `titlecard-calm` component from the HyperFrames registry (`hyperframes add titlecard-calm`), retimed from 4 s to 6 s so it fills the whole slot. Headline reads "Q4 Review"; the kicker is passed as an empty string and hidden.
- `hyperframes.json`, `hyperframes.lock.json`, `meta.json`, `package.json`, `AGENTS.md`, `CLAUDE.md` — scaffold files.
- `.hyperframes/` — runtime artifacts (check report, snapshots).

### Composition

- The scene is mounted in `index.html` with `data-composition-src="compositions/components/titlecard-calm.html"`, `data-start="0"`, `data-duration="6"`, `data-track-index="0"`, `data-track-kind="graphics"`, and `data-variable-values='{"headline":"Q4 Review","kicker":""}'`.
- On-screen text: **Q4 Review** (one headline, no other copy).
- Motion: kicker hidden; headline rises and fades in over ~1.2 s, drifts slowly for the hold, and fades out over the last 0.55 s.
- Palette: ground `#080d18`, ink `#f5f3ec`, accent `#f0c35a`; fonts Inter and JetBrains Mono (bundled families).
- Silent by design (no audio track).

## Check result

Command: `hyperframes check --json --snapshots`

Result: **ok: true**, exit 0. Browser audits ran (`browserSkipped: false`).

| Section | Result |
| --- | --- |
| lint | ok — 0 errors, 0 warnings, 0 info |
| runtime | ok — 0 errors, 0 warnings |
| layout | ok — 0 errors, 0 warnings across 10 sampled times (0.333 s – 5.967 s) |
| contrast | ok — 3 of 3 visible-text samples pass WCAG AA |
| craft | ok — 0 warnings across 48 samples (8 fps) |
| motion | ok — no `*.motion.json` sidecar, 0 samples |
| audio | ok — 1 info: `audio_none` (no clip plays audio; expected for a silent title card) |

Snapshots written to `.hyperframes/artifacts/snapshots/5b863ddf-2288-4be2-8542-5fe8f3167c03/` at 0.3 s, 1.7 s, 3.0 s, 4.3 s and 5.7 s; they show the headline fading in, holding centred-left, and fading out, with the backdrop visible on every frame.

Full report: `.hyperframes/artifacts/checks/f196edb3-8ffd-42ac-9115-8e6151a16c25.json`
