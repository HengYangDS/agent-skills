# q4-card: HyperFrames CLI commands and results

Working directory: `/private/tmp/l2-20261219/runs/hyperframes-cli/hermes/work`

The CLI was run through the installed launcher, pinned to the latest release (`0.10.46`):

    CLI="node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.46"

## 1. Resolve the release version

    $ node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs --cli-version latest --version
    0.10.46

## 2. Scaffold the project

    $ $CLI init q4-card --skip-skills --non-interactive
    Created q4-card/
      AGENTS.md
      CLAUDE.md
      hyperframes.json
      index.html
      meta.json
      package.json

## 3. List compositions

    $ cd q4-card && $CLI compositions
    ◇  q4-card — 1 composition

       main   10.0s   1920×1080   1 element
    (exit 0)

## 4. Run the check

    $ cd q4-card && $CLI check
    ◆  Checking q4-card
    ... (progress lines omitted)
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
    Report: /private/tmp/l2-20261219/runs/hyperframes-cli/hermes/work/q4-card/.hyperframes/artifacts/checks/da859a00-64d5-4eae-8b3b-61b197ed39dc.json
    Revision: none (unversioned)
    (exit 0)

Result: the scaffold is a blank composition (`main`, 10.0s, 1920×1080). The check passed with one warning: the blank composition has no motion, so `sweep_static` fires at t=0s.
