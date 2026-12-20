# Taskflow landing page — UI/UX review of `index.html`

Reviewed: 16 lines of inline-styled HTML (`<h1>`, one `<p>`, two `<a>`, one `<button>`).
All contrast ratios below were computed from the hex values in the file using the WCAG 2.x relative-luminance formula. Minimums: 4.5:1 for normal-size text, 3:1 for large text (≥24px, or ≥18.66px bold) and for non-text UI focus indicators (WCAG 1.4.3, 1.4.11).

## Verdict

The page fails WCAG 2.2 AA on every text element (contrast 1.32–2.32:1), has no heading/body type scale (11–13px), no hover or custom focus states, and no layout rules at all. Nothing is structurally wrong — the markup is valid and `lang="en"` is set — but nothing in it is usable for a low-vision reader or a keyboard user. Fix in the order below.

---

## P0 — Accessibility (must fix)

### 1. Every text color fails contrast

| Element | Current | Ratio | Required | Fix (exact) |
|---|---|---|---|---|
| `<h1>` Taskflow | `#c8c8c8` on `#ffffff` | 1.67:1 | 4.5:1 | `color: #111827` (17.74:1) |
| `<p>` body | `#aaaaaa` on `#ffffff` | 2.32:1 | 4.5:1 | `color: #374151` (10.31:1) |
| Links | `#b0b0b0` on `#ffffff` | 2.17:1 | 4.5:1 | `color: #1d4ed8` (6.70:1) |
| Button label | `#ffffff` on `#e0e0e0` | 1.32:1 | 4.5:1 | `background: #1d4ed8; color: #ffffff` (6.70:1) |

Why these values: `#111827` is the slate-900 headline tone and `#374151` slate-700 body tone; both clear 4.5:1 with margin for anti-aliasing. `#1d4ed8` (blue-700) is the darkest link blue that still reads as blue on white, and its hover partner `#1e40af` is 8.72:1. `#ffffff` on `#1d4ed8` is 6.70:1; hover `#1e40af` is 8.72:1, active `#1e3a8a` is 10.36:1.

Do not "fix" the button by darkening the label — the background must change.

### 2. Links are identified by color alone

Both `<a>` elements keep the UA default underline, but the inline `color` replaces the UA link blue with 2.17:1 gray, so the link reads as faint body text, and the two links sit flush against each other with no gap. Fix:

- `a { color: #1d4ed8; text-decoration: underline; text-underline-offset: 2px; text-decoration-thickness: 1px; }`
- Give the action row `display: flex; align-items: center; gap: 24px;` so targets are separated (WCAG 2.2 2.5.8 spacing equivalent).

### 3. Button target is too small

`<button>` has `border: none` and no padding, so its box is the text height (~21px) — under the WCAG 2.2 AA 24×24 CSS px minimum (2.5.8) and far under the 44px touch guidance. Fix: `min-height: 44px; min-width: 44px; padding: 12px 24px; border-radius: 8px; font-size: 16px; font-weight: 600; cursor: pointer;`. Links in the same row: `display: inline-flex; align-items: center; min-height: 44px; padding: 0 4px;`.

### 4. No hover, focus, or active states exist

Inline `style` attributes cannot express `:hover` / `:focus`, so none are defined. The only focus indicator is the UA default, which is inconsistent across browsers and disappears whenever a border is removed. Fix — move all styling out of the markup into a `<style>` block and add:

```css
a:hover    { color: #1e40af; }
a:active   { color: #1e3a8a; }
button:hover  { background: #1e40af; }
button:active { background: #1e3a8a; }

a:focus-visible,
button:focus-visible {
  outline: 3px solid #1d4ed8;   /* 6.70:1 against white */
  outline-offset: 2px;
  border-radius: 4px;
}
```

Never pair this with `outline: none`; keep the outline on `:focus-visible` so keyboard users see it and mouse users do not. The ring is 3px and offset, so it clears WCAG 2.4.11/2.4.13 visibility and 1.4.11 non-text contrast.

### 5. Missing viewport meta

No `<meta name="viewport">`, so a phone renders the page at 980px and shrinks the 11px text below legibility. Add in `<head>`:
`<meta name="viewport" content="width=device-width, initial-scale=1">`
(do not add `maximum-scale=1` — that blocks pinch-zoom, WCAG 1.4.4).

---

## P1 — Typography and hierarchy

### 6. Type scale is inverted and too small

`h1` is 13px and the body is 11px — below the 12px floor and far below the 16px body baseline, and the heading is effectively the same size as the copy. Fix:

| Element | Now | To |
|---|---|---|
| `html`/`body` | 11px inherited | `font-size: 16px; line-height: 1.5;` |
| `<h1>` | 13px, `#c8c8c8` | `font-size: 32px; line-height: 1.2; font-weight: 700; letter-spacing: -0.02em; margin: 0 0 12px;` (or 40px if the value prop is the hero) |
| `<p>` | 11px | `font-size: 18px; line-height: 1.6; max-width: 60ch; margin: 0 0 24px;` |

Do not set a fixed `px` line-height; the unitless `1.5`/`1.6` scales with the font.

### 7. Heading semantics: the `<h1>` is the brand, not the page heading

`<h1>Taskflow</h1>` in `<header>` leaves the page with no heading for its actual message, and a brand repeated as the top-level heading is wrong for screen-reader navigation. Fix:

- Brand in header becomes `header .brand { font-size: 20px; font-weight: 700; color: #111827; }` inside a `<a href="/" class="brand">Taskflow</a>` (if home is a real target) or a `<span>`.
- Promote the value proposition to `<h1>Taskflow helps teams ship work faster.</h1>` inside `<main>`.
- Keep exactly one `<h1>` per page.

### 8. "It is the best tool." is an unverifiable claim

The sentence carries no information and undercuts trust. Replace with a concrete outcome, e.g. "Plan, track and ship work in one place — free for teams up to 5." This is copy, not layout, but it is the only message above the fold.

### 9. Font stack

`font-family: Arial` is a fine fallback but a bare system stack is better on macOS/Windows:
`font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;`

### 10. No spacing system

There is no padding on `<body>`, no margin on the paragraph or actions, so everything is glued to the viewport edge. Fix: `body { margin: 0; }` and wrap content in a container:

```css
.page { max-width: 1120px; margin: 0 auto; padding: 0 24px; }
header { padding: 20px 0; }
main { padding: 64px 0 96px; }
```

Use the 8px scale (8/16/24/32/48/64) throughout.

---

## P2 — Interaction and structure

### 11. Two competing primary actions

"Get started" (link) and "Start free trial" (button) ask for the same thing in two styles — the eye cannot tell which is primary. Keep one primary CTA: the `button` "Start free trial" styled as above. Demote "Sign in" to a secondary link (`color: #374151; text-decoration: underline`), and delete "Get started" or turn it into the same primary button (never both).

### 12. Landmark and nav labeling

The action row has no landmark. Wrap it: `<nav aria-label="Account actions">` or put the two links in a `<div class="actions">` inside `<main>`. Keep DOM order and visual order identical (WCAG 2.4.3); the recommended order is `Sign in`, then the `Start free trial` button last and rightmost.

### 13. No description / no page chrome

Add `<meta name="description" content="Taskflow helps teams plan, track and ship work in one place.">` — cheap, and the title alone ("Taskflow") says nothing in a tab or a search result.

---

## Concrete replacement

Moving every inline style into one `<style>` block gives the page its hover, focus and active states, which inline attributes cannot express. Minimum viable diff:

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Taskflow helps teams plan, track and ship work in one place.">
<title>Taskflow — ship work faster</title>
<style>
  :root { --ink: #111827; --body: #374151; --link: #1d4ed8; --link-hover: #1e40af; --link-active: #1e3a8a; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; font-size: 16px; line-height: 1.5; color: var(--body); background: #ffffff; }
  .page { max-width: 1120px; margin: 0 auto; padding: 0 24px; }
  header { padding: 20px 0; }
  .brand { font-size: 20px; font-weight: 700; color: var(--ink); text-decoration: none; }
  main { padding: 64px 0 96px; }
  h1 { font-size: 40px; line-height: 1.2; font-weight: 700; letter-spacing: -0.02em; color: var(--ink); margin: 0 0 16px; max-width: 20ch; text-wrap: balance; }
  p { font-size: 18px; line-height: 1.6; margin: 0 0 32px; max-width: 60ch; }
  .actions { display: flex; align-items: center; gap: 24px; flex-wrap: wrap; }
  a { color: var(--link); text-decoration: underline; text-underline-offset: 2px; text-decoration-thickness: 1px; display: inline-flex; align-items: center; min-height: 44px; }
  a:hover { color: var(--link-hover); }
  a:active { color: var(--link-active); }
  button { min-height: 44px; min-width: 44px; padding: 12px 24px; border: 0; border-radius: 8px; background: var(--link); color: #ffffff; font: inherit; font-weight: 600; cursor: pointer; transition: background-color 150ms ease; }
  button:hover { background: var(--link-hover); }
  button:active { background: var(--link-active); }
  a:focus-visible, button:focus-visible { outline: 3px solid var(--link); outline-offset: 2px; border-radius: 4px; }
</style>
</head>
<body>
  <div class="page">
    <header><a class="brand" href="/">Taskflow</a></header>
    <main>
      <h1>Taskflow helps teams ship work faster.</h1>
      <p>Plan, track and ship work in one place — free for teams up to 5.</p>
      <div class="actions">
        <a href="/login">Sign in</a>
        <button type="button">Start free trial</button>
      </div>
    </main>
  </div>
</body>
</html>
```

## Checklist after the fix

- Every text pair ≥ 4.5:1 (or ≥ 3:1 at ≥24px) — re-run a contrast checker, do not trust this table for future edits.
- Tab through: focus ring visible on both links and the button, at 3px with 2px offset, no `outline: none` anywhere.
- Hover and active states change color on links and button.
- At 320px width: no horizontal scroll, text wraps under 60ch, no fixed widths.
- Zoom to 200%: no clipped text, no overlap.
