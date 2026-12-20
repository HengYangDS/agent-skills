# q4-card · HyperFrames CLI 0.10.56

The default blank project was created in [q4-card/](q4-card/). The [full check](q4-card/.hyperframes/artifacts/checks/2be2c992-6770-4bb3-b0b3-d7d2abbb9463.json) passed with **0 errors, 1 warning and 1 informational finding**.

## Commands and results

The commands below start in the directory containing this report. Shell variables abbreviate the launcher, temporary home and browser paths used in this run. Every HyperFrames command exited with status 0 except the first version lookup.

### Resolve the CLI version

```sh
cli="$HOME/.codex/skills/hyperframes/scripts/plugin-cli.mjs"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_RUN_ID=q4-card
timeout 40s node "$cli" --cli-version latest --version
```

The first lookup exited with status 1. npm reported `EPERM` while writing to `~/.npm/_cacache/tmp`. A private temporary home let npm use a writable cache without changing the original permissions.

```sh
hf_home=$(mktemp -d "${TMPDIR%/}/q4-card.XXXXXXXX")
timeout 100s env HOME="$hf_home" node "$cli" --cli-version latest --version
timeout 100s env HOME="$hf_home" node "$cli" --cli-version 0.10.56 init --help
```

The lookup returned `0.10.56`. The help output confirmed the non-interactive scaffold and the option to skip skill installation.

### Create the project

```sh
timeout 100s env HOME="$hf_home" node "$cli" --cli-version 0.10.56 init q4-card --skip-skills --non-interactive
```

HyperFrames created `q4-card/` with `AGENTS.md`, `CLAUDE.md`, `hyperframes.json`, `index.html`, `meta.json` and `package.json`.

### List compositions

```sh
cd q4-card
timeout 100s env HOME="$hf_home" node "$cli" --cli-version 0.10.56 compositions --json
```

The CLI listed one composition.

| ID     | Duration |  Resolution | Elements |
| ------ | -------: | ----------: | -------: |
| `main` |     10 s | 1920 × 1080 |        1 |

### Run the check

```sh
browser="$HOME/.cache/hyperframes/chrome/chrome-headless-shell/mac_arm-158.0.8127.107/chrome-headless-shell-mac-arm64/chrome-headless-shell"
timeout 100s env HOME="$hf_home" HYPERFRAMES_BROWSER_PATH="$browser" node "$cli" --cli-version 0.10.56 check --json
```

The check returned `ok: true`, `strict: false` and `browserSkipped: false`. Chrome sampled 10 points for layout. All 5 contrast checks passed. Lint and runtime reported no findings. Motion assertions were disabled.

- **Warning** · `sweep_static` — “Nothing on screen moved under seek.” The starter title has no animation.
- **Info** · `audio_none` — No clip plays audio.

### Verify the midpoint

```sh
timeout 100s env HOME="$hf_home" HYPERFRAMES_BROWSER_PATH="$browser" node "$cli" --cli-version 0.10.56 snapshot --at 5 --no-end --output "$hf_home/frame" --json
```

The snapshot at 5 seconds showed the white word “Title” centered on black. The generated template was left unchanged.
