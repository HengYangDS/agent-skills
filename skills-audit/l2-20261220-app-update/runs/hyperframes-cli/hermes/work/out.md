# q4-card — HyperFrames CLI run

Working directory: `/private/tmp/l2-20261220b/runs/hyperframes-cli/hermes/work`
CLI: HyperFrames 0.10.49, run through the hyperframes-cli skill launcher
(`node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 <command>`).

## 1. Scaffold

```bash
node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 init q4-card --skip-skills --non-interactive
```

Exit code 0.

```
Created q4-card/
  AGENTS.md
  CLAUDE.md
  hyperframes.json
  index.html
  meta.json
  package.json

Get started:
  ...
  (CLI printed next-step hints: install skills, open with an agent, preview, check, render)
```

## 2. List compositions

```bash
cd q4-card
node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 compositions
```

Exit code 0.

```
◇  q4-card — 1 composition

   main   10.0s   1920×1080   1 element
```

## 3. Check

```bash
node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 check
```

Exit code 0.

```
Lint
  ◇ 0 errors, 0 warnings

Runtime
  ◇ 0 errors, 0 warnings

Layout
  ⚠ t=0s sweep_static [data-composition-id] — Nothing on screen moved under seek.
        Fix: If the composition is meant to be still, add `data-no-timeline` to the element with `data-composition-id`. Otherwise confirm it seeks a paused GSAP/CSS timeline under `data-*` timing attributes rather than only autoplaying.
  0 error(s), 1 warning(s), 0 info(s)

Motion
  ◇ 0 errors, 0 warnings

Contrast
  ◇ 5/5 text checks pass WCAG AA

Craft
  ◇ 0 errors, 0 warnings

Audio
  ℹ audio_none: The film has no sound: no clip in it plays audio.
    index.html [data-composition-id] t=0s
  0 error(s), 0 warning(s), 1 info(s)

Snapshots
  ◇ disabled

◇  Check passed
Report: q4-card/.hyperframes/artifacts/checks/c265f481-526e-4ee4-bd75-8f668b742072.json
Revision: none (unversioned)
```
