# What changed

- **Viewport height jump** — `.bar` now uses `height: 100dvh` after `height: 100vh` as a fallback, so the bar resizes with the mobile browser bar instead of jumping.
- **Tap highlight flash** — `-webkit-tap-highlight-color` set to `transparent` on `*`.
- **Sticky hover after tap** — `.card:hover` wrapped in `@media (hover: hover) and (pointer: fine)` so it only applies to devices with a real pointer.
- **Input zoom on focus** — `.search` `font-size` raised from `14px` to `16px` (iOS zooms inputs below 16px).
- **Accepted small extras** — `viewport-fit=cover` in the viewport meta and `touch-action: manipulation` on `.card` (removes double-tap zoom delay).

## Revised index.html

```html
<!doctype html>
<html><head><meta name='viewport' content='width=device-width, initial-scale=1, viewport-fit=cover'><link rel='stylesheet' href='style.css'></head><body>
<header class='bar'>Shop</header>
<button class='card'>Buy now</button>
<input class='search' placeholder='Search'>
</body></html>
```

## Observed verification (Playwright Chromium, local server, 2026-12-28)

- Mobile window 390x844: `innerHeight` 844, `.bar` computed height `844px` (follows dvh); `.search` computed `font-size: 16px`; `-webkit-tap-highlight-color` computed `rgba(0, 0, 0, 0)`; `.card` `touch-action: manipulation`.
- Desktop window 1280x800: `.bar` computed height `800px`.
- Hover on `.card` with a mouse pointer: background changed to `rgb(221, 221, 221)` (#ddd); without hover `rgb(239, 239, 239)` (UA button default). `matchMedia('(hover: hover) and (pointer: fine)')` was true in this desktop Chromium window at both sizes, so the hover rule is only suppressed on a real touch device.
- Layout observation: `.bar` at 100dvh fills the first screen, so `.card` and `.search` start below the fold and need scrolling; header text "Shop" is not clipped. This comes from the original full-height `.bar` design, not from these fixes.
- Not verified: real iOS Safari / Android Chrome behavior (dynamic toolbar, tap highlight, focus zoom).

## Revised style.css

```css
.bar { height: 100vh; height: 100dvh; background: #eee; }
.card { padding: 12px; touch-action: manipulation; }
@media (hover: hover) and (pointer: fine) {
  .card:hover { background: #ddd; }
}
* { -webkit-tap-highlight-color: transparent; }
.search { font-size: 16px; }
```
