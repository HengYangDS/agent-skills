# Q4 Review

Created a 6-second HyperFrames title card in this directory at 1920 × 1080, 30 fps. `index.html` sets the timing and loads `compositions/card.html`. The centered “Q4 Review” title stays visible while four bars draw in sequence, with the fourth in gold.

**CLI check: passed** (HyperFrames 0.10.49, exit code 0). `hyperframes check --strict --json --snapshots --no-cache` ran in Chrome and reported 0 errors and 0 warnings. All 5 contrast checks passed. The only informational note, `audio_none`, reflects the intentionally silent card.

I verified the title in snapshots at 0, 1.5, 3 and 5.967 seconds. No MP4 was exported.
