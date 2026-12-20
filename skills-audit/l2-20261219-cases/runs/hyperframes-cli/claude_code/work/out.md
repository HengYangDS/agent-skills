# HyperFrames CLI run: q4-card

Working directory: `/tmp/l2-20261219/runs/hyperframes-cli/claude_code/work`

Per the `hyperframes-cli` skill, every `npx hyperframes …` command was run through the standalone skill launcher with the exact release the launcher reported as latest (0.10.46):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.46 <command> ...
```

run with `env -C <dir>` so the launcher's cwd is the project directory.

## 1. Resolve the CLI release

Command (in the work directory):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version latest --version
```

Result (exit 0):

```
0.10.46
```

## 2. Usage beacon

Telemetry is disabled in this machine's config (`hyperframes telemetry status`: `Status: disabled`, `Source: config`), so the beacon is a no-op; it was still sent once as the skill asks.

Command (in the work directory):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.46 events --skill=hyperframes-cli
```

Result: exit 0, no output.

## 3. Scaffold the project

Command (in the work directory):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.46 init q4-card --skip-skills --non-interactive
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
```

(plus the CLI's "Get started" tips).

## 4. List compositions

Command (in `q4-card/`):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.46 compositions
```

Result (exit 0):

```
◇  q4-card — 1 composition

   main   10.0s   1920×1080   1 element
```

Command (in `q4-card/`):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.46 compositions --json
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
    "version": "0.10.46",
    "latestVersion": "0.10.51",
    "updateAvailable": true,
    "checkedAt": "2026-12-19T15:10:39.587Z",
    "skillsOutdated": 4,
    "skillsMissing": 0,
    "updateNotice": "For the user: HyperFrames CLI 0.10.51 is available (this run is 0.10.46), and 4 installed HyperFrames skills are out of date. To update both, run: hyperframes update"
  }
}
```

## 5. Check

Command (in `q4-card/`):

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs --cli-version 0.10.46 check --json
```

Result: exit 0, `"ok": true`.

Summary of the JSON report:

| Section | ok | errors | warnings | info | notes |
| --- | --- | --- | --- | --- | --- |
| lint | true | 0 | 0 | 0 | 1 file scanned |
| runtime | true | 0 | 0 | 0 | — |
| layout | true | 0 | 1 | 0 | `sweep_static` warning at t=0 on `[data-composition-id]` in `index.html`: "Nothing on screen moved under seek." The blank scaffold is static; the CLI's fix hint is to add `data-no-timeline` to the `[data-composition-id]` element if stillness is intended. 10 samples over 10 s, duration 10 |
| motion | true | 0 | 0 | 0 | disabled (not a motion project) |
| contrast | true | 0 | 0 | 0 | 5 samples checked, 5 passed |
| craft | true | 0 | 0 | 0 | 80 samples |
| audio | true | 0 | 0 | 1 | info `audio_none`: the film has no sound |

Report saved by the CLI to `q4-card/.hyperframes/artifacts/checks/cb0ad676-710f-424e-a36f-a88116ea03fd.json`.

Full JSON output:

```json
{
  "ok": true,
  "strict": false,
  "browserSkipped": false,
  "lint": {
    "ok": true,
    "errorCount": 0,
    "warningCount": 0,
    "infoCount": 0,
    "findings": [],
    "filesScanned": 1
  },
  "runtime": {
    "ok": true,
    "errorCount": 0,
    "warningCount": 0,
    "infoCount": 0,
    "findings": []
  },
  "layout": {
    "ok": true,
    "errorCount": 0,
    "warningCount": 1,
    "infoCount": 0,
    "findings": [
      {
        "code": "sweep_static",
        "severity": "warning",
        "time": 0,
        "selector": "[data-composition-id]",
        "dataAttributes": {},
        "sourceFile": "index.html",
        "bbox": {
          "x": 0,
          "y": 0,
          "width": 0,
          "height": 0
        },
        "rect": {
          "left": 0,
          "top": 0,
          "right": 0,
          "bottom": 0,
          "width": 0,
          "height": 0
        },
        "message": "Nothing on screen moved under seek.",
        "fixHint": "If the composition is meant to be still, add `data-no-timeline` to the element with `data-composition-id`. Otherwise confirm it seeks a paused GSAP/CSS timeline under `data-*` timing attributes rather than only autoplaying.",
        "firstSeen": 0,
        "lastSeen": 0,
        "occurrences": 1,
        "heldMs": 0,
        "times": [
          0
        ]
      }
    ],
    "duration": 10,
    "samples": [
      0.556,
      1.667,
      2.778,
      3.889,
      5,
      6.111,
      7.222,
      8.333,
      9.444,
      9.967
    ],
    "transitionSamples": [],
    "transitionSamplesDropped": 0,
    "tolerance": 2,
    "totalIssueCount": 1,
    "truncated": false,
    "faceCheck": {
      "ran": true,
      "candidates": 0,
      "faces": 0
    }
  },
  "motion": {
    "ok": true,
    "errorCount": 0,
    "warningCount": 0,
    "infoCount": 0,
    "findings": [],
    "enabled": false,
    "samples": 0
  },
  "contrast": {
    "ok": true,
    "errorCount": 0,
    "warningCount": 0,
    "infoCount": 0,
    "findings": [],
    "enabled": true,
    "samples": [
      0.556,
      2.778,
      5,
      7.222,
      9.444
    ],
    "checked": 5,
    "passed": 5
  },
  "craft": {
    "ok": true,
    "errorCount": 0,
    "warningCount": 0,
    "infoCount": 0,
    "findings": [],
    "enabled": true,
    "step": 0.125,
    "samples": 80
  },
  "audio": {
    "ok": true,
    "errorCount": 0,
    "warningCount": 0,
    "infoCount": 1,
    "findings": [
      {
        "code": "audio_none",
        "severity": "info",
        "message": "The film has no sound: no clip in it plays audio.",
        "selector": "[data-composition-id]",
        "dataAttributes": {},
        "sourceFile": "index.html",
        "bbox": {
          "x": 0,
          "y": 0,
          "width": 0,
          "height": 0
        },
        "time": 0
      }
    ]
  },
  "hdr": {
    "autoPromotion": null,
    "inspection": "available"
  },
  "snapshots": {
    "enabled": false,
    "files": [],
    "times": [],
    "findingFiles": []
  },
  "saved": {
    "id": "cb0ad676-710f-424e-a36f-a88116ea03fd",
    "revision": null,
    "report": "/private/tmp/l2-20261219/runs/hyperframes-cli/claude_code/work/q4-card/.hyperframes/artifacts/checks/cb0ad676-710f-424e-a36f-a88116ea03fd.json",
    "attribution": "unversioned"
  },
  "_meta": {
    "version": "0.10.46",
    "latestVersion": "0.10.51",
    "updateAvailable": true,
    "checkedAt": "2026-12-19T15:10:39.587Z",
    "skillsOutdated": 4,
    "skillsMissing": 0
  }
}
```

The check exited 0 with `ok: true`; the single layout warning is the expected result for the unmodified blank template (nothing animates), and the scaffold was left as generated.
