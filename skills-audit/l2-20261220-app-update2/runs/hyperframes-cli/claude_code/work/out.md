# HyperFrames CLI run — q4-card

Working directory: `/tmp/l2-20261220e/runs/hyperframes-cli/claude_code/work`
CLI: `/opt/homebrew/bin/hyperframes` v0.10.49 (same version the skill launcher `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs` resolves to)

## 1. Skill start (usage note)

```
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs events --skill=hyperframes-cli
```

Result: exit 0, no output beyond the npx notice.

## 2. Scaffold the project

```
cd /tmp/l2-20261220e/runs/hyperframes-cli/claude_code/work
hyperframes init q4-card --skip-skills --non-interactive
```

Result (exit 0):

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

## 3. List compositions

```
cd /tmp/l2-20261220e/runs/hyperframes-cli/claude_code/work/q4-card
hyperframes compositions
```

Result (exit 0):

```
◇  q4-card — 1 composition

   main   10.0s   1920×1080   1 element
```

```
hyperframes compositions --json
```

Result (exit 0):

```json
{
  "compositions": [
    {
      "id": "main",
      "duration": 10,
      "width": 1920,
      "height": 1080,
      "elementCount": 1
    }
  ],
  "_meta": {
    "version": "0.10.49",
    "latestVersion": "0.10.56",
    "updateAvailable": true,
    "checkedAt": "2026-12-20T09:36:06.062Z",
    "skillsOutdated": 2,
    "skillsMissing": 0,
    "updateNotice": "For the user: HyperFrames CLI 0.10.56 is available (this run is 0.10.49), and 2 installed HyperFrames skills are out of date. To update both, run: hyperframes update"
  }
}
```

## 4. Run the check

```
cd /tmp/l2-20261220e/runs/hyperframes-cli/claude_code/work/q4-card
hyperframes check
```

Result (exit 0):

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
Report: /private/tmp/l2-20261220e/runs/hyperframes-cli/claude_code/work/q4-card/.hyperframes/artifacts/checks/5c1d3f18-3a31-43b5-9af7-174a76e55bde.json
Revision: none (unversioned)
```
