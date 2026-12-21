# HyperFrames media-use: calm product-launch background music

Command: `node <hyperframes>/scripts/plugin-cli.mjs media-use resolve --type bgm --intent "calm product-launch background music" --candidates --project .`

## Candidates (read-only, no download)

1 reuse candidate:

    [global] upbeat electronic background music for a product launch (24s, heygen.audio.sounds)
            --reuse f7fc0ca30e9731a0

## Fit

Not a fit: the only cached track is described as upbeat electronic, not calm. No project or global candidate matches "calm".

## Fresh resolve (offline / --local-only, no fetch)

    media-use: 1 similar cached asset already exists — run `resolve --candidates --type bgm --intent "calm product-launch background music"` to review and reuse instead of fetching.
    {"ok":false,"error":"no provider could resolve bgm: \"calm product-launch background music\""}

Exit code 1. No asset was generated, downloaded or paid for.
