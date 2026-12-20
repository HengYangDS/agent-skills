# Mobile fixes for Shop

- The Shop header is the first screen. Its minimum height is now `100svh`, so it fits with the browser bars visible and stays the same height as they retract. `viewport-fit=cover` and safe-area spacing keep content clear of screen cutouts.
- A transparent tap highlight removes the browser’s gray flash. **Buy now** darkens while pressed with `:active` and uses `touch-action: manipulation` for prompt taps.
- The original hover color applies only when the primary pointer can hover and is precise. On touch-first devices, releasing the button restores its normal color.
- The search field now uses `type="search"` and has an accessible name. Raising its font size from 14px to 16px avoids iOS Safari’s small-text zoom on focus while keeping pinch zoom available.

## index.html

```html
<!doctype html>
<html lang="en">
  <head>
    <meta
      name="viewport"
      content="width=device-width, initial-scale=1, viewport-fit=cover"
    />
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <header class="bar">Shop</header>
    <button class="card">Buy now</button>
    <input
      class="search"
      type="search"
      aria-label="Search"
      placeholder="Search"
    />
  </body>
</html>
```

## style.css

```css
html {
  -webkit-tap-highlight-color: transparent;
}

body {
  margin: 0 max(8px, env(safe-area-inset-right))
    max(8px, env(safe-area-inset-bottom)) max(8px, env(safe-area-inset-left));
}

.bar {
  box-sizing: border-box;
  min-height: 100svh;
  padding-top: max(8px, env(safe-area-inset-top));
  background: #eee;
}

.card {
  padding: 12px;
  touch-action: manipulation;
}

@media (hover: hover) and (pointer: fine) {
  .card:hover {
    background: #ddd;
  }
}

.card:active {
  background: #ccc;
}

.search {
  font-size: 16px;
}
```

## Verification

Static checks passed for the markup and CSS rules. On a phone, scroll to hide and show the browser bars, press and release **Buy now**, then focus **Search** with the keyboard open. Check for a steady header, no flash or lingering hover, and no automatic zoom. These checks still need real hardware.
