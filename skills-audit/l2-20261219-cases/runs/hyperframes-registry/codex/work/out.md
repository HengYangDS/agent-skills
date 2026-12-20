# HyperFrames registry install

**Catalog query:** `hyperframes catalog --query "animated number counter" --json` (CLI `0.10.51`, `words` search).

**Selected:** Number Wheel (`number-wheel`, `hyperframes:component`). The first result matched the request: each digit rolls independently from zero to its target, like a scoreboard.

I created `animated-counter/` with `hyperframes init animated-counter --skip-skills --non-interactive`, then ran `hyperframes add number-wheel --json --no-clipboard` inside it. The installer returned `ok: true` and installed only `number-wheel`.

## Files written

Paths are relative to the directory containing this report.

| File | Written by |
| --- | --- |
| `animated-counter/compositions/components/number-wheel.html` | `add` · editable component source |
| `animated-counter/hyperframes.json` | `init`, then updated by `add` to register the component |
| `animated-counter/hyperframes.lock.json` | `add` · component SHA-256 |
| `animated-counter/index.html` | `init` · starter composition |
| `animated-counter/meta.json` | `init` · project metadata |
| `animated-counter/package.json` | `init` · project scripts |
| `animated-counter/AGENTS.md` | `init` · agent instructions |
| `animated-counter/CLAUDE.md` | `init` · agent instructions |
| `animated-counter/.hyperframes/history-id` | HyperFrames project history |
| `animated-counter/.hyperframes/video-state.json` | HyperFrames project state |
| `animated-counter/.hyperframes/video-state.json.bak` | HyperFrames state backup |
| `out.md` | Installation report |

**Verification:** The installed file matched the registry source byte for byte and passed the lockfile SHA-256 check. `hyperframes lint --json` returned `ok: true`.

**Scope:** The component is installed as source. `add` left the starter `index.html` unchanged. The counter is not on the timeline, and playback was not tested.
