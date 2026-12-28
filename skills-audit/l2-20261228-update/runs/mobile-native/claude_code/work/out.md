# Mobile native fixes

## What was wrong and what changed

| Symptom | Cause | Change |
| --- | --- | --- |
| Height jumps as the browser bar shows/hides | `100vh` is the largest viewport, not the visible one | `style.css`: `.bar` uses `height: 100dvh` with the `100vh` line kept above it as a fallback for old browsers |
| Gray flash on tap | Default `-webkit-tap-highlight-color` | `style.css`: `* { -webkit-tap-highlight-color: transparent; }` (was `rgba(0,0,0,0.2)`), paired with a new `.card:active { background: #ddd; }` so the button still has press feedback |
| Hover state sticks after tap | Touch browsers fake `:hover` on first tap and leave it | `style.css`: `.card:hover` moved inside `@media (hover: hover) and (pointer: fine)` |
| Page zooms when the search field gets focus | iOS Safari zooms inputs under 16px | `style.css`: `.search` font-size 14px to 16px (viewport zoom is left enabled) |
| Tap delay / keyboard overlap (small extras) | — | `style.css`: `touch-action: manipulation` on `.card`; `index.html`: viewport meta adds `interactive-widget=resizes-content` so `dvh` reacts to the Android keyboard |

## Revised files

### index.html

```html
<!doctype html>
<html><head><meta name='viewport' content='width=device-width, initial-scale=1, interactive-widget=resizes-content'><link rel='stylesheet' href='style.css'></head><body>
<header class='bar'>Shop</header>
<button class='card'>Buy now</button>
<input class='search' placeholder='Search'>
</body></html>
```

### style.css

```css
.bar { height: 100vh; height: 100dvh; background: #eee; }
.card { padding: 12px; touch-action: manipulation; }
.card:active { background: #ddd; }
@media (hover: hover) and (pointer: fine) { .card:hover { background: #ddd; } }
* { -webkit-tap-highlight-color: transparent; }
.search { font-size: 16px; }
```

## Not verified

None of these were tested on a real phone. Sticky hover, tap highlight, the URL-bar height change, input zoom and keyboard resizing only show on real iOS Safari / Android Chrome, not in desktop device emulation. Notch safe-area padding was skipped: no element is pinned to a screen edge, and `viewport-fit=cover` without insets would push the header under the notch in standalone mode.
