# Title import

**Level — Native (HTML, CSS and GSAP).** The title and background fade in together over one second and remain visible for four seconds. In HyperFrames Studio, select the title clip and edit its Title variable to change “Q4 Review”.

## Files created

- `index.html` mounts the five-second scene at 1920 × 1080 and 30 fps. It loads GSAP 3.15.1 from jsDelivr.
- `compositions/title.html` contains the editable text, centered layout, colors, 80 px type and fade timeline.
- `out.md` records the import and verification.

## Verification

The source scan found no blockers or warnings. A local GSAP test on a numeric target matched the expected visible opacity at all 150 frame times. The CLI launcher could not write to the npm cache, so Studio playback and rendered frame comparisons remain unverified.
