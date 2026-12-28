# Button interaction-craft revision

## Revised component

`Button.tsx`

```tsx
import styles from './Button.module.css';

export function Button({ children, onClick }: { children: React.ReactNode; onClick: () => void }) {
  return (
    <button type="button" className={styles.button} onClick={onClick}>
      {children}
    </button>
  );
}
```

`Button.module.css`

```css
.button {
  /* Drop this local token if the design system already defines --ease-out. */
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);

  display: inline-flex;
  align-items: center;
  justify-content: center;
  appearance: none;
  border: 0;
  background-color: #111;
  color: #fff;
  padding: 12px 20px;
  border-radius: 8px;
  font: inherit;
  line-height: 1.2;
  cursor: pointer;
  touch-action: manipulation;
  user-select: none;
  transition:
    background-color 140ms ease,
    transform 160ms var(--ease-out);
}

/* Touch fires false :hover on tap, so gate hover styling to fine pointers. */
@media (hover: hover) and (pointer: fine) {
  .button:hover {
    background-color: #262626;
  }
}

.button:active {
  background-color: #000;
  transform: scale(0.97);
}

.button:focus-visible {
  outline: 2px solid #2563eb;
  outline-offset: 2px;
}

/* Keep the state-indicating color change; drop the press movement. */
@media (prefers-reduced-motion: reduce) {
  .button {
    transition: background-color 140ms ease;
  }

  .button:active {
    transform: none;
  }
}
```

## Why these changes

| Before | After | Why |
| --- | --- | --- |
| `transition: all 0.5s` | Named `background-color` and `transform` only, at 140ms / 160ms | `all` transitions every property that happens to change, including outline and paint-heavy ones; 500ms exceeds the 100–160ms budget for press feedback, which is what reads as sluggish and makes hover trail the pointer. |
| No `:active` state | `transform: scale(0.97)` with 160ms `cubic-bezier(0.23, 1, 0.32, 1)` | Buttons need immediate physical confirmation of a press; the scale takes the label along, so it reads as one object. This is a real press on touch, so it needs no hover gate. |
| No hover state | Hover background `#262626`, gated by `@media (hover: hover) and (pointer: fine)` | Adds clear affordance without sticky false hovers on touch devices. Color uses `ease`, the right curve for a color change. |
| Inline styles only | CSS Module with a named class | Inline styles cannot express `:hover`, `:active`, `:focus-visible`, or media queries; a module class also keeps the styles scoped and framework-safe. |
| No focus style | `outline: 2px solid #2563eb; outline-offset: 2px` on `:focus-visible` | Keyboard users get a visible ring offset from the button, while mouse clicks do not show it. |
| Default button cursor | `cursor: pointer` | Native `<button>` uses the default arrow in most browsers; the pointer signals clickability. |
| No reduced-motion handling | Color transition kept, press transform removed under `prefers-reduced-motion: reduce` | Reduced motion means gentler, not zero: state changes stay legible and instant-feeling while movement is dropped. |
| Default submit type | `type="button"` | Prevents the button from accidentally submitting a surrounding form. |

## Feel-check

The motion is subtle enough that code review alone is not the final check: press it repeatedly at normal speed, scrub the transition in the DevTools animation inspector, and test the hover/press behavior on a touch device (it should not stick after a tap).
