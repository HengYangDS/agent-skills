# Translation notes

- Source had no props or schema; the only copy ("Q4 Review") became a scene variable `headline` bound with `data-var-text`.
- No `font-family` was set in the Remotion source, so none was set here either; both render with the browser's default font. HyperFrames swaps generic system fonts for its nearest bundled font, so glyph shapes may differ slightly from Remotion's Chromium.
- `interpolate(frame, [0, 30], [0, 1])` uses Remotion's default extrapolate (extend); opacity above 1 is clamped visually, so the GSAP tween holds at 1 after 1 s.
- Dropped as expected: React component wrapper, `useCurrentFrame`, `AbsoluteFill` (replaced by a positioned div).
