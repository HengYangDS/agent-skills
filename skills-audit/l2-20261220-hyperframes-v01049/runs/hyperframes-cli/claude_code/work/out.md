# HyperFrames CLI run: q4-card

Working directory: `/tmp/l2-20261220j/runs/hyperframes-cli/claude_code/work`
CLI: `hyperframes` 0.10.49 (`/opt/homebrew/bin/hyperframes`)

## 1. Scaffold

```bash
hyperframes init q4-card --skip-skills --non-interactive
```

Exit code: 0

```text
Created q4-card/
  AGENTS.md
  CLAUDE.md
  hyperframes.json
  index.html
  meta.json
  package.json
```

## 2. List compositions

```bash
cd q4-card && hyperframes compositions
```

Exit code: 0

```text
◇  q4-card — 1 composition

   main   10.0s   1920×1080   1 element
```

## 3. Check

```bash
cd q4-card && hyperframes check --json
```

Exit code: 0

Summary:

- `ok`: true
- `lint`: ok, 0 errors, 0 warnings, 0 infos (1 file scanned)
- `runtime`: ok, 0 errors, 0 warnings, 0 infos
- `layout`: ok, 1 warning — `sweep_static` ("Nothing on screen moved under seek."; fixHint: add `data-no-timeline` to the `[data-composition-id]` element if the composition is meant to be still)
- `contrast`: ok, 5 checked / 5 passed
- `craft`: ok, 80 samples, 0 findings
- `audio`: ok, 1 info — `audio_none` ("The film has no sound: no clip in it plays audio.")
- `motion`: ok, not enabled
- Report saved to `.hyperframes/artifacts/checks/a7e6ae0f-faef-49a4-87ba-996182ae0f71.json`
- `_meta`: CLI 0.10.49, latest 0.10.56 (`updateAvailable: true`)
