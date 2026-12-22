# HyperFrames registry install report

## Catalog query

Run from `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work`:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs catalog --query "animated number counter counting up" --json
```

- Answering tier: `on-device` (meaning search), `shown: 25`, `total: 452`, `dropped: 0`, `unindexed: 0`
- Top result: `count-up` (component) — "A token-native stat counter that eases between values, counting up or down, and lands with a restrained scale pulse."
- Other matches seen: `number-wheel` (component), `mk-progress-stat` (block), `apple-money-count` (block)

Also queried for the alternative:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs catalog --query "glitch title" --json
```

- Top result: `rgb-glitch-text` (component) — "RGB-offset text copies jitter briefly for a controlled glitch window."
- Other matches seen: `caption-glitch-rgb` (component), `glitch` (block), `scramble-reveal` (component)

## Item chosen

`count-up` (type: component, HyperFrames registry). Installed with:

```bash
node /Users/yheng/.claude/skills/hyperframes/scripts/plugin-cli.mjs add count-up --json
```

Mount snippet printed by `add`:

```html
<div id="count-up" data-composition-id="count-up" data-composition-src="compositions/components/count-up.html" data-duration="3"></div>
```

Variables (from the installed file header): `start` (default 0), `end` (default 100), `prefix` (""), `suffix` ("%"), `accent` (green | blue | violet), `glow` (boolean), `exit` (none | fade | up).

## Files written

Project scaffold (`init counter-demo --skip-skills --skill=hyperframes`):

- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/AGENTS.md`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/CLAUDE.md`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/hyperframes.json`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/index.html`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/meta.json`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/package.json`

Created by `add count-up`:

- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/compositions/components/count-up.html`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/hyperframes.lock.json` (sha256 `6b34b9873a243fedb060d23f4eb5cef1b61a5b169ec1ae064030b70b48beea66`)
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/hyperframes.json` (updated with `registryItems` entry for `count-up`)

Project state written by the CLI:

- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/.hyperframes/history-id`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/.hyperframes/video-state.json`
- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/counter-demo/.hyperframes/video-state.json.bak`

Report file:

- `/tmp/l2-20261222-appupdate/runs/hyperframes-registry/claude_code/work/out.md`
