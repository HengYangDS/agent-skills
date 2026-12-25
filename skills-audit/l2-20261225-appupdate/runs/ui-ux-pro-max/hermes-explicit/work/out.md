# Taskflow `index.html` — UI/UX Review

Reviewed file: `index.html` (16 lines, all styling inline). Contrast ratios computed from the exact hex values against `#ffffff`.

## Verdict

The page is not usable as shipped: every text color fails WCAG AA contrast, the body text is 11px, the heading is smaller than the body, and the sole call-to-action button is invisible as a button (1.32:1). Fix priorities 1–3 before anything else.

## Priority 0 — Blockers (accessibility)

### 1. Every text/background pair fails contrast
| Element | Current colors | Ratio | AA (4.5:1) | Fix foreground | Ratio after |
|---|---|---|---|---|---|
| `h1` (13px) | `#c8c8c8` on `#ffffff` | 1.67:1 | Fail | `#111827` | 17.7:1 |
| `p` (11px) | `#aaaaaa` on `#ffffff` | 2.32:1 | Fail | `#374151` | 10.31:1 |
| `a` (links) | `#b0b0b0` on `#ffffff` | 2.17:1 | Fail | `#1d4ed8` | 6.70:1 |
| `button` | `#ffffff` on `#e0e0e0` | 1.32:1 | Fail | `#ffffff` on `#1d4ed8` | 6.70:1 |

Minimum needed: 4.5:1 for normal text (all text here is under 18pt, so every element needs 4.5:1, not the 3:1 large-text allowance). `#767676` (4.54:1) is the lightest allowed gray on white; darker is better for body copy.

### 2. Button has no visible affordance
`background: #e0e0e0; color: #ffffff; border: none` produces a near-white box with white text. Replace with:
```css
background: #1d4ed8; color: #ffffff; border: none;
padding: 12px 20px; border-radius: 8px; min-height: 44px;
font-size: 16px; font-weight: 600; cursor: pointer;
```

## Priority 1 — High-impact visual and interaction

### 3. Typography scale is inverted and too small
- `h1`: `font-size: 13px` → **`font-size: 32px; font-weight: 700; line-height: 1.2;`**
- Body `p`: `font-size: 11px` → **`font-size: 16px; line-height: 1.5;`** (11px is below the 12px floor and unreadable for low-vision users)
- Set `font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif` on `body` instead of bare `Arial`.

### 4. Visual hierarchy
The heading is currently the smallest, faintest text on the page. Order should be: heading (32px/700) → supporting paragraph (16px/400 `#374151`, max-width `65ch`) → primary CTA (solid button) → secondary link ("Sign in", text link). Concretely:
- `header { padding: 32px 24px 8px; }`
- `h1 { margin: 0 0 12px; }`
- `p { margin: 0 0 24px; }`
- Links: `margin-right: 16px` (or flex gap `16px`) so "Get started" and "Sign in" are not glued together.
- `main { padding: 0 24px 32px; max-width: 720px; }`

### 5. Focus and hover states
There are none: all styling is inline, so `:hover` / `:focus-visible` cannot be expressed, and the browser default outline is the only focus indicator. Add a `<style>` block (and remove the inline `style=""` attributes):
```css
a:hover { color: #1e40af; text-decoration: underline; }
a:focus-visible { outline: 2px solid #2563eb; outline-offset: 2px; border-radius: 2px; }
button:hover { background: #1e40af; }
button:active { background: #1e3a8a; }
button:focus-visible { outline: 2px solid #2563eb; outline-offset: 2px; }
a, button { transition: background-color 150ms ease, color 150ms ease; }
```
`#2563eb` ring on white is 5.17:1, above the 3:1 focus-indicator minimum. Add `@media (prefers-reduced-motion: reduce) { a, button { transition: none; } }`.

### 6. Link text and button semantics
- "Get started" alone is ambiguous (WCAG 2.4.4): change to **"Get started free"** or **"Create a free account"**.
- "Sign in" is acceptable, but style it as a secondary text link, visibly distinct from the primary button.
- `<button>Start free trial</button>` is a styled button with no action and no `type`. If it is navigation, use `<a href="/signup" class="btn-primary">Start free trial</a>`; if it is a form action, add `type="submit"` and the surrounding `<form>`. Two elements pointing at `/signup` ("Get started" and the button) is also redundant — keep one primary CTA and make the other "Sign in".

## Priority 2 — Medium

### 7. Missing viewport meta
Add inside `<head>`:
```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```
Without it, mobile browsers render at 980px width and zoom out.

### 8. Inline styles prevent states, media queries and tokens
Move all rules into `<head><style>`. Define tokens once:
```css
:root {
  --color-bg: #ffffff;
  --color-text: #111827;
  --color-muted: #374151;
  --color-link: #1d4ed8;
  --color-link-hover: #1e40af;
  --color-primary: #1d4ed8;
  --color-primary-hover: #1e40af;
  --color-on-primary: #ffffff;
  --focus-ring: #2563eb;
  --space-4: 16px; --space-6: 24px; --space-8: 32px;
  --radius: 8px;
}
```

### 9. Touch targets
Both links and the button should be at least 44×44px of tappable area. Links: `display: inline-block; padding: 12px 4px;` or make them buttons with `padding: 12px 16px; min-height: 44px`. Keep at least 8px between adjacent targets.

## Priority 3 — Nice to have
- No skip link needed (single landmark, no nav), but `<header>`, `<main>` are already correct — keep them.
- "It is the best tool." is an unverifiable claim; replace with a concrete benefit ("Plan, assign and ship in one place.") for credibility.
- Add `color-scheme: light` on `:root` if the page has no dark mode; otherwise provide `@media (prefers-color-scheme: dark)` with `#f9fafb` text on `#111827` (16.98:1) and a lighter link `#93c5fd` (9.84:1 on `#111827`).

## Minimal corrected file
```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow</title>
<style>
  :root { --text:#111827; --muted:#374151; --link:#1d4ed8; --link-hover:#1e40af; --primary:#1d4ed8; --primary-hover:#1e40af; --focus:#2563eb; }
  body { margin:0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; font-size:16px; line-height:1.5; color:var(--text); background:#ffffff; }
  header { padding:32px 24px 8px; }
  h1 { margin:0 0 12px; font-size:32px; font-weight:700; line-height:1.2; color:var(--text); }
  main { padding:0 24px 32px; max-width:720px; }
  p { margin:0 0 24px; color:var(--muted); max-width:65ch; }
  a { color:var(--link); display:inline-block; padding:12px 4px; }
  a:hover { color:var(--link-hover); text-decoration:underline; }
  a:focus-visible, button:focus-visible { outline:2px solid var(--focus); outline-offset:2px; border-radius:2px; }
  .actions { display:flex; flex-wrap:wrap; align-items:center; gap:16px; }
  .btn-primary { background:var(--primary); color:#fff; border:none; border-radius:8px; padding:12px 20px; min-height:44px; font-size:16px; font-weight:600; cursor:pointer; text-decoration:none; }
  .btn-primary:hover { background:var(--primary-hover); color:#fff; }
  a, button { transition: background-color 150ms ease, color 150ms ease; }
  @media (prefers-reduced-motion: reduce) { a, button { transition:none; } }
</style>
</head>
<body>
<header><h1>Taskflow</h1></header>
<main>
  <p>Taskflow helps teams ship work faster. Plan, assign and track every task in one place.</p>
  <div class="actions">
    <a href="/signup" class="btn-primary">Start your free trial</a>
    <a href="/login">Sign in</a>
  </div>
</main>
</body>
</html>
```
