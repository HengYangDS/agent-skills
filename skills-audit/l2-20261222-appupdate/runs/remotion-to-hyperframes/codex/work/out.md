# Title import

**Import level — Native.** The title and its background are editable HTML and CSS. One GSAP tween fades them in together over the first second. The composition stays at 1920 × 1080 and 30 fps for 5 seconds (150 frames).

## Files created

- `index.html` defines the HyperFrames composition, the graphics track and the Studio variables for the title, text color and background color.
- `compositions/title.html` contains the centered 80 px title, full-frame background and linear fade.
- `out.md` records the import and verification.

HyperFrames also generated local check results, preview cache and project state under `.hyperframes/`. The original `src/` files and `package.json` are unchanged.

## Verification

HyperFrames passed its browser checks. Its empty-first-frame warning matches the source's zero initial opacity. The GSAP opacity matched the source formula within 0.000001 at all 150 frame times. Snapshots confirmed the fade, the final hold and changes to all three variables in a temporary copy. No Remotion reference video was available for a pixel comparison.
