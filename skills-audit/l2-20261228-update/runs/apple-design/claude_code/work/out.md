# Bottom sheet review: native iOS feel

## Revised CSS

```css
.sheet {
  --sheet-spring: linear(
    0, 0.0446, 0.1443, 0.2643, 0.385, 0.4964, 0.5941, 0.6769, 0.7453, 0.8009,
    0.8455, 0.8808, 0.9085, 0.9301, 0.9468, 0.9596, 0.9694, 0.977, 0.9827,
    0.987, 0.9903, 0.9927, 0.9946, 0.9959, 0.997, 0.9978, 0.9983, 0.9988, 1
  );

  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  height: 60vh; /* fallback for browsers without dvh */
  height: 60dvh;
  max-height: calc(100dvh - env(safe-area-inset-top) - 12px);
  box-sizing: border-box;
  padding-bottom: env(safe-area-inset-bottom);
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);
  border-radius: 16px 16px 0 0;
  background: rgba(255, 255, 255, 0.72);
  -webkit-backdrop-filter: blur(30px) saturate(180%);
  backdrop-filter: blur(30px) saturate(180%);
  box-shadow: 0 -1px 0 rgba(0, 0, 0, 0.06), 0 -8px 32px rgba(0, 0, 0, 0.12);
  overscroll-behavior: contain;
  transform: translateY(0);
  visibility: visible;
  transition:
    transform 0.52s var(--sheet-spring),
    visibility 0s linear 0s;
}

.sheet.open {
  transform: translateY(0);
  visibility: visible;
}

.sheet.closed {
  transform: translateY(100%);
  visibility: hidden;
  transition:
    transform 0.52s var(--sheet-spring),
    visibility 0s linear 0.52s;
}

/* JS toggles .dragging on pointerdown; the finger drives transform directly. */
.sheet.dragging {
  transition: none;
  user-select: none;
  -webkit-user-select: none;
}

/* The drag surface (grabber/header). The sheet body keeps native scroll. */
.sheet-handle {
  touch-action: none;
}

@media (prefers-reduced-motion: reduce) {
  .sheet,
  .sheet.open {
    transform: none;
    opacity: 1;
    transition:
      opacity 200ms ease,
      visibility 0s linear 0s;
  }

  .sheet.closed {
    transform: none;
    opacity: 0;
    visibility: hidden;
    transition:
      opacity 200ms ease,
      visibility 0s linear 200ms;
  }
}

@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  .sheet {
    background: #fff;
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
  }
}
```

## Why each change

### 1. Spring instead of `0.3s ease`
`transition: transform 0.3s ease` is a fixed-duration curve; it starts slow and stops abruptly. Replaced with a `linear()` spring sampled from a critically damped spring (damping ratio 1.0, response 0.35 s, settles in ~0.52 s — the Apple sheet feel). Critically damped, not 0.8: an under-damped curve overshoots past `translateY(0)` and would lift the sheet's bottom edge off the viewport, showing a gap. Bounce belongs only on a momentum flick, where JS runs the spring (damping ~0.8, response 0.3) and clamps it at 0.

### 2. Interruptible drag (needs JS; CSS provides the hooks)
CSS transitions cannot carry velocity, so the real interruptible drag is a small JS contract that this CSS supports:
- On `pointerdown` on `.sheet-handle`: `setPointerCapture`, add `.dragging` (which kills the transition), and if the sheet is mid open/close animation read its live transform via `getComputedStyle(el).transform` and start dragging from that value — never from the target state.
- On `pointermove`: set `transform: translateY(<current + delta>)` 1:1 with the finger, respecting the grab offset.
- On `pointerup`: remove `.dragging` and let JS animate (Motion/Framer Motion spring, `velocity` = release velocity, or a rAF spring) to the chosen state. If the app instead just toggles `.open`/`.closed`, the CSS spring starts from the current computed value, which avoids a jump but loses the finger's velocity.
- `touch-action: none` is only on the handle, so content inside the sheet still scrolls natively.

### 3. Rubber-banding at the edges
Progressive resistance cannot be expressed in CSS. JS applies Apple's rubber-band function to the overshoot past either bound (above `0`, or below `100%`):

```js
rubberband(overshoot, dimension, 0.55) = overshoot * dimension * 0.55 / (dimension + 0.55 * Math.abs(overshoot))
```

`overscroll-behavior: contain` on the sheet stops scroll chaining and pull-to-refresh when the inner content hits its end.

### 4. Release: momentum projection, not nearest-boundary snap
On release, JS projects where the flick was heading with `current + (v / 1000) * d / (1 - d)` (`d = 0.998`), picks the nearer of open/closed to that projected point, and passes the release velocity into the spring. This is what makes a short flick throw the sheet.

### 5. Translucent material
`background: white` is opaque and reads as a web card. Native sheets are a translucent material over the content behind them: semi-transparent white plus `backdrop-filter: blur(30px) saturate(180%)` (with `-webkit-` prefix for iOS Safari), a faint bright top hairline and a soft upward shadow for depth, and 16px top corner radii like a native sheet. A scrim was not added because the original markup has no scrim element; pair the sheet with a dimming scrim when it is modal.

### 6. Safe areas and viewport height
- `padding-bottom: env(safe-area-inset-bottom)` (and left/right for landscape) keeps content clear of the home indicator and notch. This requires `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`; without `viewport-fit=cover` the env values are 0.
- `60vh` on iOS refers to the large viewport and overflows under the browser chrome; `60dvh` tracks the visible viewport (the `vh` line remains as a fallback).
- `max-height: calc(100dvh - env(safe-area-inset-top) - 12px)` keeps the sheet from covering the status bar on short screens, as native sheets do.

### 7. Closed state leaves the tab order
`.closed` gets `visibility: hidden`, delayed until the slide-out finishes (`visibility 0s linear 0.52s`), so the off-screen sheet is not focusable or tappable while hidden. On open, visibility flips immediately.

### 8. Reduced motion and reduced transparency
- `prefers-reduced-motion: reduce`: no slide and no spring. Open/close becomes a 200 ms opacity cross-fade; `transform: none` and opacity/visibility carry the state. The visibility delay still hides the closed sheet after the fade. JS should also skip the drag-follow transform in this mode and simply cross-fade on release.
- `prefers-reduced-transparency: reduce` / `prefers-contrast: more`: solid `#fff`, no blur, so text stays legible.

### What was deliberately left out
- `will-change: transform`: only add after profiling shows dropped frames.
- `z-index`: the host app owns stacking; the original had none.
- Dark mode: the original is light-only; a dark palette should come from the app's own tokens rather than a blind `prefers-color-scheme` override.
- Haptic snap on settle (iOS sheet detent click) is outside CSS; it would be a `navigator.vibrate`-less, platform-limited extra, not required for the motion feel.
