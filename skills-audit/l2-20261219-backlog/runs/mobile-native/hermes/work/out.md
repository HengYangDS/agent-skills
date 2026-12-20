# Mobile-native fixes

## What changed

All four fixes are in `style.css`; `index.html` already had `width=device-width, initial-scale=1` and no zoom-blocking, so it stays as is.

| Symptom | Cause | Fix |
| --- | --- | --- |
| Page height jumps when the URL bar shows/hides | `100vh` is the tallest viewport, not the visible one | `.bar`: `height: 100dvh` with a `100vh` fallback line above for old browsers |
| Gray flash on tap | `* { -webkit-tap-highlight-color: rgba(0,0,0,0.2) }` painted a highlight on every tap | `html { -webkit-tap-highlight-color: transparent }` |
| Hover background sticks after tap | Touch fakes `:hover` on first tap and keeps it until you tap elsewhere | `.card:hover` moved inside `@media (hover: hover) and (pointer: fine)` |
| Input zooms page on focus | `.search` was `14px`; iOS Safari zooms any input under `16px` and never zooms back | `.search { font-size: 16px }` |

Two small extras that follow from the above: `.card` got an `:active` background (`#ccc`) because the tap highlight was the only press feedback, and `touch-action: manipulation` on `.card` drops the double-tap-zoom wait. `-webkit-text-size-adjust: 100%` stops iOS font inflation in landscape.

No `user-scalable=no` or `maximum-scale=1` was added: zoom stays available, the 16px input removes the reason it was happening.

## Revised `index.html` (unchanged)

```html
<!doctype html>
<html><head><meta name='viewport' content='width=device-width, initial-scale=1'><link rel='stylesheet' href='style.css'></head><body>
<header class='bar'>Shop</header>
<button class='card'>Buy now</button>
<input class='search' placeholder='Search'>
</body></html>
```

## Revised `style.css`

```css
html { -webkit-tap-highlight-color: transparent; -webkit-text-size-adjust: 100%; }
.bar { height: 100vh; height: 100dvh; background: #eee; }
.card { padding: 12px; touch-action: manipulation; }
.card:active { background: #ccc; }
@media (hover: hover) and (pointer: fine) {
  .card:hover { background: #ddd; }
}
.search { font-size: 16px; }
```

## What needs a real phone

Tap highlight, sticky hover, input zoom and the URL-bar height jump only reproduce on real iOS/Android hardware, not in desktop browser device emulation. The CSS is correct per platform behaviour, but the four symptoms still need a quick check on a phone to call them fixed.

Skipped: safe-area insets / `viewport-fit=cover` and `overscroll-behavior` were not asked for, so they are not included.
