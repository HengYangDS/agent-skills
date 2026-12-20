# Web Design Review: `site/index.html`

## Summary

| Item             | Value                                                                    |
| ---------------- | ------------------------------------------------------------------------ |
| Target           | `site/index.html`, served on `http://127.0.0.1:8765/` for the inspection |
| Framework        | None, one static HTML file                                               |
| Styling          | One inline `<style>` block                                               |
| Browser          | Chromium via Playwright (desktop mode, no mobile emulation)              |
| Viewports tested | 375 x 812, 768 x 1024, 1280 x 800, 1920 x 1080                           |
| Issues found     | 16 (4 P1, 8 P2, 4 P3)                                                    |
| Source changed   | No; this is a review. The fix is in the last section, checked in Chromium |

All figures below were measured in the browser with `getComputedStyle` and `getBoundingClientRect`.
Contrast ratios use the WCAG 2.x relative-luminance formula against the nearest opaque background.

## Contrast

| Element        | Text on background  | Measured | Needed (WCAG AA)                                   | Result |
| -------------- | ------------------- | -------- | -------------------------------------------------- | ------ |
| `.btn` "Book"  | `#bbb` on `#ccc`    | 1.20:1   | 4.5:1                                              | Fail   |
| `.nav a`       | `#999` on `#f5f5f5` | 2.61:1   | 4.5:1                                              | Fail   |
| `h1`           | `#888` on `#eee`    | 3.06:1   | 4.5:1 (18px bold is below the 18.66px large size) | Fail   |
| `.hero p`      | `#000` on `#eee`    | 18.10:1  | 4.5:1                                              | Pass   |
| `.hero` region | `#eee` on `#f5f5f5` | 1.06:1   | none (decorative), but it cannot be seen           | Weak   |

### [P1] The booking button is close to invisible

- **Element**: `.btn` (`<a class='btn'>Book</a>`)
- **Issue**: Grey text on a grey fill, 1.20:1. The button background against the hero is 1.38:1, so it does not
  read as a control either (WCAG 1.4.11 asks 3:1 for a component's boundary).
- **Fix**: Dark fill with white text, for example `background: #8b2e16; color: #fff;` (8.40:1), hover
  `#6f2410` (10.85:1).

### [P1] Navigation links fail contrast

- **Element**: `.nav a`
- **Issue**: `#999` on `#f5f5f5`, 2.61:1. With `text-decoration: none` the links are also hard to recognise as links.
- **Fix**: `color: #333` (11.59:1 on `#f5f5f5`); underline on `:hover` and `:focus-visible`.

### [P2] The page title is lighter than the body text

- **Element**: `h1`
- **Issue**: `#888` on `#eee`, 3.06:1. The paragraph under it is black (18.10:1), so the heading is the weakest
  text in the hero.
- **Fix**: `color: #222` (15.91:1 on `#fff`). See also the hierarchy section.

## Hierarchy

### [P1] The main call to action is not a working control

- **Element**: `.btn`
- **Issue**: `<a>` has no `href`, so it is not focusable (calling `focus()` left it unfocused), not announced as a
  link, and clicking does nothing. It has no padding, so it renders as 36 x 18 px of plain text.
- **Fix**: `<a class="btn" href="/book">Book a table</a>` (or a `<button>` if it opens a form), with
  `display: inline-block; padding: 12px 24px; min-height: 44px; font-weight: 700; border-radius: 4px;`.

### [P2] The heading is barely larger than the body

- **Element**: `h1`
- **Issue**: 18px against 16px body text, with a 4px margin. At every width the heading does not lead the page.
- **Fix**: `font-size: clamp(2rem, 5vw, 3rem); line-height: 1.2; margin: 0 0 16px;` (32px at 375 wide, 48px at
  1920 wide).

### [P2] Navigation sits below the hero

- **Element**: `.nav`
- **Issue**: The nav is the last element (top at y = 98 px at 1280 wide). Users look for it at the top, and keyboard
  users reach it only after the hero.
- **Fix**: Move it first, inside `<header><nav class="nav" aria-label="Main">…</nav></header>`.

### [P2] The content says nothing

- **Element**: `.hero p` ("Food."), button label "Book"
- **Issue**: Placeholder copy gives visitors no reason to book and no hours or location.
- **Fix**: One line on cuisine, hours and location; label the button "Book a table".

### [P3] No landmarks

- **Issue**: No `<header>`, `<nav>` or `<main>` (counted 0 of each). Screen-reader users cannot jump between regions.
- **Fix**: Wrap the nav in `<header><nav>` and the hero in `<main><section>`.

## Spacing

### [P2] Spacing is cramped and uneven

- **Elements**: `.hero` padding 2px, `h1` margin 4px, `.hero p` margin 16px (browser default), `.nav` no padding,
  4px gap between the two nav links (a single space).
- **Issue**: Text touches the edge of the hero; vertical rhythm mixes 2, 4 and 16 px with no scale.
- **Fix**: One spacing scale (8 / 16 / 24 / 48 px): hero `padding: 48px 24px`, nav `padding: 16px 24px` with
  `display: flex; gap: 8px`, `h1` `margin: 0 0 16px`.

### [P2] Touch targets are too small

- **Measured**: `.btn` 36 x 18 px, nav links 40 x 18 and 42 x 18 px.
- **Issue**: Below the 24 x 24 px minimum of WCAG 2.2 (2.5.8) and the 44 x 44 px usually recommended.
- **Fix**: `padding: 12px` on nav links (64 x 48 px after the fix), `min-height: 44px` on the button (143 x 48 px).

### [P3] Line height is the browser default

- **Issue**: `line-height: normal` (about 1.15 for Arial); a longer paragraph will read as cramped.
- **Fix**: `body { line-height: 1.5; }`.

## Responsive layout

| Viewport width | Document width | Horizontal overflow |
| -------------- | -------------- | ------------------- |
| 375 px         | 1404 px        | 1029 px             |
| 768 px         | 1404 px        | 636 px              |
| 1280 px        | 1404 px        | 124 px              |
| 1920 px        | 1920 px        | none; hero ends 516 px short of the right edge |

### [P1] Fixed 1400px hero forces horizontal scrolling

- **Element**: `.hero { width: 1400px; }` (1404 px rendered with padding)
- **Issue**: Every viewport narrower than 1404 px scrolls sideways, including a standard 1280 px laptop. At
  1920 px the hero is left-aligned with a 516 px empty strip on the right.
- **Fix**: `max-width: 1100px; margin: 0 auto; box-sizing: border-box;` and no fixed `width`.

### [P2] No viewport meta tag

- **Issue**: Without `<meta name="viewport" content="width=device-width, initial-scale=1">`, phone browsers lay
  the page out on a wide virtual viewport (about 980 px) and zoom out, so the 16px text renders much smaller.
  This was not reproduced here: the test ran Chromium in desktop mode at 375 px, without mobile emulation.
- **Fix**: Add the tag in `<head>`.

## Other

### [P2] No visible focus style is defined

- **Issue**: The nav links fall back to the browser outline, the button cannot take focus at all, and there are no
  `:hover` or `:focus-visible` styles.
- **Fix**: `a:focus-visible { outline: 3px solid #1a5fb4; outline-offset: 2px; }` (6.29:1 on white, 5.77:1 on
  `#f5f5f5`).

### [P3] Missing `lang` and `charset`

- **Issue**: `<html>` has no `lang`; no `<meta charset>`, so Chromium decoded the page as `windows-1252`. Accented
  dish names would break.
- **Fix**: `<html lang="en">` and `<meta charset="utf-8">` as the first child of `<head>`.

### [P3] Font stack has no fallback; no favicon

- **Issue**: `font-family: Arial` with no generic family. The console showed one error, a 404 for `/favicon.ico`.
- **Fix**: `font-family: Arial, Helvetica, sans-serif;`; add a favicon link or file.

## Suggested fix

The whole page with the fixes above. Replace the `#…` links with real URLs and the paragraph with real copy.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Bistro</title>
    <style>
      body { font-family: Arial, Helvetica, sans-serif; background: #f5f5f5; color: #222; margin: 0; line-height: 1.5; }
      .nav, .hero { max-width: 1100px; margin: 0 auto; padding: 16px 24px; box-sizing: border-box; }
      .nav { display: flex; gap: 8px; }
      .nav a { color: #333; padding: 12px; text-decoration: none; }
      .nav a:hover, .nav a:focus-visible { text-decoration: underline; }
      .hero { background: #fff; border: 1px solid #d6d6d6; padding: 48px 24px; }
      h1 { color: #222; font-size: clamp(2rem, 5vw, 3rem); line-height: 1.2; margin: 0 0 16px; }
      .btn { display: inline-block; min-height: 44px; box-sizing: border-box; padding: 12px 24px; background: #8b2e16; color: #fff; border-radius: 4px; text-decoration: none; font-weight: 700; }
      .btn:hover { background: #6f2410; }
      a:focus-visible { outline: 3px solid #1a5fb4; outline-offset: 2px; }
    </style>
  </head>
  <body>
    <header>
      <nav class="nav" aria-label="Main"><a href="#menu">Menu</a><a href="#about">About</a></nav>
    </header>
    <main>
      <section class="hero">
        <h1>Welcome to our bistro</h1>
        <p>Seasonal French cooking in the old town. Open Tue to Sun, 12:00 to 22:00.</p>
        <a class="btn" href="#book">Book a table</a>
      </section>
    </main>
  </body>
</html>
```

Checked by loading this markup into the same Chromium page:

- No horizontal overflow at 375 px (document 375 px) or 1920 px (document 1920 px).
- Contrast: `h1` and paragraph 15.91:1, button 8.40:1, nav links 11.59:1.
- `h1` is 32 px at 375 wide and 48 px at 1920 wide.
- The button takes keyboard focus.
- The hero border (`#d6d6d6`) is 1.33:1 against the page. It is a decorative edge; spacing does the separation.

Not checked: real phone rendering, screen-reader output, and screenshots (layout was judged from DOM measurements).
