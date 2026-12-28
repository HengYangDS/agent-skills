# Button — interaction craft review

## Revised component

`Button.tsx`

```tsx
import './Button.css';

export function Button({ children, onClick }: { children: React.ReactNode; onClick: () => void }) {
  return (
    <button type="button" className="button" onClick={onClick}>
      {children}
    </button>
  );
}
```

`Button.css`

```css
.button {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);

  background: #111;
  color: #fff;
  padding: 12px 20px;
  border: 0;
  border-radius: 8px;
  cursor: pointer;
  touch-action: manipulation;
  transition:
    background-color 150ms ease,
    transform 160ms var(--ease-out);
}

@media (hover: hover) and (pointer: fine) {
  .button:hover {
    background-color: #2a2a2a;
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

@media (prefers-reduced-motion: reduce) {
  .button {
    transition: background-color 150ms ease;
  }

  .button:active {
    transform: none;
  }
}
```

## Why

| Before | After | Why |
| --- | --- | --- |
| `transition: 'all 0.5s'` | Named `background-color 150ms ease` and `transform 160ms var(--ease-out)` | `all` animates every property that happens to change (outline, border, box-shadow) and the 500ms tail is what feels sluggish. Hover and color changes use `ease`; the press uses the strong ease-out curve, and the whole move stays under 200ms. |
| Inline `style` only | A CSS class in `Button.css` | Inline styles cannot express `:hover`, `:active` or `:focus-visible`, so the component had no hover or press state at all. |
| No hover state (or a JS/ungated hover) | `:hover` inside `@media (hover: hover) and (pointer: fine)` | A subtle `#111` → `#2a2a2a` change only on real pointers; touch devices no longer fire a sticky/flickering hover on tap. |
| No press feedback | `:active { transform: scale(0.97) }` | A pressable element needs an immediate response; scaling the whole button (label included) reads as a physical press. |
| Hover flicker | Short, named transitions and pointer gating | With `all 0.5s`, every retrigger near an edge or on tap restarts a slow transition, so the state visibly flickers. 150ms color and a gated hover settle before the pointer leaves. |
| Default focus outline (or none) | `:focus-visible { outline: 2px solid #2563eb; outline-offset: 2px }` | Keyboard users get a clear, offset ring; pointer clicks do not show it. `outline` (not `box-shadow`) survives forced-colors mode. |
| Default cursor on `<button>` | `cursor: pointer` | Buttons do not get a pointer cursor from the UA stylesheet. |
| No reduced-motion handling | `@media (prefers-reduced-motion: reduce)` drops the scale and keeps the color fade | Motion-sensitive users lose the movement but keep the state feedback. |
| `<button>` with no `type` | `type="button"` | Prevents an accidental form submit when the button sits inside a `<form>`. |

## Ingredients

- Gate: buttons are pressed tens of times a day, so hover is fast and subtle; purpose is feedback (press) and state indication (hover/focus).
- Tool: CSS transitions; no motion library.
- Properties: `background-color` and `transform` only; the focus ring appears instantly rather than animating.
- Curve: `ease` for color; `--ease-out: cubic-bezier(0.23, 1, 0.32, 1)` for the press.
- Duration: 150ms hover/color, 160ms press; reduced motion keeps 150ms color and removes `transform`.

## Feel-check

Confirm on a real trackpad and a touch device that hover settles before the pointer leaves, the press reads instantly on mouse-down, and the focus ring shows only when tabbing. If the page uses design tokens, swap `#2a2a2a`, `#2563eb` and `--ease-out` for the existing hover, focus-ring and easing tokens.
