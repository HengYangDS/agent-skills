# HyperFrames registry install — 2026-12-22

Catalog query (tier: on-device):

    hyperframes catalog --query "animated number counter" --json

Item chosen: `count-up` (type: component) — "A token-native stat counter that
eases between values, counting up or down, and lands with a restrained scale
pulse."

Install:

    cd counter-demo
    hyperframes add count-up --json

Written files:

- counter-demo/AGENTS.md
- counter-demo/CLAUDE.md
- counter-demo/hyperframes.json
- counter-demo/hyperframes.lock.json
- counter-demo/index.html  (edited: mounted the count-up snippet)
- counter-demo/meta.json
- counter-demo/package.json
- counter-demo/compositions/components/count-up.html

Verification: `hyperframes check --json` → lint, runtime, layout, motion,
contrast, craft, audio all ok, 0 errors (2 craft warnings, 1 lint warning).
