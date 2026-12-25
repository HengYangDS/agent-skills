# Taskflow landing page — UI/UX review of `index.html`

Scope: the whole file (16 lines, all styling inline). Contrast ratios are computed with the WCAG 2.x relative-luminance formula against the page's only background, `#ffffff`.

## Verified contrast failures (current values)

| Line | Element | Current pair | Ratio | WCAG AA (4.5:1) |
|------|---------|--------------|-------|-----------------|
| 8 | `h1` "Taskflow", 13px | `#c8c8c8` on `#ffffff` | 1.67:1 | fail |
| 10 | body copy, 11px | `#aaaaaa` on `#ffffff` | 2.32:1 | fail |
| 11–12 | links "Get started", "Sign in" | `#b0b0b0` on `#ffffff` | 2.17:1 | fail |
| 13 | button "Start free trial" | `#ffffff` on `#e0e0e0` | 1.32:1 | fail |

None of the four text colors on the page is legible at AA. The text is also 11–13px, so none of it qualifies for the 3:1 large-text allowance (that starts at 24px regular / 18.66px bold).

---

## P0 — fix before this page is usable

### 1. Replace every text color (contrast)
- L8 `h1`: `color: #c8c8c8` → `color: #111827` (17.74:1).
- L10 `p`: `color: #aaaaaa` → `color: #4b5563` (7.56:1).
- L11–12 links: `color: #b0b0b0` → `color: #1d4ed8` (6.70:1).
- L13 button: `background: #e0e0e0; color: #ffffff` → `background: #1d4ed8; color: #ffffff` (6.70:1).

### 2. Fix the type scale and heading structure
Current sizes are inverted: the least important element (the button, inheriting the 16px body default) is the largest text on the page, the `h1` is 13px, and the body copy is 11px. There is no hierarchy to scan.
- `body`: add `font-size: 16px; line-height: 1.5; color: #111827`.
- `h1` (L8): `font-size: 13px` → `font-size: 32px; line-height: 1.2; font-weight: 700; margin: 0 0 16px; max-width: 20ch`.
- `p` (L10): `font-size: 11px` → `font-size: 18px; line-height: 1.5; margin: 0 0 32px; max-width: 60ch`.
- Semantic fix: the only `h1` is the brand name "Taskflow", so the outline never says what the page is for. Move the brand to `<header><span class="brand">Taskflow</span></header>` at 20px / 700, and make the value proposition the `h1`. Keep one `h1`.

### 3. Add a viewport meta (L4–L5)
Without it a phone lays the page out at ~980px and shrinks it to a third, so 11px text becomes roughly 5px. Add after `<meta charset="utf-8">`:
`<meta name="viewport" content="width=device-width, initial-scale=1">`
This also makes the page reflow at 320px / 200% zoom as WCAG 1.4.10 requires.

### 4. The primary CTA does nothing
L13 is a `<button>` with no `type`, no form and no script, so clicking "Start free trial" has no effect. Make it a link to the signup route: `<a class="btn" href="/signup">Start free trial</a>`. That also removes the `type="button"` question and keeps it working without JS.

### 5. Define focus-visible styles (currently UA default only)
Default outlines are thin, differ per browser and sit on top of the control's own color. Add:
```css
.link:focus-visible { outline: 3px solid #1d4ed8; outline-offset: 2px; border-radius: 4px; }
.btn:focus-visible  { outline: 3px solid #111827; outline-offset: 3px; }
```
The button ring is `#111827` (17.74:1 against white) because a blue ring beside the blue fill has almost no edge; an ink ring separated by 3px of white is unambiguous.

### 6. Links are distinguishable only by their gray
`#b0b0b0` anchors on white with no underline fail WCAG 1.4.1 and read as disabled text, not actions. Change to:
`color: #1d4ed8; text-decoration: underline; text-underline-offset: 3px;`

### 7. Target size under 24×24px
The button has no padding (`border: none` plus UA default ~1px 6px), so it renders about 21px tall; the inline anchors are about 18px tall. WCAG 2.5.8 requires 24×24 or 24px of spacing. Set:
- `.btn`: `min-height: 44px; padding: 12px 24px; border-radius: 8px; display: inline-flex; align-items: center; justify-content: center`.
- `.link`: `display: inline-flex; align-items: center; min-height: 44px; padding: 0 4px;`
- `.actions`: `display: flex; flex-wrap: wrap; gap: 16px; align-items: center;`.

---

## P1 — hierarchy, states, layout

### 8. No hover or active states anywhere
Every control is visually identical at rest, on hover and while pressed. Add:
- `.link:hover { color: #1e40af; text-decoration-thickness: 2px; }` (8.72:1), `.link:active { color: #1e3a8a; }` (10.36:1).
- `.btn:hover { background: #1e40af; }` (white on it: 8.72:1), `.btn:active { background: #1e3a8a; }` (10.36:1).
- `.btn { transition: background-color 150ms ease; }` and `@media (prefers-reduced-motion: reduce) { .btn { transition: none; } }`.
- `cursor: pointer` on `.btn` (a link-styled anchor has it; keep it explicit).

### 9. No layout or rhythm
`body` keeps the UA 8px margin; header, paragraph, two links and button stack flush with no padding, no max-width and no gaps — on a laptop the content hugs the top-left corner of a 1440px window. Set:
- `body { margin: 0; }`
- `header, main { max-width: 1120px; margin: 0 auto; padding: 24px; }`
- `main { padding-top: 64px; max-width: 720px; }` (the 60ch paragraph cap does the reading-width work; 720px keeps the CTA row from stretching).

### 10. Three competing actions, two of them the same thing
"Get started" (`/signup`), "Start free trial" (button) and "Sign in" (`/login`) all carry equal visual weight and the first two mean the same. Keep two: one filled primary (`Start free trial` → `/signup`) and one quiet secondary (`Sign in` link). Delete the "Get started" link (L11) — it has no job left.

### 11. Inline styles are the root cause of items 5–9
Every rule lives in `style="…"` on L7–L14, so `:hover`, `:focus-visible`, `@media` and shared tokens are impossible. Move all of it into one `<style>` block in `<head>` and drop the inline attributes. The rewritten page at the end of this review does that.

### 12. Font stack
`font-family: Arial` (L7) alone. Use the system stack so the page matches the OS UI and falls back safely:
`font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;`
Keep it on `body` only; `button { font: inherit; }` so the CTA does not render in the browser's default button face.

### 13. Copy
"It is the best tool." (L10) is an unverifiable superlative and tells the reader nothing they can act on. Replace with one concrete sentence about what Taskflow does (see the rewrite: "turns scattered tasks into one shared queue your team can see").

---

## P2 — polish

- L7 `background: #ffffff` on `body` with no `color` declaration: once `p`, `a`, `h1` set their own colors, inherited text stays UA black; set `color: #111827` on `body` so anything added later is readable by default.
- Add `*, *::before, *::after { box-sizing: border-box; }` before padding is added to controls.
- No skip link is needed while the page has no repeated navigation; add one when the header gains links.
- Dark mode is not required by AA and was not added; if you add it later, re-check the four ratios above against the dark surface instead of inverting them.

---

## Corrected file (drop-in replacement)

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow — ship work faster</title>
<style>
  :root {
    --ink: #111827;
    --muted: #4b5563;
    --brand: #1d4ed8;
    --brand-hover: #1e40af;
    --brand-active: #1e3a8a;
    --surface: #ffffff;
  }
  *, *::before, *::after { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    font-size: 16px;
    line-height: 1.5;
    color: var(--ink);
    background: var(--surface);
  }
  header, main { max-width: 1120px; margin: 0 auto; padding: 24px; }
  main { padding-top: 64px; max-width: 720px; }
  .brand { font-size: 20px; font-weight: 700; letter-spacing: -0.01em; }
  h1 { font-size: 32px; line-height: 1.2; font-weight: 700; margin: 0 0 16px; max-width: 20ch; }
  p { font-size: 18px; line-height: 1.5; color: var(--muted); margin: 0 0 32px; max-width: 60ch; }
  .actions { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; }
  .link {
    display: inline-flex; align-items: center; min-height: 44px; padding: 0 4px;
    color: var(--brand); font-weight: 600;
    text-decoration: underline; text-underline-offset: 3px;
  }
  .link:hover { color: var(--brand-hover); text-decoration-thickness: 2px; }
  .link:active { color: var(--brand-active); }
  .btn {
    display: inline-flex; align-items: center; justify-content: center;
    min-height: 44px; padding: 12px 24px;
    background: var(--brand); color: #ffffff;
    font: inherit; font-weight: 600; text-decoration: none;
    border: 0; border-radius: 8px; cursor: pointer;
    transition: background-color 150ms ease;
  }
  .btn:hover { background: var(--brand-hover); }
  .btn:active { background: var(--brand-active); }
  .link:focus-visible { outline: 3px solid var(--brand); outline-offset: 2px; border-radius: 4px; }
  .btn:focus-visible { outline: 3px solid var(--ink); outline-offset: 3px; }
  @media (prefers-reduced-motion: reduce) { .btn { transition: none; } }
</style>
</head>
<body>
<header><span class="brand">Taskflow</span></header>
<main>
  <h1>Ship work faster, together.</h1>
  <p>Taskflow turns scattered tasks into one shared queue your team can see, so work moves without status meetings.</p>
  <div class="actions">
    <a class="btn" href="/signup">Start free trial</a>
    <a class="link" href="/login">Sign in</a>
  </div>
</main>
</body>
</html>
```

Ratios in the replacement: `#111827` on white 17.74:1, `#4b5563` on white 7.56:1, `#1d4ed8` on white 6.70:1, white on `#1d4ed8` 6.70:1, white on `#1e40af` 8.72:1, white on `#1e3a8a` 10.36:1.
