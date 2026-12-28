# UI/UX Review — index.html (Taskflow landing page)

Reviewed: `/Users/yheng/projects/agent-skills-worktrees/20261228-skills-update-l2/skills-audit/l2-20261228-update/runs/ui-ux-pro-max/claude_code/work/index.html` (16 lines, inline styles only).

Verdict: the page fails WCAG 2.1 AA on every text element and the primary CTA is unreadable. Contrast ratios below are computed from the exact hex values against `#ffffff`.

## P0 — Blockers (fix first)

### 1. Every text color fails WCAG 1.4.3 (4.5:1 normal text, 3:1 large text)

| Element | Line | Current | Ratio | Required | Change to | New ratio |
|---|---|---|---|---|---|---|
| `<h1>` | 8 | `#c8c8c8` on `#ffffff` | 1.67:1 | 3:1 (large) / 4.5:1 | `#111827` | 17.74:1 |
| Body `<p>` | 10 | `#aaaaaa` on `#ffffff` | 2.32:1 | 4.5:1 | `#374151` | 10.31:1 |
| Links (`a`) | 11–12 | `#b0b0b0` on `#ffffff` | 2.17:1 | 4.5:1 | `#1d4ed8` | 6.70:1 |
| Button label | 13 | `#ffffff` on `#e0e0e0` | 1.32:1 | 4.5:1 | background `#1d4ed8` (keep `#ffffff` text) | 6.70:1 |

Exact edits:
- Line 8: `color: #c8c8c8` → `color: #111827`
- Line 10: `color: #aaaaaa` → `color: #374151`
- Lines 11–12: `color: #b0b0b0` → `color: #1d4ed8`
- Line 13: `background: #e0e0e0; color: #ffffff` → `background: #1d4ed8; color: #ffffff`

### 2. Body text and heading are far below the readable minimum (WCAG 1.4.4 / mobile legibility)

- Line 10: `font-size: 11px` → `font-size: 16px; line-height: 1.5;` (minimum 16px for body; 11px is unreadable and triggers zoom on mobile).
- Line 8: `font-size: 13px` → `font-size: 32px; line-height: 1.2; font-weight: 700;`. The `h1` is currently smaller than a heading should be and only 2px larger than body text, so there is no visual hierarchy at all. Suggested scale: h1 32px, body 16px, button/link 16px.
- Line 7: `font-family: Arial` → `font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`.

## P1 — Interaction and accessibility gaps

### 3. Primary button has no padding, no shape, and no state (WCAG 2.5.8 Target Size, 2.4.7 Focus Visible)

Line 13: `background: #e0e0e0; color: #ffffff; border: none;` leaves a text-sized hit area (~100×18px) with no visual affordance for a button. Replace with:

```html
<button type="button" style="background: #1d4ed8; color: #ffffff; border: none; border-radius: 8px; padding: 12px 24px; min-height: 44px; min-width: 44px; font-size: 16px; font-weight: 600; cursor: pointer;">Start free trial</button>
```

Add `type="button"` (line 13) so it does not act as an implicit submit if wrapped in a form later.

### 4. No hover or focus-visible styles exist — inline `style` attributes cannot express `:hover` / `:focus-visible`

Move the styles into a `<style>` block in `<head>` and add:

```css
a { color: #1d4ed8; text-underline-offset: 2px; }
a:hover { color: #1e40af; text-decoration-thickness: 2px; }
a:focus-visible { outline: 3px solid #1d4ed8; outline-offset: 2px; border-radius: 2px; }

button { background: #1d4ed8; color: #ffffff; border: none; border-radius: 8px;
         padding: 12px 24px; min-height: 44px; font: 600 16px/1.2 system-ui, sans-serif; cursor: pointer; }
button:hover { background: #1e40af; }
button:active { background: #1e3a8a; }
button:focus-visible { outline: 3px solid #111827; outline-offset: 2px; }
```

(`#1e40af` on white = 8.6:1, `#1e3a8a` = 10.4:1, so hover/active stay AA-compliant. Do not remove outlines without a replacement.)

### 5. Links are jammed together with no spacing or target size

Lines 11–12 sit inline with only a whitespace gap and a ~16px-tall hit area. Give each link `display: inline-block; padding: 12px 4px; min-height: 44px;` (or a 8px gap flex row) so adjacent targets meet WCAG 2.5.8 (24×24 minimum) and the 8px touch-spacing guideline.

### 6. Missing viewport meta — mobile renders at 980px width and zooms out

Add inside `<head>` after line 4:

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

## P2 — Polish

### 7. No content container or spacing

`<main>` has browser-default margins only. Add a wrapper style `max-width: 65ch; margin: 0 auto; padding: 24px 16px;` and give `<header>` `padding: 24px 16px;` so the text does not run edge to edge on narrow screens (WCAG 1.4.10 reflow).

### 8. Copy is unsubstantiated

Line 10: "It is the best tool." is an unsupported superlative with no evidence; replace with a concrete benefit (e.g. "Plan, assign and track team tasks in one place.") or add supporting detail. Not an accessibility failure, but it weakens the page's credibility and hierarchy.

## Prioritized fix order

1. Color replacements (items 1) — one-line edits, removes all WCAG contrast failures.
2. Font sizes and font stack (item 2) — restores hierarchy and legibility.
3. Button padding/size + hover/focus/active states via `<style>` (items 3–4) — makes the CTA usable by pointer, touch and keyboard.
4. Link spacing/target size (item 5).
5. Viewport meta and layout container (items 6–7).
6. Copy (item 8).

## Reference: corrected full file

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow</title>
<style>
  body { margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
         font-size: 16px; line-height: 1.5; color: #374151; background: #ffffff; }
  header, main { max-width: 65ch; margin: 0 auto; padding: 24px 16px; }
  h1 { margin: 0; font-size: 32px; line-height: 1.2; font-weight: 700; color: #111827; }
  p { margin: 0 0 16px; }
  a { display: inline-block; min-height: 44px; padding: 12px 4px; color: #1d4ed8;
      text-underline-offset: 2px; }
  a:hover { color: #1e40af; text-decoration-thickness: 2px; }
  a:focus-visible { outline: 3px solid #1d4ed8; outline-offset: 2px; border-radius: 2px; }
  button { background: #1d4ed8; color: #ffffff; border: none; border-radius: 8px;
           padding: 12px 24px; min-height: 44px; font-family: inherit; font-size: 16px;
           font-weight: 600; line-height: 1.2; cursor: pointer; }
  button:hover { background: #1e40af; }
  button:active { background: #1e3a8a; }
  button:focus-visible { outline: 3px solid #111827; outline-offset: 2px; }
</style>
</head>
<body>
<header><h1>Taskflow</h1></header>
<main>
<p>Plan, assign and track team tasks in one place.</p>
<a href="/signup">Get started</a>
<a href="/login">Sign in</a>
<button type="button">Start free trial</button>
</main>
</body>
</html>
```
