# q4-card — HyperFrames CLI 0.10.55

The default scaffold was created successfully. The browser check passed with **0 errors, 1 warning, and 1 informational finding**. Strict mode was off.

## Commands and results

I ran the HyperFrames launcher from the directory containing this report, then changed into `q4-card` for the list and check. All three commands exited with status 0. The launcher and environment settings are recorded below.

```sh
timeout 45s node "$cli" --cli-version 0.10.55 init q4-card --skip-skills --non-interactive
cd q4-card
timeout 30s node "$cli" --cli-version 0.10.55 compositions --json
timeout 90s node "$cli" --cli-version 0.10.55 check --json
```

- **Scaffold:** Created `q4-card/` with `AGENTS.md`, `CLAUDE.md`, `hyperframes.json`, `index.html`, `meta.json`, and `package.json`. No skills were installed.
- **Compositions:** One composition, `main`, with a duration of 10 seconds, a 1920 × 1080 canvas, and 1 element.
- **Check:** `ok: true`, `browserSkipped: false`. Lint and runtime checks were clean. The browser checked 10 layout samples and passed all 5 contrast checks. No motion assertions were enabled.
- **Warning:** `sweep_static` — “Nothing on screen moved under seek.” The starter title is static. I left the template unchanged.
- **Info:** `audio_none` — no clip plays audio.

[Full check report](q4-card/.hyperframes/artifacts/checks/7902665f-54f0-4395-8b7e-2a3e4cbee733.json)

## Setup and verification

The first version lookup exited 1: npm could not write to the default cache (`EPERM`). I retried with a private temporary home and used the existing Chrome Headless Shell for the browser check. These settings applied only to this run.

```sh
cli="$HOME/.codex/skills/hyperframes/scripts/plugin-cli.mjs"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RUN_ID=7a9dc830-f635-4fd6-89c0-be80490616f5
timeout 35s node "$cli" --cli-version latest --version
export HYPERFRAMES_BROWSER_PATH="$HOME/.cache/hyperframes/chrome/chrome-headless-shell/mac_arm-158.0.8127.107/chrome-headless-shell-mac-arm64/chrome-headless-shell"
run_home=$(mktemp -d "${TMPDIR%/}/q4-card.XXXXXXXX")
export HOME="$run_home"
timeout 105s node "$cli" --cli-version latest --version
timeout 90s node "$cli" --cli-version 0.10.55 events --skill=hyperframes-cli
timeout 25s node "$cli" --cli-version 0.10.55 init --help
```

The retry returned `0.10.55`. With telemetry disabled, `events` exited 0 with no output. `init --help` confirmed the two scaffold flags.

After the check, I inspected a midpoint snapshot from `q4-card/`:

```sh
timeout 45s node "$cli" --cli-version 0.10.55 snapshot --at 5 --no-end --output "$HOME/review"
```

The command exited 0. The frame at 5 seconds showed the white placeholder “Title” centered on black.
