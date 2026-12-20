# q4-card — HyperFrames CLI

HyperFrames 0.10.56 created the default project. The standard check **passed** with 0 errors, 1 warning and 1 informational note.

## Commands

I ran these commands from the directory containing this report, using the installed HyperFrames launcher. The temporary home kept npm writes separate from the read-only user cache.

```sh
cli="$HOME/.codex/skills/hyperframes/scripts/plugin-cli.mjs"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RUN_ID=q4-card-20261220
export HYPERFRAMES_BROWSER_PATH="$HOME/.cache/hyperframes/chrome/chrome-headless-shell/mac_arm-158.0.8127.107/chrome-headless-shell-mac-arm64/chrome-headless-shell"
scratch=$(mktemp -d "${TMPDIR%/}/q4-card.XXXXXXXX")
export HOME="$scratch" HYPERFRAMES_SKIP_SKILLS=1
timeout 100s node "$cli" --cli-version latest --version
timeout 95s node "$cli" --cli-version 0.10.56 init --help
timeout 95s node "$cli" --cli-version 0.10.56 init q4-card --skip-skills --non-interactive
cd q4-card
timeout 95s node "$cli" --cli-version 0.10.56 compositions --json
timeout 95s node "$cli" --cli-version 0.10.56 check --json
timeout 95s node "$cli" --cli-version 0.10.56 snapshot --at 5 --no-end --output "$HOME/still" --json
```

## Results

- **Setup:** The first version lookup failed with `EPERM` writing to `~/.npm`. With a temporary home, it returned `0.10.56`. The first `init --help` attempt timed out after 30 seconds; the retry confirmed both scaffold flags. All commands shown above exited 0.
- **Scaffold:** `init` created `q4-card/` with `AGENTS.md`, `CLAUDE.md`, `hyperframes.json`, `index.html`, `meta.json` and `package.json`.
- **Compositions:** The CLI listed one composition: `main`, 10 seconds, 1920 × 1080 pixels, 1 element.
- **Check:** `ok: true`, `strict: false`, `browserSkipped: false`. Lint and runtime reported no issues. The browser checked 10 layout samples, and all 5 contrast checks passed. No motion assertions were configured.
- **Findings:** `sweep_static` warned that the picture did not change when seeking. `audio_none` noted that no clip plays audio. I left the starter unchanged.
- **Snapshot:** At 5 seconds, the frame showed the white “Title” placeholder centered on black.

[Full check report](q4-card/.hyperframes/artifacts/checks/befe4326-9dc4-4673-a75f-8541f9288755.json)
