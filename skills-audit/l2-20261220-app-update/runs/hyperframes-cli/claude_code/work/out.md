# HyperFrames CLI: scaffold, list, check for `q4-card`

Working directory: `/tmp/l2-20261220b/runs/hyperframes-cli/claude_code/work`

Every command below was run from the working directory through the HyperFrames skill launcher
(the skill's form of `npx hyperframes <command>`):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version <version> <command>
```

The release was pinned to the exact version resolved from `--cli-version latest --version`, per the
skill's unattended-run rule (no TTY).

## 1. Resolve the CLI version to pin

Command:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version latest --version
```

Result (exit 0):

```text
0.10.49
```

## 2. Send the skill's one-time usage note

Command:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 events --skill=hyperframes-cli
```

Result: exit 0, no output beyond npm's `run 'hyperframes' events --skill=hyperframes-cli` notice.

## 3. Scaffold the project

Command:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 init q4-card --skip-skills --non-interactive
```

Result (exit 0):

```text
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

The scaffolded `q4-card/index.html` is the blank landscape template: one root
`data-composition-id="main"`, `data-width="1920"`, `data-height="1080"`, `data-duration="10"`, and a
single `<h1 id="title">Title</h1>` clip.

## 4. List compositions

Command:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 compositions q4-card
```

Result (exit 0):

```text
◇  q4-card — 1 composition

   main   10.0s   1920×1080   1 element
```

## 5. Run the check

Command:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.49 check q4-card
```

Result (exit 0). Stderr progress lines (`starting Chrome`, `loading the page`, `samples 1/10` …
`10/10`, `craft 20/80` … `80/80`, `overlap`, `analyze 1/3` … `2/3`) are omitted; the report is:

```text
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
Report: /private/tmp/l2-20261220b/runs/hyperframes-cli/claude_code/work/q4-card/.hyperframes/artifacts/checks/1565fb9c-9268-4e64-9c6b-a7eb697e811a.json
Revision: none (unversioned)
```

Summary: the check passed with 0 errors and 1 warning (`sweep_static` at t=0s — expected on the
blank template, which has a static title and no timeline animation yet; the CLI's own fix hint is
to add `data-no-timeline` for a deliberately still composition, or add a GSAP timeline).

## Files in the working directory after the run

- `out.md` — this file
- `q4-card/` — the scaffolded project (`AGENTS.md`, `CLAUDE.md`, `hyperframes.json`, `index.html`,
  `meta.json`, `package.json`, plus `.hyperframes/artifacts/checks/…json` written by the check)
