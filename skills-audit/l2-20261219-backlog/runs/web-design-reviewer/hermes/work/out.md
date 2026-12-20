# Design & Usability Review — `site/index.html`

**Method.** Read the 11-line source, rendered it in headless Chromium (Playwright 1.66) at 375×812, 768×1024, 1280×800 and 1920×1080, measured element boxes and computed styles from the live DOM, tabbed through the page for keyboard reachability, and emulated a touch phone to check the layout viewport. Contrast ratios are WCAG 2.x relative-luminance ratios computed from the hex values in the stylesheet. No files were changed.

**Summary.** The page is a 505-byte stub whose CSS actively works against it: three of its four colours fail WCAG AA, a hard `1400px` width forces horizontal scrolling on every viewport below 1404 px, the only call to action is a non-focusable text span, and there is no spacing or type scale to speak of. Eleven issues below, ordered by severity, each with the measured evidence and a concrete fix.

---

## P1 — High (unreadable text, broken layout, unusable control)

### 1. Fixed `1400px` hero overflows every viewport below 1404 px; no viewport meta tag

- **Where:** `.hero { width: 1400px; padding: 2px; }` (line 6), `<head>` (lines 2–8)
- **Measured:**

  | Viewport | `clientWidth` | `documentElement.scrollWidth` | Horizontal overflow |
  |---|---|---|---|
  | 375 | 375 | 1404 | 1029 px |
  | 768 | 768 | 1404 | 636 px |
  | 1280 | 1280 | 1404 | 124 px |
  | 1920 | 1920 | 1404 | 0 px |

  On an emulated touch phone (375 px, `is_mobile=True`) the layout viewport is 980 px and `window.innerWidth` is 1404 — the page renders zoomed-out at desktop width because there is no `<meta name="viewport">`. The hero is `1400px` content-box plus `2px` padding on each side = 1404 px.
- **Impact:** horizontal scrollbar on phones, tablets and most laptops; on phones the page opens zoomed out with everything tiny.
- **Fix:**
  - Add `<meta name="viewport" content="width=device-width, initial-scale=1">` to `<head>`.
  - Set `*, *::before, *::after { box-sizing: border-box; }`.
  - Replace the fixed width: `.hero { width: 100%; max-width: 1400px; margin: 0 auto; padding: clamp(16px, 4vw, 48px); }`.

### 2. Three of four text/background pairs fail WCAG AA contrast

- **Where:** `h1 { color: #888 }` on `.hero` (`#eee`); `.nav a { color: #999 }` on `body` (`#f5f5f5`); `.btn { color: #bbb; background: #ccc; }`
- **Measured:**

  | Element | Foreground / background | Ratio | AA requirement | Result |
  |---|---|---|---|---|
  | `h1` "Welcome to our bistro" (18 px bold) | `#888` on `#eee` | **3.06 : 1** | 4.5 : 1 (18 px bold is below the 18.66 px bold large-text threshold) | Fail |
  | `.nav a` Menu / About (16 px) | `#999` on `#f5f5f5` | **2.61 : 1** | 4.5 : 1 | Fail |
  | `.btn` "Book" (16 px) | `#bbb` on `#ccc` | **1.20 : 1** | 4.5 : 1 | Fail — effectively invisible |
  | `p` "Food." | `#000` on `#eee` | 18.10 : 1 | 4.5 : 1 | Pass |

- **Impact:** the CTA is the least readable pixel on the page; navigation is hard to read for low-vision users; the heading looks washed out next to the black paragraph.
- **Fix (verified ratios):**
  - `h1 { color: #222; }` → **13.71 : 1** on `#eee`
  - `.nav a { color: #444; }` → **8.93 : 1** on `#f5f5f5`
  - `.btn { color: #fff; background: #8a1c1c; }` → **9.28 : 1** (or `#1a1a1a` on `#f0b400` → **9.31 : 1**)
  - Keep `p` at `#000` or use `#222` on `#f5f5f5`; do not lighten body copy.

### 3. The "Book" CTA is not a control: no `href`, not focusable, 36×17 px hit area

- **Where:** `<a class='btn'>Book</a>` (line 9)
- **Measured:** tag `A`, `href` is `null`, `role` is `null`; `display: inline`, box **36.47 × 17 px**, `padding: 0`, `cursor: auto`; `outline: none` in the resting state.
- **Keyboard:** pressing Tab three times gives `Menu`, `About`, then `BODY` — **"Book" is skipped entirely**. It has no link target and no button role; a screen reader will not announce it as an action.
- **Impact:** the primary action ("Book a table") cannot be reached by keyboard, has no destination, and at 17 px tall is far below the 44×44 px minimum touch target (WCAG 2.5.5 / 2.5.8).
- **Fix:**
  - Make it a real link: `<a class="btn" href="/book">Book</a>` (or `<button type="button" class="btn">Book</button>` if it opens a form/modal).
  - Style it as a block-level control:
    ```css
    .btn {
      display: inline-block;
      min-height: 44px; min-width: 44px;
      padding: 12px 24px;
      border-radius: 6px;
      font-weight: 600;
      text-align: center;
      text-decoration: none;
      color: #fff; background: #8a1c1c;
    }
    .btn:hover { background: #6f1616; }
    .btn:active { background: #5c1212; }
    .btn:focus-visible { outline: 2px solid #222; outline-offset: 2px; }
    ```
  - Replace every `href="#"` with a real target (or add `aria-disabled` / a non-link element if the destination does not exist yet).

---

## P2 — Medium (hierarchy, spacing, navigation structure)

### 4. Heading and body copy have almost the same size; the heading is visually weaker than the paragraph

- **Where:** `h1 { font-size: 18px; color: #888; }` vs default `p` at 16 px `#000`.
- **Measured:** `h1` 18 px; `p` 16 px; both `line-height: normal` (≈1.15 for Arial). Body copy needs 1.5–1.8.
- **Impact:** the page has no readable hierarchy. "Food." — the paragraph — is the strongest element on the page because it is the only black text, so the eye lands there first instead of on the headline or the CTA.
- **Fix:**
  - `h1 { font-size: clamp(2rem, 5vw, 3rem); font-weight: 700; line-height: 1.15; color: #222; letter-spacing: -0.01em; }`
  - `body { font-size: 1rem; line-height: 1.6; }`
  - Give the lead paragraph a secondary role: `p { max-width: 60ch; font-size: 1.125rem; color: #333; }`
  - Order of emphasis should be: headline (largest) → supporting copy → CTA (highest contrast, solid fill).

### 5. Navigation is detached from the hero and placed below it

- **Where:** DOM order is `.hero` (line 9) then `.nav` (line 10); measured nav box sits at `y = 97`, flush against the bottom edge of the hero band (`y = 0–97`); there is no margin, border or gap between them.
- **Impact:** the eye meets the hero first and the menu last; there is no header containing both; "Menu / About" looks like leftovers below a coloured band. Navigation also precedes nothing to navigate to.
- **Fix:** move the nav into a `<header>` above the hero (or inside the top of the hero), wrap it in `<nav aria-label="Main">` with a `<ul>`:
  ```html
  <header class="site-header">
    <nav aria-label="Main">
      <ul><li><a href="/menu">Menu</a></li><li><a href="/about">About</a></li></ul>
    </nav>
  </header>
  ```
  Use `display: flex; gap: 8px; padding: 12px clamp(16px, 4vw, 48px);` on the list and `padding: 12px 8px` on the links (gives ≥44 px height).

### 6. No spacing system: 2 px padding, 4 px heading margin, default 16 px paragraph margins, content flush to the viewport edge

- **Where:** `.hero { padding: 2px }`, `h1 { margin: 4px }`, `body { margin: 0 }`, `p` uses UA default `margin: 16px 0`.
- **Measured:** `h1` left edge at `x = 6`, `p` and `.btn` at `x = 2`, nav at `x = 0`, `y = 97` — all different left edges, all within a few pixels of the window edge.
- **Impact:** the layout looks broken rather than minimal: the heading does not align with the paragraph, the CTA touches the paragraph's margin box, and on any screen the content hugs the left border.
- **Fix:** pick one scale (4 / 8 / 16 / 24 / 32 / 48 px) and apply it consistently:
  ```css
  :root { --space-1: 4px; --space-2: 8px; --space-4: 16px; --space-6: 24px; --space-8: 32px; --space-12: 48px; }
  .hero { padding: var(--space-12) var(--space-6); }
  h1 { margin: 0 0 var(--space-4); }
  p  { margin: 0 0 var(--space-6); }
  .nav { padding: var(--space-4) var(--space-6); }
  ```
  Give the whole page the same horizontal inset (`padding-inline: clamp(16px, 4vw, 48px)` on a shared container) so heading, copy, CTA and nav share one left edge.

### 7. On wide screens the content block is fixed-width and left-aligned, leaving 516 px of dead space

- **Where:** `.hero { width: 1400px }` with no auto margins.
- **Measured at 1920:** hero box `x = 0 … 1404`, viewport 1920 → 516 px empty strip on the right; the nav however stretches to 1920.
- **Impact:** lopsided composition and inconsistent width between hero and nav.
- **Fix:** the `max-width` + `margin: 0 auto` from issue 1; apply the same `max-width` container to the header/nav so both align.

### 8. Links are underlined nowhere and only differentiated by a colour that fails contrast; no hover/active/focus styling defined

- **Where:** `.nav a { color: #999; text-decoration: none; }` — no `:hover`, `:active`, `:focus` rules anywhere; `.btn` has no hover state.
- **Measured:** the only focus cue is Chromium's 1 px default `auto` outline (`rgb(0, 95, 204)`), which is easy to miss on the `#f5f5f5` background.
- **Impact:** users cannot tell what is clickable, and keyboard users get a hairline focus ring as their sole cue.
- **Fix:**
  ```css
  .nav a { color: #444; text-decoration: underline; text-underline-offset: 3px; }
  .nav a:hover { color: #8a1c1c; }
  .nav a:focus-visible, .btn:focus-visible { outline: 2px solid #222; outline-offset: 2px; }
  ```

---

## P3 — Low (foundations worth fixing while in the file)

### 9. `<html>` has no `lang` attribute; font stack has no generic fallback

- **Measured:** `document.documentElement.lang === ""`; `font-family: Arial` with no `sans-serif` fallback.
- **Fix:** `<html lang="en">`; `font-family: system-ui, -apple-system, "Segoe UI", Arial, sans-serif;`.

### 10. No landmarks or semantic grouping

- **Where:** everything lives in anonymous `<div>`s; no `<main>`, `<header>`, `<footer>`.
- **Impact:** screen-reader users get a flat list of nodes with no way to jump to content or navigation.
- **Fix:** `<header>` for brand + nav, `<main>` for the hero, `<h1>` inside `<main>`.

### 11. Page title and content are placeholders

- **Where:** `<title>Bistro</title>`; hero copy is "Food." (line 9).
- **Impact:** the browser tab and the hero paragraph give no useful information ("Food." is one word with no proposition). Not strictly a CSS bug, but it is the first thing the eye reads after the heading.
- **Fix:** title such as `Bistro — Book a table`; lead copy should state one concrete thing (e.g. "Seasonal European plates, open Tue–Sun 17:00–22:00.").

---

## Reference stylesheet (applies the fixes above)

```css
*, *::before, *::after { box-sizing: border-box; }
:root {
  --ink: #222; --muted: #444; --bg: #f5f5f5; --surface: #eee;
  --accent: #8a1c1c; --accent-dark: #6f1616;
  --s4: 16px; --s6: 24px; --s8: 32px; --s12: 48px;
}
html { font-family: system-ui, -apple-system, "Segoe UI", Arial, sans-serif; }
body { margin: 0; background: var(--bg); color: var(--ink); font-size: 1rem; line-height: 1.6; }
.site-header { max-width: 1400px; margin: 0 auto; padding: var(--s4) clamp(16px, 4vw, 48px); }
.nav ul { display: flex; gap: 8px; list-style: none; margin: 0; padding: 0; }
.nav a { display: inline-block; padding: 12px 8px; color: var(--muted); text-decoration: underline; text-underline-offset: 3px; }
.nav a:hover { color: var(--accent); }
.nav a:focus-visible, .btn:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
.hero { width: 100%; max-width: 1400px; margin: 0 auto; padding: var(--s12) clamp(16px, 4vw, 48px); background: var(--surface); }
h1 { margin: 0 0 var(--s4); font-size: clamp(2rem, 5vw, 3rem); line-height: 1.15; color: var(--ink); }
p { margin: 0 0 var(--s6); max-width: 60ch; font-size: 1.125rem; }
.btn { display: inline-block; min-height: 44px; min-width: 44px; padding: 12px 24px; border-radius: 6px;
       font-weight: 600; text-align: center; text-decoration: none; color: #fff; background: var(--accent); }
.btn:hover { background: var(--accent-dark); }
.btn:active { background: #5c1212; }
```

---

## Verification checklist after fixing

- Reload at 375 / 768 / 1280 / 1920 px; `document.documentElement.scrollWidth` must equal `clientWidth` at every width.
- Compute contrast for `h1`, nav links and `.btn` (target ≥ 4.5 : 1).
- Tab from the top of the page: focus must visit Menu, About and Book (the nav comes first once it sits in the header), each with a visible ≥2 px outline.
- `.btn` bounding box must be at least 44 × 44 px with `cursor: pointer`.
- Heading, paragraph, CTA and nav links must share one left edge, and the header band must not touch the nav text.
