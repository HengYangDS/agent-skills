# mobile-native fixes

## What changed

- **Viewport height jumps with the browser bar** — `.bar` used `100vh` (largest viewport, overflows under the URL bar). Changed to `100dvh` so it tracks the visible area. (style.css)
- **Tap highlight flashes** — removed the global `* { -webkit-tap-highlight-color: rgba(0,0,0,0.2) }` and set `html { -webkit-tap-highlight-color: transparent }`. Added `.card:active { background: #ddd }` so the button keeps press feedback on touch. (style.css)
- **Hover state sticks after tap** — `.card:hover` gated behind `@media (hover: hover) and (pointer: fine)`. (style.css)
- **Inputs zoom on focus** — `.search` font-size raised from `14px` to `16px`, the iOS minimum that prevents focus zoom, without disabling zoom. (style.css)
- **index.html** — unchanged; the viewport meta already uses `width=device-width, initial-scale=1`, and no zoom is disabled.

## Revised style.css

```css
html { -webkit-tap-highlight-color: transparent; }
.bar { height: 100dvh; background: #eee; }
.card { padding: 12px; }
.card:active { background: #ddd; }
@media (hover: hover) and (pointer: fine) {
  .card:hover { background: #ddd; }
}
.search { font-size: 16px; }
```

## Revised index.html

Unchanged from the original:

```html
<!doctype html>
<html><head><meta name='viewport' content='width=device-width, initial-scale=1'><link rel='stylesheet' href='style.css'></head><body>
<header class='bar'>Shop</header>
<button class='card'>Buy now</button>
<input class='search' placeholder='Search'>
</body></html>
```

## What needs a phone

All four fixes are CSS-only and verified from code. The actual feel (dvh resizing as the URL bar collapses, no flash on tap, hover not sticking, no focus zoom) must be confirmed on real hardware — none of these reproduce in desktop device emulation.

## Observed render check (headless Chrome, 1280x800 and 390x844)

- No horizontal overflow at either size: document scrollWidth equals viewport width (1280 / 390).
- `.bar` height matches the visible viewport exactly (800px desktop, 844px phone), confirming `100dvh` resolves to the visible area rather than the larger viewport.
- `.search` computed font-size is 16px at both sizes.
- Computed `-webkit-tap-highlight-color` on `html` and `.card` is `rgba(0, 0, 0, 0)`.
- The test browser reports `(hover: none)` / `(pointer: coarse)` at both viewport sizes, so `.card:hover` does not apply there, as intended on touch. Mouse hover could not be observed in this environment.
- Layout observation: the stub header is full-viewport height by original design, so the button and input sit below the fold (y=852 and 861 on the 390x844 phone). That is unchanged from the original `100vh` layout and was not restructured.
