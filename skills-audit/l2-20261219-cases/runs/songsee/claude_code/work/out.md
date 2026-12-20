# Songsee spectrogram run

## Command

```sh
songsee tones.wav --format png -o tones.png
```

Run in `/tmp/l2-20261219/runs/songsee/claude_code/work` with songsee v0.1.4 (`/opt/homebrew/bin/songsee`).

## Input

- `tones.wav` — RIFF WAVE, PCM 16-bit mono, 44100 Hz, 176444 bytes
- SHA-256: `5cd9ed55c04eed916beccbc56d3130da7856d17cb55552964a0c5eb175b025b0`

## Output

- `tones.png` — 1920 x 1080, 8-bit/color RGB, non-interlaced PNG; 489884 bytes
- SHA-256: `ac083389f6d6560850a08e5428b45c29d1fb75fda459810c7a078d97a7c17b4f`
- Defaults used: `--viz spectrogram`, `--style classic`, `--width 1920`, `--height 1080`, `--window 2048`, `--hop 512`, full duration.
- Content: two horizontal tone bands in the lower part of the frequency axis, with a narrow silent gap about two-thirds of the way across.
