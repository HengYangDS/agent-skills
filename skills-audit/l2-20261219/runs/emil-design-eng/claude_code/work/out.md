# Button: interaction review

## Revised component

`Button.tsx`

```tsx
import './Button.css';

export function Button({ children, onClick }: { children: React.ReactNode; onClick: () => void }) {
  return (
    <button type="button" className="ui-button" onClick={onClick}>
      {children}
    </button>
  );
}
```

`Button.css`

```css
.ui-button {
  background-color: #111;
  color: #fff;
  padding: 12px 20px;
  border: 0;
  border-radius: 8px;
  cursor: pointer;
  /* Press uses a strong ease-out; colour change uses plain ease. */
  transition:
    transform 160ms cubic-bezier(0.23, 1, 0.32, 1),
    background-color 150ms ease;
}

/* Only real pointers get hover, so a tap never leaves a stuck hover colour. */
@media (hover: hover) and (pointer: fine) {
  .ui-button:hover {
    background-color: #2a2a2a;
  }
}

.ui-button:active {
  transform: scale(0.97);
}

.ui-button:focus-visible {
  outline: 2px solid #2563eb;
  outline-offset: 2px;
}

/* Reduced motion: keep the colour feedback, drop the movement. */
@media (prefers-reduced-motion: reduce) {
  .ui-button {
    transition: background-color 150ms ease;
  }

  .ui-button:active {
    transform: none;
  }
}
```

## Why

| Before | After | Why |
| --- | --- | --- |
| `transition: 'all 0.5s'` | `transform 160ms cubic-bezier(0.23, 1, 0.32, 1), background-color 150ms ease` | `all` animates every property that changes, including any that outside hover CSS or a parent re-render touches, so changes lag and fight each other. Name the two properties that should move. |
| 500 ms, default `ease` | 160 ms for the press, 150 ms for the colour | A press seen dozens of times a day must answer within 100–160 ms. At 500 ms the colour is still on its way in when the pointer has left, which reads as sluggish and, on quick passes, as flicker. |
| No easing chosen for the press | Strong ease-out `cubic-bezier(0.23, 1, 0.32, 1)` | It moves most in the first frames, the moment the user watches, so the press feels instant. The built-in curves are too weak. |
| No press feedback | `:active { transform: scale(0.97) }` | The button shrinks a little under the finger, confirming the click was heard. `transform` runs on the compositor and does not move the layout. |
| Hover not expressible (inline styles have no `:hover`) | Hover changes only `background-color`, inside `@media (hover: hover) and (pointer: fine)` | Hover changes colour, never size or position, so the edge cannot slide out from under the pointer and toggle hover on and off. Touch devices fire hover on tap and keep it; the media query stops that stuck state. |
| No focus style beyond the browser default | `:focus-visible { outline: 2px solid #2563eb; outline-offset: 2px }` | Keyboard users get a clear ring, mouse users get none. The blue has about 5:1 contrast on a white page and the offset keeps it clear of the dark fill. |
| Default arrow cursor | `cursor: pointer` | Signals that the element is clickable. |
| No reduced-motion handling | `prefers-reduced-motion: reduce` keeps the colour transition and removes the scale | Reduced motion means less movement, not no feedback: the colour change still confirms hover, the scale is dropped. |
| `<button>` with no `type` | `type="button"` | Inside a `<form>` the default type is `submit`, so a plain click would submit the form. |
| Browser default border shown once `background` is set | `border: 0` | Setting a background drops the native appearance and exposes the 2 px outset border, which does not belong on a flat dark button. |
| Styles inline | Styles in `Button.css` with one class | Inline styles cannot express `:hover`, `:active`, `:focus-visible` or media queries. The class is prefixed (`ui-button`) to avoid collisions in a global stylesheet. |

## Notes

- The original code has no hover rule of its own, so the flicker most likely comes from hover styling applied elsewhere being driven through the 500 ms `all` transition, or from a hover effect that changes size. Both are removed by the rows above; the exact source in the app was not seen.
- `import './Button.css'` assumes the bundler handles CSS imports (Vite, Next.js, CRA do). With CSS Modules, rename to `Button.module.css` and use `className={styles.button}`.
- The hover colour `#2a2a2a` and ring colour `#2563eb` are placeholders; replace them with the design tokens if the project has them.
