# Bottom sheet: revised CSS

CSS cannot make a drag interruptible, carry velocity, project momentum, or
rubber-band; those live in one Pointer Events handler. This stylesheet gives
that handler the right surface and keeps out of its way.

```css
.sheet {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  /* dvh tracks the dynamic viewport so the sheet does not jump when mobile
     browser chrome hides/shows. */
  height: 60dvh;
  max-height: calc(100dvh - env(safe-area-inset-top));
  box-sizing: border-box;

  /* Translucent material: sheet content scrolls underneath it. */
  background: rgba(248, 248, 250, 0.82);
  -webkit-backdrop-filter: blur(28px) saturate(180%);
  backdrop-filter: blur(28px) saturate(180%);
  border-radius: 16px 16px 0 0;
  /* Bright top edge reads as light catching the material; the shadow lifts
     it above the dimmed page. */
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.55),
    0 -8px 32px rgba(0, 0, 0, 0.18);
  overflow: hidden;

  /* Bottom inset belongs to the sheet, not to a child that could be scrolled
     or covered by the home indicator. */
  padding-bottom: calc(16px + env(safe-area-inset-bottom));
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);

  /* Position is a single custom property. JS writes the live (presentation)
     value here on every pointermove and spring frame, so an interrupted
     gesture starts from exactly what is on screen. No CSS transition on
     transform: it would fight the finger and could not be reversed mid-flight. */
  --sheet-y: 100%;
  transform: translate3d(0, var(--sheet-y), 0);
  will-change: transform;
}

/* Class state is only a fallback for non-JS / initial paint; inline --sheet-y
   set by the JS spring overrides it. */
.sheet.open   { --sheet-y: 0%; }
.sheet.closed { --sheet-y: 100%; }

/* The drag area must opt out of browser scrolling/zooming so the pointer stream
   is continuous; the scrollable content inside keeps its own scrolling. */
.sheet__drag {
  touch-action: none;
  padding: 8px 0 4px;
  display: flex;
  justify-content: center;
  cursor: grab;
}
.sheet__drag:active { cursor: grabbing; }

/* iOS grabber: a visible affordance that the surface can be dragged. */
.sheet__grabber {
  width: 36px;
  height: 5px;
  border-radius: 999px;
  background: rgba(60, 60, 67, 0.3);
}

.sheet__content {
  height: 100%;
  overflow-y: auto;
  /* Keep scroll chaining from dragging the page underneath. */
  overscroll-behavior: contain;
  -webkit-overflow-scrolling: touch;
  padding: 0 16px;
}

/* Reduced motion: no slide/spring, no overshoot or bounce. The sheet still
   follows the finger during direct manipulation (that is the user's own
   motion), but open/close snaps or cross-fades. JS must also skip the spring
   and velocity projection when this matches. */
@media (prefers-reduced-motion: reduce) {
  .sheet {
    transition: opacity 150ms ease;
  }
  .sheet.closed { opacity: 0; pointer-events: none; }
  .sheet.open   { opacity: 1; }
}

/* Reduced transparency or increased contrast: replace the material with a
   solid, defined surface so text stays legible and no blur cost is paid. */
@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  .sheet {
    background: #ffffff;
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
    border-top: 1px solid rgba(0, 0, 0, 0.15);
  }
}
```

## What the JS handler must do (not expressible in CSS)

- **1:1 drag / interruptible spring:** pointerdown on `.sheet__drag` (and the
  sheet header) calls `setPointerCapture`; pointermove writes `--sheet-y` from
  the live presentation value, never from the target. Release runs a spring
  with Apple's sheet values (damping ~0.8, response ~0.3) initialized with the
  pointer's release velocity, so grabbing a moving sheet reverses it without a
  jump.
- **Momentum projection:** pick the destination (open detent vs. closed) from
  `current + (v / 1000) * 0.998 / (1 - 0.998)`, not from the release point.
- **Rubber-banding:** above the open detent, map overshoot through
  `overshoot * dim * 0.55 / (dim + 0.55 * abs(overshoot))` before writing
  `--sheet-y`; below the closed position, do the same downward. The CSS never
  clamps the transform, so the banded value is what shows.
- **Reduced motion:** check `matchMedia('(prefers-reduced-motion: reduce)')`
  on each release; snap to the destination with no spring and no bounce.

## Why each change

1. **Interruptible spring drag** — the original `transition: transform 0.3s
   ease` is a scripted animation: it cannot be grabbed mid-flight and always
   runs its full 300 ms from the logical target. Replaced with a custom-property
   transform that JS drives frame by frame; CSS transitions are removed so
   nothing fights the pointer, and `.sheet__drag` uses `touch-action: none` and
   pointer capture so tracking stays continuous.
2. **Rubber-banding** — the original has a hard stop at both ends. The CSS
   leaves `--sheet-y` unclamped and gives the sheet a drag surface; the
   progressive resistance is applied by JS (formula above), and
   `overscroll-behavior: contain` stops the page underneath from scrolling
   while the sheet is at its edge.
3. **Translucent material** — flat `white` reads as a web dialog. Replaced with
   a semi-transparent background plus `backdrop-filter: blur(28px)
   saturate(180%)` (with the `-webkit-` prefix for Safari), a bright inset top
   highlight, a lift shadow, 16px top corners, and a grabber. Content scrolls
   under the sheet as iOS does. A solid-surface fallback covers reduced
   transparency and high contrast.
4. **Safe-area padding** — `env(safe-area-inset-bottom/left/right)` keeps
   content clear of the home indicator and landscape notch; the bottom inset is
   padding on the sheet itself so it cannot be scrolled away. `60dvh` and
   `max-height: calc(100dvh - env(safe-area-inset-top))` replace `60vh`, which
   jumps when the mobile URL bar collapses and can exceed the visible viewport.
5. **Reduced motion** — under `prefers-reduced-motion: reduce` the sheet swaps
   the slide/spring for a short opacity cross-fade (snapping when open/closed),
   with no overshoot; direct finger tracking still works because the user is
   driving it. The JS mirrors this by skipping the spring and momentum
   projection.
