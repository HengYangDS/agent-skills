# Title — HyperFrames import

**Import level: Native (HTML, CSS and GSAP).** The centered 80 px title and its background fade in together over the first second and hold through frame 149. The composition is 1920 × 1080 at 30 fps for 5 seconds (150 frames).

## Files created

- `index.html` — HyperFrames entry point, scene timing and editable defaults for the title, text color and background color.
- `compositions/title.html` — full-frame layout and linear opacity animation.
- `out.md` — this import record.

Open this directory in HyperFrames Studio and use **Variables**. In 0.10.51, Studio labels these bindings `unused`, but changing all three values updated the preview and Reset restored `Q4 Review`, white text and the dark background.

HyperFrames passed its browser check. The empty first frame is intentional. Across all 150 frames, forward and backward, opacity matched `min(frame / 30, 1)` within 0.0001. No Remotion reference video was supplied for a pixel comparison.
