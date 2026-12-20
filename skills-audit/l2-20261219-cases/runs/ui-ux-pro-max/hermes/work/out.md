# UI/UX review — index.html (Taskflow landing)

File: `index.html` (16 lines, all styling is inline). Contrast ratios below are WCAG 2.x relative-luminance values computed from the exact hex codes in the file.

## Summary

The page fails WCAG 2.1 AA at the first thing a visitor sees: every piece of text is below the 3:1 floor, and the primary call to action ("Start free trial") is effectively invisible (1.32:1). Hierarchy is inverted (the page heading is *smaller* than body text), the two links run together with no spacing, and there are no hover, focus-visible, or pressed states. All fixes are CSS-only and fit in one stylesheet block.

## Priority 0 — blocking (invisible or unreadable content)

### P0-1. Button text is white on near-white (1.32:1) — WCAG 1.4.3 fail
Line 13: `background: #e0e0e0; color: #ffffff` → 1.32:1. Text contrast minimum is 4.5:1; the button label cannot be read at all.

Change to a solid action colour with white text, and add states:

```html
<button style="
  background: #1d4ed8; color: #ffffff; border: none; border-radius: 6px;
  padding: 10px 18px; min-height: 44px; font: inherit; font-weight: 600;
  cursor: pointer;">
```

- Rest: `#ffffff` on `#1d4ed8` = 6.70:1 (AA pass, near AAA).
- Hover: `background: #0b57d0` → white on `#0b57d0` = 6.39:1.
- Active: `background: #1e40af` → 8.72:1.
- Focus-visible: `outline: 3px solid #0b57d0; outline-offset: 2px;` (6.39:1 against the white page). Do not remove the outline and do not rely on `border: none` alone.
- Keep `border: none`, but add a border in forced-colors mode: `@media (forced-colors: active) { button { border: 1px solid ButtonText; } }` — otherwise Windows High Contrast shows a label with no button shape.

### P0-2. Body copy is 2.32:1 — WCAG 1.4.3 fail
Line 10: `color: #aaaaaa` on `#ffffff` = 2.32:1 (needs 4.5:1).

Change `color` to `#4b5563` on `#ffffff` = 7.56:1 (passes AAA for normal text).

### P0-3. Header heading is 1.67:1 — WCAG 1.4.3 fail
Line 8: `color: #c8c8c8` on `#ffffff` = 1.67:1.

Change to `#1f2937` on `#ffffff` = 14.68:1.

### P0-4. Both links are 2.17:1 and visually indistinguishable from body text — WCAG 1.4.3 + 1.4.1 fail
Lines 11–12: `color: #b0b0b0` on `#ffffff` = 2.17:1. They are also the same neutral grey as body copy with no underline, so links are not identifiable as links without colour perception (WCAG 1.4.1 Use of Color).

Change link colour to `#0b57d0` (6.39:1 on white) and keep an underline:

```css
a { color: #0b57d0; text-decoration: underline; text-underline-offset: 2px; }
a:hover { color: #1e40af; text-decoration-thickness: 2px; }
a:visited { color: #5b21b6; }   /* 8.98:1 on white */
a:focus-visible { outline: 3px solid #0b57d0; outline-offset: 2px; border-radius: 2px; }
```

Do not distinguish links by colour alone; the underline satisfies 1.4.1 and gives a hover cue.

## Priority 1 — hierarchy, typography, spacing

### P1-1. Heading is smaller than body text (inverted hierarchy)
Line 8 sets `font-size: 13px` on the only `<h1>`, while the paragraph inherits the 16px browser default and body copy is set to 11px. The page title is the fourth-smallest text on screen.

Set an explicit scale (use `rem`, not `px`, so it follows the user's browser font size):

- `h1`: `font-size: 1.75rem` (28px), `line-height: 1.2`, `font-weight: 700`, `margin: 0 0 12px`. 28px bold on white with `#1f2937` = 14.68:1.
- Body `p`: `font-size: 1rem` (16px), `line-height: 1.5`, `max-width: 60ch`, `margin: 0 0 20px`.
- Button: `font-size: 1rem`, `line-height: 1.2`.

### P1-2. 11px body text and 13px heading are below a legible minimum
Lines 8 and 10: `font-size: 11px` and `13px`. 11px is under the 12px floor for comfortable reading and will be unreadable on high-DPI phones. The `rem` sizes above fix both and respect user zoom settings.

### P1-3. Font stack is `Arial` only, set on `<body>` inline
Line 7: `font-family: Arial`. Use the system stack so macOS/Windows/Linux each get their native face, and move it to CSS:

```css
body { font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; }
```

### P1-4. Links and button run together with no spacing
Lines 11–13: two inline `<a>` elements followed by a `<button>` with no margins or flex gap. "Get started" and "Sign in" render as `Get startedSign in`, and the button has no padding (`border: none` leaves a bare text rectangle).

Wrap the actions in a flex row and give the button real padding:

```css
.actions { display: flex; flex-wrap: wrap; align-items: center; gap: 16px; margin-top: 24px; }
```

Button padding as in P0-1 (`10px 18px`, `min-height: 44px`). Links: make them `display: inline-flex; align-items: center`, then give them `padding: 8px 4px` and `min-height: 24px` so each tap target reaches the 24×24 CSS px minimum of WCAG 2.2 SC 2.5.8 (an inline `<a>` ignores `min-height` and vertical padding for hit-area purposes).

### P1-5. No page-level spacing or measure
There is no margin on `<main>`, so on desktop the copy stretches edge-to-edge and the three actions sit flush left against the viewport. Add:

```css
main { max-width: 640px; margin: 0 auto; padding: 48px 24px; }
```

## Priority 2 — state coverage and robustness

### P2-1. No hover state on links or button
Only a colour is declared, so hovering changes nothing. Hover rules are in P0-4 (`a:hover`) and P0-1 (button hover). Ensure hover is never the only cue: underline on links, a colour shift on the button.

### P2-2. No focus-visible style; the button's `border: none` makes focus look accidental
The browser default ring exists but is inconsistent across engines and can be clipped or low-contrast. Add explicit rings to every interactive element (P0-1, P0-4). Use `:focus-visible`, not `:focus`, so mouse clicks don't show the ring.

### P2-3. Button has no pressed/active state and no pointer cursor
Add `button:active { background: #1e40af; }` and `button { cursor: pointer; }`. A `<button>` on macOS keeps the arrow cursor by default, which makes it read as plain text.

### P2-4. Missing `<meta name="viewport">` and no explicit background
- Add `<meta name="viewport" content="width=device-width, initial-scale=1">` in `<head>` so mobile doesn't render at a simulated 980px width.
- The white background is set inline on `<body>`; move it to CSS (`body { background: #ffffff; color: #1f2937; }`) together with the other rules so the page remains correct if the inline style is ever stripped.
- Replace the inline `style` attributes with a single `<style>` block in `<head>` (same source of truth, easier to theme and to hit forced-colors).

### P2-5. Copy claim is unsupported marketing
Line 10: "It is the best tool." This is a subjective superlative; it adds no information and competes with the CTA. Replace with a concrete value statement, e.g. "Taskflow helps teams plan, track, and ship their work faster." (minor, non-accessibility).

## Reference implementation (drop-in)

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow</title>
<style>
  body {
    margin: 0;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
    font-size: 1rem; line-height: 1.5;
    color: #1f2937; background: #ffffff;
  }
  main { max-width: 640px; margin: 0 auto; padding: 48px 24px; }
  h1 { font-size: 1.75rem; line-height: 1.2; font-weight: 700; margin: 0 0 12px; color: #1f2937; }
  p { margin: 0 0 20px; max-width: 60ch; color: #4b5563; }
  .actions { display: flex; flex-wrap: wrap; align-items: center; gap: 16px; margin-top: 24px; }
  a {
    display: inline-flex; align-items: center;
    color: #0b57d0; text-decoration: underline; text-underline-offset: 2px;
    padding: 8px 4px; min-height: 24px; border-radius: 2px;
  }
  a:hover { color: #1e40af; text-decoration-thickness: 2px; }
  a:visited { color: #5b21b6; }
  a:focus-visible { outline: 3px solid #0b57d0; outline-offset: 2px; }
  button {
    background: #1d4ed8; color: #ffffff; border: none; border-radius: 6px;
    padding: 10px 18px; min-height: 44px;
    font: inherit; font-weight: 600; line-height: 1.2; cursor: pointer;
  }
  button:hover { background: #0b57d0; }
  button:active { background: #1e40af; }
  button:focus-visible { outline: 3px solid #0b57d0; outline-offset: 2px; }
  @media (forced-colors: active) {
    button { border: 1px solid ButtonText; }
  }
</style>
</head>
<body>
<header><h1>Taskflow</h1></header>
<main>
  <p>Taskflow helps teams plan, track, and ship their work faster.</p>
  <div class="actions">
    <button type="button">Start free trial</button>
    <a href="/signup">Get started</a>
    <a href="/login">Sign in</a>
  </div>
</main>
</body>
</html>
```

## Verification checklist

Contrast ratios to re-check after the change (target ≥ 4.5:1 normal text, ≥ 3:1 focus ring):

- `#1f2937` on `#ffffff` = 14.68:1 — P0-3 / P1-1
- `#4b5563` on `#ffffff` = 7.56:1 — P0-2
- `#0b57d0` on `#ffffff` = 6.39:1 — P0-4 links, focus ring
- `#ffffff` on `#1d4ed8` = 6.70:1 — P0-1 button rest
- `#ffffff` on `#0b57d0` = 6.39:1 — button hover
- `#ffffff` on `#1e40af` = 8.72:1 — button active
- `#5b21b6` on `#ffffff` = 8.98:1 — visited link

Keyboard check: Tab order should be button → Get started → Sign in (or links then button, matching DOM order), each with a visible 3px ring; Enter/Space activates the button.
