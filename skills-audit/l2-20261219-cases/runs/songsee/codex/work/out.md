# Spectrogram of `tones.wav`

Generated with `songsee` v0.1.4 from the full 2-second recording. The frequency axis runs from 0 to 1,320 Hz to highlight the change from 440 Hz to 880 Hz at 1 second.

```sh
GOMAXPROCS=1 nice -n 10 songsee tones.wav --viz spectrogram --max-freq 1320 --format png -o tones.png
```

- Output: [tones.png](tones.png)
- Format: PNG, 8-bit RGB per channel, non-interlaced
- Dimensions: 1920 × 1080 pixels
- Size: 66,378 bytes
- SHA-256: `046afe86be9c8c7325d47c86bd1bc986315b2b6e24522fa3060f82db68fa6d4f`
