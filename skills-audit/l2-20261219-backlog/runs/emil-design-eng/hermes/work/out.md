# Button review

## Revised component

```tsx
const css = `
.btn {
  background: #111;
  color: #fff;
  padding: 12px 20px;
  border: 0;
  border-radius: 8px;
  font: inherit;
  cursor: pointer;
  touch-action: manipulation;
  -webkit-tap-highlight-color: transparent;
  transition: transform 160ms cubic-bezier(0.23, 1, 0.32, 1),
    background-color 150ms ease;
}
@media (hover: hover) and (pointer: fine) {
  .btn:hover { background-color: #2a2a2a; }
}
.btn:active {
  transform: scale(0.97);
  transition-duration: 100ms;
}
.btn:focus-visible {
  outline: 2px solid #111;
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  .btn { transition: background-color 150ms ease; }
  .btn:active { transform: none; background-color: #000; }
}
`;

export function Button({ children, onClick }: { children: React.ReactNode; onClick: () => void }) {
  return (
    <>
      <style>{css}</style>
      <button type="button" className="btn" onClick={onClick}>
        {children}
      </button>
    </>
  );
}
```

## What was wrong, and why each change

| Before | After | Why |
| --- | --- | --- |
| `transition: all 0.5s` | `transition: transform 160ms cubic-bezier(0.23, 1, 0.32, 1), background-color 150ms ease` | `all` animates every property that happens to change, including layout- and paint-heavy ones; 500ms is over the 300ms ceiling for UI feedback and reads as sluggish. Named properties only, short durations, a strong ease-out so the response is immediate. |
| No press state | `.btn:active { transform: scale(0.97); transition-duration: 100ms; }` | Press feedback has to land within 100–160ms or the button feels dead. Press is faster (100ms) than release (160ms): react immediately, settle gently. Scale stays subtle (0.95–0.98) so text stays legible. |
| Hover on every pointer type | `@media (hover: hover) and (pointer: fine) { .btn:hover { ... } }` | Touch browsers latch `:hover` onto the element after a tap and clear it on the next tap elsewhere — that is the flicker. Gating hover behind a hover-capable, fine pointer removes sticky hover on touch without changing desktop behaviour. |
| No `cursor` | `cursor: pointer` | A `<button>` gets the default arrow; the hand cursor signals "this is clickable". |
| No visible focus handling | `.btn:focus-visible { outline: 2px solid #111; outline-offset: 2px; }` | `:focus-visible` shows a ring for keyboard users only, so mouse clicks stay clean. A solid 2px outline with offset is the accessible default; don't replace it with `outline: none`. Ring colour `#111` assumes a light page surface — on a dark surface switch it to a contrasting tone. |
| No reduced-motion handling | `@media (prefers-reduced-motion: reduce) { transition: background-color …; .btn:active { transform: none; background-color: #000; } }` | Reduced motion means remove movement, not feedback: the scale is dropped, colour transitions stay, and press is still confirmed by a darker fill. |
| Inline `style` only | Class + scoped `<style>` | Hover, `:active`, `:focus-visible` and media queries cannot be expressed inline without JS state, and JS-driven hover re-renders on every pointer enter/leave — the other source of flicker. |
| Missing `type` | `type="button"` | A bare `<button>` inside a form defaults to `type="submit"` and submits it on click. |
| — | `touch-action: manipulation` | Removes the ~300ms double-tap-zoom delay on touch, so taps register at once. |
| — | `-webkit-tap-highlight-color: transparent` | Suppresses the grey flash iOS/Android paint over the button on tap, which otherwise flashes on top of the press scale. |

## Notes

- Only `transform` and `background-color` transition; nothing here triggers layout.
- Assumes the page behind the button is light (focus ring colour `#111`). On a dark surface, change the outline to a light or accent colour with similar contrast.
- `<style>` is rendered once per instance. If the app renders many buttons, hoist `css` into one global stylesheet or the component library's base CSS; behaviour is identical either way.
