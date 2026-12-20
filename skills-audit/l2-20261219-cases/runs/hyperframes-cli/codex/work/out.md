# q4-card — HyperFrames CLI run

On 2026-12-19, HyperFrames 0.10.51 created the default blank project in `./q4-card/`. The browser check **passed** with 0 errors, 1 warning and 1 informational finding.

## Commands

I started in the directory containing this report. The first version lookup exited 1 because the sandbox denied writes to the default npm cache (`EPERM`). I retried with a private temporary home, then pinned the returned CLI version for the rest of the run. The commands below show the same steps in a single shell, with the temporary path generated at runtime.

```sh
launcher="$HOME/.codex/skills/hyperframes/scripts/plugin-cli.mjs"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RUN_ID=q4-card-20261219
nice -n 10 node "$launcher" --cli-version latest --version

scratch=$(mktemp -d "${TMPDIR%/}/q4-card.XXXXXXXX")
browser="$HOME/.cache/hyperframes/chrome/chrome-headless-shell/mac_arm-158.0.8127.107/chrome-headless-shell-mac-arm64/chrome-headless-shell"
(
  export HOME="$scratch"
  nice -n 10 timeout 100 node "$launcher" --cli-version latest --version
  nice -n 10 timeout 60 node "$launcher" --cli-version 0.10.51 init --help
  nice -n 10 timeout 60 node "$launcher" --cli-version 0.10.51 init q4-card --skip-skills --non-interactive
  cd q4-card || exit 1
  nice -n 10 timeout 60 node "$launcher" --cli-version 0.10.51 compositions --json
  export HYPERFRAMES_BROWSER_PATH="$browser"
  nice -n 15 timeout 110 node "$launcher" --cli-version 0.10.51 check --json
  nice -n 15 timeout 110 node "$launcher" --cli-version 0.10.51 snapshot --at 5 --no-end --output "$HOME/frames" --json
)
```

## Results

Every command after the cache change exited 0. The sandbox rejected the priority change requested by `nice`, but the commands ran.

- `--version` returned `0.10.51`. `init --help` confirmed the non-interactive and skip-skills flags.
- `init` created `AGENTS.md`, `CLAUDE.md`, `hyperframes.json`, `index.html`, `meta.json` and `package.json` in `q4-card/`.
- `compositions --json` listed one composition: `main`, 10 seconds, 1920 × 1080 pixels, 1 element.
- `check --json` returned `ok: true`, `strict: false` and `browserSkipped: false`. Lint and runtime were clean. The browser checked 10 layout samples, passed 5 of 5 contrast checks and evaluated 80 craft samples. Motion assertions were disabled.
- `sweep_static` (warning): nothing moved when seeking through the default title card. `audio_none` (info): no clip plays audio. I left the scaffold unchanged.
- `snapshot` captured one temporary frame at 5 seconds. It showed the white placeholder “Title” centered on black.

[Full check report](q4-card/.hyperframes/artifacts/checks/4bea3b57-27bf-47aa-b7c4-c415c3fb59c3.json)
