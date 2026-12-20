# Animation Audit — Fix Plan

Scope: `src/dropdown.css`, `src/toast.css`. No code was changed.
Values follow `review-animations/STANDARDS.md` (Emil Kowalski's craft bar).

Verdict: **Block** — `ease-in` on UI enter/exit, `scale(0)` entrance, keyframes on a rapidly-added element, and no reduced-motion handling.

Shared tokens (define once, use in both files):

```css
:root {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
}
```

## Findings

| # | Priority | Location | Before | After | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | P0 | `toast.css:1` | `from { transform: scale(0); opacity: 0; }` | Start from `transform: scale(0.97); opacity: 0` | Never animate from `scale(0)`; nothing in the real world appears from nothing. |
| 2 | P0 | `toast.css:1-2` | `@keyframes toast-in` + `animation: toast-in 300ms ease-in forwards` | Transition on the resting state, entered via `@starting-style` (see below); `transition: transform 400ms ease, opacity 400ms ease` | Keyframes restart from zero and cannot be interrupted; toasts are added rapidly. `ease-in` delays the visible moment; the documented toast exception is 400ms `ease`. |
| 3 | P0 | `dropdown.css:1` | `transition: opacity 200ms ease-in, transform 200ms ease-in` | `transition: opacity 200ms var(--ease-out), transform 200ms var(--ease-out)` | `ease-in` on a UI enter/exit is a block; the built-in easing is also too weak. 200ms sits inside the 150–250ms dropdown budget. |
| 4 | P1 | `dropdown.css` (missing) | No `prefers-reduced-motion` rule | Reduced-motion override: opacity only, no translate (see below) | Movement must be dropped under reduced motion; keep the opacity change, not zero animation. |
| 5 | P1 | `toast.css` (missing) | No `prefers-reduced-motion` rule | Reduced-motion override: opacity fade 200ms `ease`, no scale (see below) | Same rule: keep the comprehension cue, remove movement. |
| 6 | P2 | `dropdown.css:1` | Closed `.menu` stays in the layout at `opacity: 0` | Add `pointer-events: none` on `.menu` and `pointer-events: auto` on `.menu.open`, plus `visibility: hidden` / `visibility: visible` if it should leave the tab order | An invisible menu still takes clicks and focus; unrelated to motion feel but found in the same rule. |

## Target CSS

### `src/dropdown.css`

```css
.menu {
  opacity: 0;
  transform: translateY(-8px);
  pointer-events: none;
  transition: opacity 200ms var(--ease-out), transform 200ms var(--ease-out);
}
.menu.open {
  opacity: 1;
  transform: translateY(0);
  pointer-events: auto;
}
@media (prefers-reduced-motion: reduce) {
  .menu { transition: opacity 200ms ease; transform: none; }
  .menu.open { transform: none; }
}
```

### `src/toast.css`

```css
.toast {
  opacity: 1;
  transform: translateY(0) scale(1);
  transition: transform 400ms ease, opacity 400ms ease;
}
@starting-style {
  .toast { opacity: 0; transform: translateY(100%) scale(0.97); }
}
@media (prefers-reduced-motion: reduce) {
  .toast { transition: opacity 200ms ease; }
  @starting-style { .toast { opacity: 0; transform: none; } }
}
```

`translateY(100%)` is relative to the toast's own height and matches the standard toast entry; it replaces the hardcoded scale-only entrance. If the project cannot rely on `@starting-style`, keep the transition and toggle it from a `data-mounted` attribute set in the first frame.

## Order of work

1. Toast entrance (findings 1, 2) — feel-breaking and performance-adjacent.
2. Dropdown easing (finding 3).
3. Reduced-motion rules (findings 4, 5).
4. Closed-menu pointer events (finding 6).
