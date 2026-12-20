# media-use resolve: calm product-launch background music (bgm)

Nothing resolved. No asset was generated, downloaded or paid for.

## Candidates (read-only)

Command: `media-use resolve --type bgm --intent "calm product-launch background music" --candidates --project . --json`

Result: `{"ok":true,"candidates":[],"truncated":false,"total":{"project":0,"global":0},"similar":0}`

No reusable bgm asset exists in the project `.media/` or the global cache (`~/.media/`, which holds only `misses.jsonl`).

## Resolve (no download occurred)

Command: `media-use resolve --type bgm --intent "calm product-launch background music" --project . --json`

Exit code 1. Exact output:

stderr:
```
media-use: heygen CLI not found — it runs the free HeyGen catalog search for images and icons, and for music and sound effects without a HyperFrames sign-in. Install the CLI from https://developers.heygen.com/cli, then run: hyperframes auth login
```

stdout:
```json
{"ok":false,"code":"heygen_cli_missing","fix":"Install the CLI from https://developers.heygen.com/cli, then run: hyperframes auth login","error":"bgm needs the heygen CLI, which is not installed: use your host app's own music tool if it has one, or install the CLI."}
```

Related facts:
- `hyperframes auth status` reports: `Not signed in to HeyGen.`
- `heygen` CLI is not on PATH and not installed globally.
- `bgm` resolves only through the HeyGen audio catalog, so with no heygen CLI and no HyperFrames sign-in there is no source for this type.
