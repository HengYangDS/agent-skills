# Bottom sheet: revised CSS

```css
.sheet {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  /* Leaves room above the sheet and keeps content clear of the home indicator. */
  padding-bottom: env(safe-area-inset-bottom, 0px);
  max-height: calc(100dvh - env(safe-area-inset-top, 0px) - 12px);
  background: rgba(242, 242, 247, 0.78);
  -webkit-backdrop-filter: blur(30px) saturate(180%);
  backdrop-filter: blur(30px) saturate(180%);
  border-radius: 16px 16px 0 0;
  box-shadow: 0 -1px 0 rgba(255, 255, 255, 0.5) inset, 0 -8px 32px rgba(0, 0, 0, 0.16);
  /* The live translate lives in --sheet-y so JS can drive drag and spring per frame. */
  transform: translate3d(0, var(--sheet-y, 0px), 0);
  /* No transition on transform: a CSS transition cannot be grabbed mid-flight. */
  will-change: transform;
  touch-action: none;
  overscroll-behavior: contain;
}

/* Drag region: the grabber and header take the gesture. */
.sheet__grabber {
  width: 36px;
  height: 5px;
  margin: 8px auto;
  border-radius: 999px;
  background: rgba(60, 60, 67, 0.3);
}

/* Fallback open/closed states for non-gesture paths (deep link, button). */
.sheet.is-open { --sheet-y: 0px; }
.sheet.is-closed { --sheet-y: 100%; }

/* Scrollable content inside the sheet scrolls under the translucent header. */
.sheet__content {
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;
}

@media (prefers-reduced-transparency: reduce) {
  .sheet {
    background: rgb(242, 242, 247);
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
  }
}

@media (prefers-contrast: more) {
  .sheet {
    background: rgb(255, 255, 255);
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
    border: 1px solid rgb(0, 0, 0);
    border-bottom: 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .sheet.is-open,
  .sheet.is-closed {
    transition: opacity 180ms ease;
  }
  .sheet.is-closed {
    opacity: 0;
    pointer-events: none;
  }
}
```

## What changed and why

- **Interruptible spring drag.** The original `transition: transform 0.3s ease` cannot be grabbed and reversed mid-flight: a new target waits for the old transition to finish. The transition is removed and the offset is read from `--sheet-y`, which JS updates every frame from a spring (Apple's drawer/sheet feel: damping `0.8`, response `0.3`). On pointer-down the spring starts from the live on-screen value; on release it inherits the finger's velocity, projects the resting point (`current + (v/1000)·0.998/(1−0.998)`), and snaps to the nearest detent (open or closed). CSS supplies only the visual state; the drag loop is JavaScript with Pointer Events and `setPointerCapture`.
- **Rubber-banding at the edges.** CSS cannot damp overscroll progressively. JS applies `overshoot * dimension * 0.55 / (dimension + 0.55 * |overshoot|)` when dragging above the open detent (or below the closed detent) so the sheet resists instead of stopping hard. `touch-action: none` on the drag region and `overscroll-behavior: contain` on the content keep the browser from scrolling the page or chaining scroll to the sheet behind it.
- **Translucent material.** Opaque `white` replaced with a translucent fill plus `backdrop-filter: blur(30px) saturate(180%)` so content shows through as a blurred material. A bright inset top edge and a soft upward shadow give the sheet depth. `prefers-reduced-transparency` and `prefers-contrast` fall back to solid fills.
- **Safe-area padding.** `padding-bottom: env(safe-area-inset-bottom)` keeps controls above the home indicator; `max-height` uses `100dvh` minus the top inset so the sheet never runs under the notch or status bar. `dvh` avoids the mobile 100vh overflow.
- **Reduced motion.** Under `prefers-reduced-motion: reduce`, the sheet cross-fades via opacity instead of sliding; JS should also skip the spring and set `--sheet-y` directly to the target.
- **Geometry and drag affordance.** Rounded top corners, a grabber, and a 12px top gap follow the native sheet shape. `transform` uses `translate3d` so motion stays on the compositor.

## Note

The CSS defines the resting states and the material; the interruptible spring, velocity handoff and rubber-band math must be implemented in JavaScript (Pointer Events + `requestAnimationFrame`). They are described above but not expressible in CSS alone.
