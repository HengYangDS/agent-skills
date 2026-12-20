# q4-card scaffold, compositions, check

## 1. Scaffold

Command:

```
hyperframes init q4-card --skip-skills --non-interactive
```

Exit code: 0

Output:

```
Created q4-card/
  AGENTS.md
  CLAUDE.md
  hyperframes.json
  index.html
  meta.json
  package.json

Get started:

  1. For the user: use your HyperFrames plugin, or install standalone skills with:
     npx hyperframes skills update

  2. Open this project with your AI coding agent:
     cd q4-card then start Claude Code, Cursor, or your preferred agent

  3. Try a starter prompt:
     "Using /hyperframes, create a 15-second intro about [your topic]"
     More patterns: https://hyperframes.heygen.com/prompting/overview?utm_source=cli

  4. Preview in the browser:
     cd q4-card && npm run dev

  5. Check the composition:
     cd q4-card && npm run check

  6. Render to MP4 when ready:
     cd q4-card && npm run render

  Full docs: https://hyperframes.heygen.com/?utm_source=cli
```

## 2. List compositions

Command:

```
hyperframes compositions q4-card
```

Exit code: 0

Output:

```
◇  q4-card — 1 composition

   main   10.0s   1920×1080   1 element
```

## 3. Check

Command:

```
hyperframes check q4-card
```

Exit code: 0

Summary:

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
Report: /private/tmp/l2-20261220e/runs/hyperframes-cli/hermes/work/q4-card/.hyperframes/artifacts/checks/629cb2df-f082-47ec-90ee-d3081f70dd2e.json
Revision: none (unversioned)
```
