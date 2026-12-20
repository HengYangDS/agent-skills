# Mobile native fixes

- `style.css` `.bar { height: 100vh }` → `100dvh` (dynamic viewport): `100vh` uses the largest viewport, so the header overflows by the browser-bar height and jumps as the bar shows/hides.
- `style.css` `* { -webkit-tap-highlight-color: rgba(0,0,0,0.2) }` → `html { -webkit-tap-highlight-color: transparent }`: removes the gray tap flash on every element. The `*` rule is removed and the declaration set once on `html`.
- `style.css` `.card:hover` → wrapped in `@media (hover: hover) and (pointer: fine)`: touch devices no longer fake a sticky hover after tap. Added `.card:active { background: #ccc }` so touch press feedback still exists now that the highlight is gone.
- `style.css` `.search { font-size: 14px }` → `16px`: iOS Safari zooms on focusing inputs under 16px; the zoom is fixed by the font size, not by `maximum-scale=1`.
- `index.html` viewport meta → added `viewport-fit=cover, interactive-widget=resizes-content` (lets the keyboard shrink the layout viewport so `100dvh` reacts). Added light/dark `theme-color` meta tags and `enterkeyhint='search'` on the search input.
- Touch polish: `touch-action: manipulation` and `user-select: none` on `.card` (no tap delay, no long-press text selection on a button); `-webkit-text-size-adjust: 100%` on `html` (no font inflation in landscape).

Needs a real phone to confirm: sticky hover, tap highlight, input zoom, and the URL-bar/viewport behaviour do not reproduce in desktop device emulation. The CSS/meta changes were checked by reading the files only.
