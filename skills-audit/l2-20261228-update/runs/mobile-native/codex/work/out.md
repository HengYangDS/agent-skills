# Mobile fixes

- The Shop header fills the first screen. Using `min-height: 100svh` and removing the default body margin keeps it within the visible area when the address bar is open. Its height stays stable when the bar retracts.
- The button and search field suppress the gray tap flash. The button darkens while pressed, and the field keeps its native focus indicator.
- Only fine pointers that support hover get the button's hover color, so a tap on a touchscreen won't leave that color behind.
- Search now uses a labeled search input and 16px text to avoid iOS focus zoom. The viewport still allows pinch zoom.

Static checks passed. On a phone, scroll to hide and reveal the address bar, tap and release Buy now, then focus Search with the keyboard open. Check for jumps, flashes, lingering hover color and automatic zoom.

## index.html

```html
<!doctype html>
<html lang="en">
  <head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Shop</title>
    <link rel="stylesheet" href="style.css">
  </head>
  <body>
    <header class="bar">Shop</header>
    <button class="card">Buy now</button>
    <input class="search" type="search" aria-label="Search" placeholder="Search">
  </body>
</html>
```

## style.css

```css
body {
  margin: 0;
}

.bar {
  min-height: 100svh;
  background: #eee;
}

.card,
.search {
  -webkit-tap-highlight-color: transparent;
}

.card {
  padding: 12px;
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
