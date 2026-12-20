# HyperFrames registry install report

## Catalog query

Command (run in this directory):

```
node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs catalog --query "animated counter" --json
```

- Tier: `on-device` (meaning search), 452 items in the catalog, 25 shown, `top_score` 0.742.
- Top result: `count-up` — component, "A token-native stat counter that eases between values, counting up or down, and lands with a restrained scale pulse." Tags: motion-primitive, proof, stats, counter, number, countdown, deterministic.

A second query, `catalog --query "glitch title" --json`, returned `rgb-glitch-text` (component) as its top result.

## Item chosen

`count-up` (component) — the top hit for "animated counter".

Install command:

```
node /Users/yheng/.hermes/skills/hyperframes/scripts/plugin-cli.mjs add count-up --json
```

Mount snippet printed by `add`:

```html
<div id="count-up" data-composition-id="count-up" data-composition-src="compositions/components/count-up.html" data-duration="3"></div>
```

## Project

New project created with `init counter-demo --skip-skills` in this directory:
`/private/tmp/l2-20261219/runs/hyperframes-registry/hermes/work/counter-demo`

## Files written

From `add count-up`:

- `counter-demo/compositions/components/count-up.html` (12,389 bytes)

From `init` (scaffold):

- `counter-demo/AGENTS.md`
- `counter-demo/CLAUDE.md`
- `counter-demo/hyperframes.json`
- `counter-demo/index.html`
- `counter-demo/meta.json`
- `counter-demo/package.json`
- `counter-demo/hyperframes.lock.json` (written by `add`)
- `counter-demo/.hyperframes/history-id`, `video-state.json`, `video-state.json.bak` (runtime state)

The component is installed as source but not yet wired into `index.html`.
