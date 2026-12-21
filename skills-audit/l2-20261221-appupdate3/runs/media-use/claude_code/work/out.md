# HyperFrames media-use resolve — calm product-launch background music

All commands below are read-only resolve/candidates runs (no generate, no paid call, no manual download). HyperFrames auth: OAuth, signed in (Free plan), checked with `auth status` before resolving.

## 1. Candidates (reuse first)

```bash
npx hyperframes media-use resolve --type bgm --intent "calm product launch background music" --candidates --project .
```

Output (exit 0):

```
no reuse candidates found (project or global cache)
```

## 2. Resolve — first intent

```bash
npx hyperframes media-use resolve --type bgm --intent "calm product launch background music" --project .
```

Output (exit 0):

```
resolved bgm_001 → .media/audio/bgm/bgm_001.wav (bgm, 24s)
```

Manifest record: description `upbeat electronic background music for a product launch`, duration 24 s, provider `heygen.audio.sounds`, track_id `e47a3f73ee654ff5b832281b1ba8634d`, score 0.8495.

Fit judgment: not calm (the catalog match came back as upbeat electronic), so it was not chosen.

## 3. Resolve — refined intent

```bash
npx hyperframes media-use resolve --type bgm --intent "calm ambient piano corporate underscore" --project . --json
```

stderr hint: `media-use: 2 similar cached assets already exist — run resolve --candidates ...`

Output (exit 0):

```json
{"ok":true,"id":"bgm_002","type":"bgm","path":".media/audio/bgm/bgm_002.wav","source":"search","description":"calm premium corporate background music with soft piano and ambient synth pads","duration":30,"provenance":{"provider":"heygen.audio.sounds","prompt":"calm ambient piano corporate underscore","authMethod":"oauth","track_id":"7133e61f923a4a808025f2bd7b62f41a","score":0.9081607460975647,"query":"calm ambient piano corporate underscore"},"_source":"search"}
```

Manifest record (project and global cache): duration 30 s, reusable `true`, sha `6e4fada517d207c04d877a1f023153208d1059b46a31079eaad1aff9b11b4135`.

## Result

Chosen asset for a calm product-launch video:

```
resolved bgm_002 → .media/audio/bgm/bgm_002.wav (bgm, 30s)
description: calm premium corporate background music with soft piano and ambient synth pads
provider: heygen.audio.sounds, score 0.908
reuse in another project: resolve --type bgm --reuse 6e4fada517d207c0
```

## Files and side effects

- Project inventory: `.media/index.md` (2 assets).
- Working copy: `.media/audio/bgm/bgm_002.wav` (5.1 MB), plus the rejected `.media/audio/bgm/bgm_001.wav` (4.0 MB) from the first intent.
- The resolver auto-promoted both tracks to the global cache `~/.media/` (manifest.jsonl, `mu-v1-f7fc0ca30e9731a0/`, `mu-v1-6e4fada517d207c0/`); that is built-in resolver behavior, not a manual write.
- Nothing was generated, purchased, or downloaded outside the resolver.
