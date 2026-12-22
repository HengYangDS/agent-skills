# HyperFrames registry installation

The catalog query `hyperframes catalog --query "animated counter" --json` returned **Number Wheel** (`number-wheel`, type `hyperframes:component`) in the `words` results. Each digit rolls independently to its target.

I created [counter/](counter/) with HyperFrames 0.10.60 and ran `hyperframes add number-wheel --json --no-clipboard` there. The installer reported `ok: true` and installed only `number-wheel`. I used the component’s example value in the three-second [main composition](counter/index.html). Change `data-value` there to set the final number.

## Files written

All paths are relative to this report.

| File                                                                                                                                                                 | Purpose                                           |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| [`counter/compositions/components/number-wheel.html`](counter/compositions/components/number-wheel.html)                                                             | Original Number Wheel source written by `add`     |
| [`counter/hyperframes.lock.json`](counter/hyperframes.lock.json)                                                                                                     | SHA-256 of the installed component                |
| [`counter/AGENTS.md`](counter/AGENTS.md)                                                                                                                             | Project instructions for coding agents            |
| [`counter/CLAUDE.md`](counter/CLAUDE.md)                                                                                                                             | Project instructions for Claude Code              |
| [`counter/hyperframes.json`](counter/hyperframes.json)                                                                                                               | Registry URL and project paths                    |
| [`counter/index.html`](counter/index.html)                                                                                                                           | Main composition with the counter on its timeline |
| [`counter/meta.json`](counter/meta.json)                                                                                                                             | Project metadata                                  |
| [`counter/package.json`](counter/package.json)                                                                                                                       | Project commands pinned to HyperFrames 0.10.60    |
| [`counter/.hyperframes/history-id`](counter/.hyperframes/history-id)                                                                                                 | Project history identifier                        |
| [`counter/.hyperframes/video-state.json`](counter/.hyperframes/video-state.json)                                                                                     | HyperFrames project state                         |
| [`counter/.hyperframes/video-state.json.bak`](counter/.hyperframes/video-state.json.bak)                                                                             | Previous project state                            |
| [`counter/.hyperframes/artifacts/checks/8552f3d2-3c64-4626-8acc-d97e7827d7f5.json`](counter/.hyperframes/artifacts/checks/8552f3d2-3c64-4626-8acc-d97e7827d7f5.json) | Browser check report                              |

## Verification

The component’s SHA-256 matched both the [official source](https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry/components/number-wheel/number-wheel.html) and the lockfile. Static lint passed. The browser check sampled the first 1.6 seconds and passed. Snapshots showed `00000` at 0 seconds, rolling digits at 0.38 seconds and `30222` at 2.5 seconds. I skipped the full timeline audit and MP4 export.
