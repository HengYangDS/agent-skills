# Review: `motion.css` against a high craft bar

Summary: all four rules fail the craft bar. Every animated property in the file either triggers layout (`margin-top`, `width`, `top`) or targets `all`, the only easing is `ease-in`/default, hover durations are 4x the UI budget, there is no press state, no hover-capability gate, and no reduced-motion handling.

| Before | After | Why |
| --- | --- | --- |
| `.menu { transition: all 1.2s ease-in; }` | `.menu { transition: transform 180ms var(--ease-out), background-color 180ms ease; }` | `all` animates every changing property (including layout ones) and hides what is being transitioned. Hover feedback should stay under 300ms; 1.2s delays the response so much it reads as lag, and `ease-in` starts slow, the worst choice for immediate feedback. Name the exact properties and use a strong ease-out such as `cubic-bezier(0.23, 1, 0.32, 1)`. |
| `.menu:hover { margin-top: 40px; width: 120%; }` | `.menu:hover { transform: translateY(-4px); }` (or a color/background change) | `margin-top` and `width` trigger reflow and repaint on every frame, and shifting a 2nd item by 40px pushes siblings and can cause hover flicker as the element moves out from under the cursor. `width: 120%` also overflows its container. Use `transform` only; it stays on the compositor. |
| `.menu:hover { ... }` with no capability query | `@media (hover: hover) and (pointer: fine) { .menu:hover { ... } }` | Touch devices fire `:hover` on tap, leaving the menu stuck in its hovered state until the next tap elsewhere. Gate hover effects to real pointer devices. |
| No press state on `.menu` | `.menu:active { transform: scale(0.97); }` with `transition: transform 160ms var(--ease-out)` | Pressable elements need immediate press feedback (100-160ms, scale 0.95-0.98) so the interface feels like it heard the click. |
| `.modal { animation: bounce 3s infinite; }` | Remove the loop. For a one-shot entrance use a transition on `transform`/`opacity` (e.g. 250ms `--ease-out`) driven by a state class or `@starting-style`; if a bounce is genuinely required, make it finite. | A perpetual 3s bounce on a modal is decorative, distracting, and competes with the task the user is trying to complete. Keyframes restart from zero and cannot be interrupted or retargeted; transitions can. |
| `@keyframes bounce { from { top: 0; } to { top: 10px; } }` | `@keyframes bounce { from { transform: translateY(0); } to { transform: translateY(10px); } }` | `top` is a layout property: it repaints/reflows every frame instead of compositing. Also, `top` only applies to positioned elements, so unless `.modal` sets `position`, this animation is a silent no-op. `transform: translateY()` works regardless of positioning. |
| `3s infinite` with default timing and direction | Drop `infinite`; if looping is truly needed, use `animation-direction: alternate` with `ease-in-out` and a short cycle | With the default `direction: normal` and `fill-mode: none`, each 3s iteration jumps abruptly from `top: 10px` back to `top: 0`, which looks broken. `ease` on a single 10px move is also imperceptible; 3s is far past the 300ms UI budget for anything interactive. |
| No `prefers-reduced-motion` rule | Add a `@media (prefers-reduced-motion: reduce)` block that removes transform motion and infinite loops, keeping only opacity/color changes (or `animation: none`) | Continuous and positional motion can trigger vestibular discomfort. Reduced motion means fewer and gentler animations, not necessarily zero. |

## Suggested replacement

```css
:root {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
}

.menu {
  transition: transform 160ms var(--ease-out), background-color 180ms ease;
}

@media (hover: hover) and (pointer: fine) {
  .menu:hover {
    transform: translateY(-2px);
    background-color: var(--menu-hover-bg, rgba(0, 0, 0, 0.04));
  }
}

.menu:active {
  transform: scale(0.97);
}

/* Modal entrance as a transition, interruptible and compositor-only. */
.modal {
  opacity: 1;
  transform: translateY(0);
  transition: opacity 200ms var(--ease-out), transform 250ms var(--ease-out);
}

.modal[data-closed] {
  opacity: 0;
  transform: translateY(10px);
}

@media (prefers-reduced-motion: reduce) {
  .menu,
  .modal {
    transition-property: opacity, background-color;
    transition-duration: 120ms;
  }

  .menu:hover,
  .menu:active,
  .modal[data-closed] {
    transform: none;
  }
}
```

## Notes

- No layout-triggering properties (`margin`, `width`, `top`, `height`, `padding`) should appear in any transition or keyframe. Only `transform` and `opacity` are safe to animate; colors are acceptable for hover state changes.
- No duration in the file sits in the 100-300ms UI range: `1.2s` on a hover and `3s` infinite on a modal.
- `ease-in` and the default `ease` are too weak for intentional motion; define custom curves once as custom properties and reuse them.
- The file has no `:focus-visible` styling, so keyboard users get no hover-equivalent state; consider matching `.menu:hover` styles on `.menu:focus-visible` inside the same media-independent rules.
