# UI/UX Review: Taskflow `index.html`

Scope: static review of the 16-line `index.html` (inline styles only). Contrast ratios are computed with the WCAG 2.x relative-luminance formula against `#ffffff`. No rendered screenshot was taken; everything below is verifiable from the source.

## Summary

Every piece of text on the page fails WCAG AA contrast, the primary button is practically invisible (1.32:1), the heading is smaller than the body copy, and there are no hover or focus styles. The page needs a small, contained rewrite of its styles, not a redesign.

| Element | Current | Ratio | AA requirement | Verdict |
|---|---|---|---|---|
| `h1` "Taskflow" | `#c8c8c8` on `#ffffff` | 1.67:1 | 4.5:1 (or 3:1 if ≥24px) | Fail |
| Body paragraph | `#aaaaaa` on `#ffffff` | 2.32:1 | 4.5:1 | Fail |
| Links "Get started", "Sign in" | `#b0b0b0` on `#ffffff` | 2.17:1 | 4.5:1 | Fail |
| Button "Start free trial" | `#ffffff` on `#e0e0e0` | 1.32:1 | 4.5:1 text, 3:1 boundary | Fail |

## P0 — Accessibility blockers

### 1. Primary button contrast 1.32:1 (looks disabled)
`<button style="background: #e0e0e0; color: #ffffff; ...">` — white text on light gray. The page's most important action reads as disabled.

Change to:
- Background: `#1d4ed8` (white text on it = 6.70:1)
- Text: `#ffffff`
- Hover background: `#1e40af` (8.72:1)
- Active background: `#1e3a8a` (10.36:1)

### 2. Heading contrast 1.67:1
`h1` color `#c8c8c8` on white. Change to `#111827` (17.74:1).

### 3. Body paragraph contrast 2.32:1 and 11px size
`#aaaaaa` at 11px is unreadable for low-vision users and fails AA. Change color to `#374151` (10.31:1) and size to `16px` (see P1).

### 4. Link contrast 2.17:1
Both links use `#b0b0b0`. Change link color to `#1d4ed8` (6.70:1), hover to `#1e40af` (8.72:1), and keep the underline (`text-decoration: underline; text-underline-offset: 2px;`).

## P1 — Typography, hierarchy, layout

### 5. Inverted type hierarchy
The `h1` is 13px while the paragraph is 11px — the heading is barely larger than body text and has no weight difference. Use a real scale:

| Role | Size | Weight | Line-height | Color |
|---|---|---|---|---|
| `h1` | `32px` (`2rem`; or `clamp(1.5rem, 4vw, 2rem)`) | `700` | `1.2` | `#111827` |
| Body `p` | `16px` (`1rem`) | `400` | `1.5` | `#374151` |
| Links / button | `16px` | `400` / `600` | `1.5` | as above |

Also set `letter-spacing: -0.01em` on the `h1` and `margin: 0 0 24px` under both `h1` and `p`.

### 6. Unstyled button is not a usable target
`<button ... border: none>` has no padding, radius, font or cursor: its hit area is about the text height (~20px), well under the 44×44px touch target minimum. Add:
`padding: 12px 20px; min-height: 44px; border-radius: 8px; font: inherit; font-weight: 600; cursor: pointer; border: 0;`

### 7. Unclear action hierarchy
Three actions sit as a flat run of inline elements: two identical gray links followed by a gray button. The eye has no primary action. Recommend:
- One primary button: **Start free trial** (solid `#1d4ed8`).
- One secondary link: **Sign in** (`#1d4ed8` underlined).
- Remove "Get started" or merge it into the button — it duplicates the same intent as "Start free trial".
- Put actions in a flex row: `display: flex; gap: 16px; align-items: center; flex-wrap: wrap;` so links and button do not touch.

### 8. No page container or font stack
`body` relies on browser defaults (8px margin, full-width line length). Add:
- `font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;` (drop Arial-only).
- `margin: 0; background: #ffffff; color: #374151;`
- A wrapper: `max-width: 640px; margin: 0 auto; padding: 48px 24px;` (keeps line length near 65ch).
- `header { margin-bottom: 24px; }`

### 9. Missing viewport meta (mobile layout)
Add inside `<head>`: `<meta name="viewport" content="width=device-width, initial-scale=1">`. Without it phones render at ~980px wide and shrink the already tiny text further.

## P2 — Interaction states

### 10. No focus-visible style
Relying on the browser default outline gives inconsistent, often low-contrast rings. Add:
```css
a:focus-visible,
button:focus-visible {
  outline: 2px solid #1d4ed8;   /* 6.70:1 on white, exceeds the 3:1 non-text minimum */
  outline-offset: 2px;
}
```
For the blue button the ring sits outside the button on white, so the same `#1d4ed8` outline works; if the ring ever overlaps the button, use `outline: 2px solid #111827`.

### 11. No hover or pressed feedback
Add hover and active colors from P0 item 1 and 4, with a short transition:
```css
a, button { transition: background-color 150ms ease, color 150ms ease; }
```
Color-only transitions need no `prefers-reduced-motion` handling.

### 12. Minor markup
- Add `type="button"` to the button.
- Links as bare inline anchors are fine here (they are not buttons), but give them vertical padding or place them in the flex row from item 7 so targets are not 20px tall on touch.
- No images on the page, so no alt-text issues; `lang="en"`, `<header>`, `<main>` and `<h1>` are correctly present.

### 13. Copy (low priority)
"It is the best tool." is an unsupported superlative. Replace with a concrete benefit, e.g. "Plan, assign, and track your team's work in one place."

## Suggested replacement

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Taskflow</title>
  <style>
    :root {
      --color-text: #111827;
      --color-muted: #374151;
      --color-link: #1d4ed8;
      --color-link-hover: #1e40af;
      --color-primary: #1d4ed8;
      --color-primary-hover: #1e40af;
      --color-primary-active: #1e3a8a;
      --radius: 8px;
    }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
      font-size: 16px;
      line-height: 1.5;
      color: var(--color-muted);
      background: #ffffff;
    }
    .wrap { max-width: 640px; margin: 0 auto; padding: 48px 24px; }
    header { margin-bottom: 24px; }
    h1 {
      margin: 0;
      font-size: clamp(1.5rem, 4vw, 2rem);
      font-weight: 700;
      line-height: 1.2;
      letter-spacing: -0.01em;
      color: var(--color-text);
    }
    p { margin: 0 0 24px; }
    .actions { display: flex; gap: 16px; align-items: center; flex-wrap: wrap; }
    a {
      color: var(--color-link);
      text-decoration: underline;
      text-underline-offset: 2px;
      padding: 10px 0;
    }
    a:hover { color: var(--color-link-hover); }
    button {
      min-height: 44px;
      padding: 12px 20px;
      border: 0;
      border-radius: var(--radius);
      font: inherit;
      font-weight: 600;
      color: #ffffff;
      background: var(--color-primary);
      cursor: pointer;
    }
    button:hover { background: var(--color-primary-hover); }
    button:active { background: var(--color-primary-active); }
    a, button { transition: background-color 150ms ease, color 150ms ease; }
    a:focus-visible,
    button:focus-visible { outline: 2px solid var(--color-link); outline-offset: 2px; }
  </style>
</head>
<body>
  <div class="wrap">
    <header><h1>Taskflow</h1></header>
    <main>
      <p>Taskflow helps teams ship work faster. Plan, assign, and track your team's work in one place.</p>
      <div class="actions">
        <button type="button">Start free trial</button>
        <a href="/login">Sign in</a>
      </div>
    </main>
  </div>
</body>
</html>
```

## Verified contrast of proposed values

| Pair | Ratio | Passes |
|---|---|---|
| `#111827` on `#ffffff` (h1) | 17.74:1 | AAA |
| `#374151` on `#ffffff` (body) | 10.31:1 | AAA |
| `#1d4ed8` on `#ffffff` (links, focus ring) | 6.70:1 | AA text / AAA non-text |
| `#1e40af` on `#ffffff` (hover) | 8.72:1 | AAA |
| `#1e3a8a` on `#ffffff` (active) | 10.36:1 | AAA |
| `#ffffff` on `#1d4ed8` (button) | 6.70:1 | AA |
