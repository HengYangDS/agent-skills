# UI/UX review — `index.html` (Taskflow landing page)

Reviewed as a static source read of `index.html` (16 lines, inline styles only). No browser render was run, so hover, focus and responsive behaviour are judged from the CSS as written. Contrast ratios are WCAG 2.x relative-luminance values computed from the hex colours in the file.

## Overall verdict

The page fails its primary job: every piece of text is below the WCAG AA contrast floor (lowest is the main button at 1.32:1), body copy is 11px and the site name is styled as a 13px light-gray caption. There is no layout, spacing, responsive viewport or interaction-state system at all. Size, colour and position are all arbitrary inline values. It needs a structural pass, not a tweak. Findings are ordered by user impact; each gives the current value and the exact replacement.

Brand direction assumed for the fixes: a clean SaaS marketing page, one blue primary action, neutral grays for supporting text. If a brand palette exists, keep the contrast thresholds below and swap the hex values.

---

## P0 — Blocking (accessibility failures)

### 1. All four text colours fail contrast; the CTA is almost invisible
Current values (all on `#ffffff`, except the button):

| Element | Foreground / background | Ratio | AA requires | Status |
|---|---|---|---|---|
| `<h1>Taskflow</h1>` (13px) | `#c8c8c8` on `#ffffff` | 1.67:1 | 4.5:1 (normal) / 3:1 (large) | Fail |
| Hero paragraph (11px) | `#aaaaaa` on `#ffffff` | 2.32:1 | 4.5:1 | Fail |
| Links "Get started", "Sign in" | `#b0b0b0` on `#ffffff` | 2.17:1 | 4.5:1 | Fail |
| Button "Start free trial" | `#ffffff` on `#e0e0e0` | 1.32:1 | 4.5:1 | Fail (worst) |

The button label is effectively unreadable — white on light gray — so the one conversion action vanishes. The links also fail WCAG 2.1 SC 1.4.11 (3:1) as UI components.

**Fix — replace the colour values with:**

| Element | New foreground | New background | New ratio |
|---|---|---|---|
| Heading | `#111111` | `#ffffff` | 18.88:1 |
| Body copy | `#333333` | `#ffffff` | 12.63:1 |
| Links | `#1d4ed8` | `#ffffff` | 6.70:1 |
| Primary button | `#ffffff` | `#1d4ed8` | 6.70:1 |

Minimum acceptable if a brand hex must stay: any text `#757575` or darker on white (4.61:1), and button fills no lighter than `#1d4ed8` (6.70:1) with white text. Never put white text on `#e0e0e0`-class fills.

### 2. Hero paragraph is 11px — below readable body size
Current: `font-size: 11px` with no `line-height`. On mobile Safari/Chrome this is unreadable and below WCAG-friendly minimums; the skill's readable-text rule is a 16px body minimum.
**Fix:** `font-size: 16px;` (or `1rem`), `line-height: 1.6;` (25.6px), `max-width: 65ch;` (~640px) to cap line length at 65–75 characters, `color: #333333;`.

### 3. Heading is styled as a caption, not a heading
Current: `<h1 style="font-size: 13px; color: #c8c8c8;">`. The page has no visual hierarchy: the site name is smaller than the body text it should dominate, and all type sits in the 11–13px band with zero weight contrast.
**Fix:**
- Header brand: `<h1>` → keep as `<h1>` but `font-size: 20px; line-height: 1.2; font-weight: 700; color: #111111;` (or make it an `<a href="/">` site logo and put a real `<h1>` in the hero).
- Add a hero `<h1>` with the value proposition (see #11), `font-size: clamp(2rem, 5vw, 3rem)` (32–48px), `line-height: 1.15`, `font-weight: 700`, `letter-spacing: -0.02em`, `color: #111111`.
- Body: 16px / 1.6. Links: 16px, `font-weight: 500`. Button label: 16px, `font-weight: 600`.

Type scale to hold the three levels: 16 (body) → 20 (brand) → 32–48 (hero).

### 4. Primary button has no fill, border or affordance
Current: `<button style="background: #e0e0e0; color: #ffffff; border: none;">` — background is near-white on white, `border: none` removes the outline, so the control has no boundary (1.32:1 text contrast; the 2px difference between `#e0e0e0` and `#ffffff` is ~1.2:1, far under the 3:1 component contrast rule).
**Fix:**
- `background: #1d4ed8; color: #ffffff; border: 1px solid #1d4ed8; border-radius: 8px; padding: 12px 24px; min-height: 44px; font-size: 16px; font-weight: 600; cursor: pointer;`
- Add `type="button"` (or `type="submit"` if in a form); currently the implicit type is `submit` with no form.
- Hover: `background: #1e40af; border-color: #1e40af;` (white text on `#1e40af` = 8.72:1).
- Active: `background: #1e3a8a;`
- Transition: `transition: background-color 150ms ease, border-color 150ms ease;`

### 5. No focus indicators defined, and no hover states anywhere
There is no `:focus`, `:focus-visible`, `:hover` or `:active` rule. The browser default outline is the only focus cue on the links and button; on a gray-on-white page it is easy to lose, and the design defines no interaction feedback at all (hover, press) — a mouse user cannot tell links are links or that the button is clickable beyond the label.

**Fix — define for both `a` and `button`:**
```css
a:focus-visible,
button:focus-visible {
  outline: 2px solid #1d4ed8;   /* 6.70:1 against white, > 3:1 required */
  outline-offset: 2px;
  border-radius: 4px;
}
a:hover { color: #1e40af; text-decoration-thickness: 2px; }  /* 8.72:1 */
button:hover { background: #1e40af; border-color: #1e40af; }
button:active { background: #1e3a8a; }
```
Do not use `outline: none` without this replacement. Keep the ring visible in both themes if dark mode is added later.

### 6. Missing viewport meta — page is not responsive
Current `<head>` has `charset` and `title` only. Without `<meta name="viewport" content="width=device-width, initial-scale=1">` mobile browsers lay the page out at ~980px and shrink it, making 11–13px type physically ~4px.
**Fix:** add inside `<head>`:
`<meta name="viewport" content="width=device-width, initial-scale=1">`

---

## P1 — High (structure, hierarchy, interaction clarity)

### 7. Links and button have no grouping, gap or target size
Current markup puts two bare `<a>` elements and a `<button>` as inline siblings; only inter-tag whitespace (~4px) separates them. Tap targets are text-height (~15px), far under the 44×44px minimum, and "Get started" vs "Sign in" vs "Start free trial" are three competing actions with no visual priority.
**Fix:**
- Wrap the actions: `<div class="actions" style="display:flex; gap:12px; align-items:center; flex-wrap:wrap;">`.
- Make "Start free trial" the primary (filled `#1d4ed8` button) and the other two text/ghost links; give every link `display:inline-flex; align-items:center; min-height:44px; padding:0 8px;` so the hit area is 44px tall.
- Header nav can hold "Sign in"; hero holds "Start free trial" + a secondary "See how it works".
- Semantic structure: `<header>` → `<nav aria-label="Primary">` for the sign-in link, `<main>` → `<section aria-labelledby="hero-title">` containing the `<h1>` and hero copy, and a single primary CTA.

### 8. No layout, spacing or container
Current: a bare `<p>` and three inline controls flow full-width from the body edge; no padding, max-width, vertical rhythm or alignment. On a wide screen the copy stretches to viewport width.
**Fix:** introduce one container and a spacing scale:
- `body { margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; color: #333333; background: #ffffff; }`
- `.container { max-width: 1120px; margin: 0 auto; padding: 0 24px; }`
- Header: `padding: 20px 0;` with links aligned right (`display:flex; justify-content:space-between; align-items:center;`).
- Hero: `padding: 96px 0 64px;` on desktop, `padding: 64px 0 48px;` under 768px.
- Vertical rhythm from one scale: 8 / 12 / 16 / 24 / 32 / 48 / 64 / 96 px.

### 9. Font stack is `Arial` only; no base line-height
`font-family: Arial` alone gives inconsistent rendering across Windows/macOS/Linux and a dated look. No `line-height` is set anywhere, so inherited `normal` (~1.15) makes multi-line text cramped.
**Fix:** `font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;` and `line-height: 1.6` on body, 1.15–1.25 on headings. If a brand font is wanted, use one Google pair (e.g. Inter for UI, weight 400/600/700) loaded with `display=swap`.

### 10. Cross-language / link-in-text and color-only cues
Links are identified only by colour (`#b0b0b0`), which also fails the contrast rule in #1. Once recoloured to `#1d4ed8`, keep `text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px;` so links are not distinguished by colour alone (WCAG 1.4.1). The button is a `<button>` while "Get started" is an `<a href>` — correct to use `<a href="/signup">` styled as a button if it navigates, so Enter/link semantics and middle-click work.

---

## P2 — Medium (copy, polish, maintainability)

### 11. Hero copy has no headline; the value prop is a claim with no support
Current: only "Taskflow helps teams ship work faster. It is the best tool." — "It is the best tool" is an unsubstantiated superlative and there is no H1 carrying the promise. A hero needs a headline plus one supporting line.
**Fix (example, keep the factual tone):**
```html
<h1 style="font-size: clamp(2rem, 5vw, 3rem); ...">Ship work faster with Taskflow</h1>
<p style="font-size: 16px; ...">One place for your team's tasks, docs and deadlines.</p>
```
Drop "It is the best tool." Add one concrete proof point below the CTA (e.g. "Free for teams up to 10") rather than a claim.

### 12. Inline styles everywhere; no tokens or reusable rules
Every element carries its own `style` attribute with no shared variables, so the same colour and size cannot be changed in one place and states (`:hover`, `:focus`) cannot be expressed inline at all (this is why #5 is missing).
**Fix:** move to a `<style>` block (or one external stylesheet) with custom properties:
```css
:root {
  --color-bg: #ffffff;
  --color-text: #333333;
  --color-heading: #111111;
  --color-link: #1d4ed8;
  --color-link-hover: #1e40af;
  --color-primary: #1d4ed8;
  --color-primary-hover: #1e40af;
  --color-on-primary: #ffffff;
  --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  --radius: 8px;
  --space-3: 16px; --space-4: 24px; --space-6: 48px; --space-8: 96px;
}
```

### 13. No `lang` mismatch or title issue — but no meta description / no `prefers-reduced-motion`
`lang="en"` and `<title>Taskflow</title>` are correct. Optional polish: add `<meta name="description" content="...">`. Any transition added in #5 should be wrapped: `@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }`.

---

## Suggested complete replacement (addresses P0 and P1 in one pass)

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow — Ship work faster</title>
<style>
  :root {
    --bg: #ffffff; --text: #333333; --heading: #111111;
    --link: #1d4ed8; --link-hover: #1e40af;
    --primary: #1d4ed8; --primary-hover: #1e40af; --on-primary: #ffffff;
    --font: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: var(--font); font-size: 16px; line-height: 1.6; color: var(--text); background: var(--bg); }
  .container { max-width: 1120px; margin: 0 auto; padding: 0 24px; }
  header { padding: 20px 0; }
  header .container { display: flex; justify-content: space-between; align-items: center; }
  .brand { font-size: 20px; font-weight: 700; color: var(--heading); text-decoration: none; }
  nav a, .link { display: inline-flex; align-items: center; min-height: 44px; padding: 0 8px; color: var(--link); text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 3px; font-weight: 500; }
  nav a:hover, .link:hover { color: var(--link-hover); text-decoration-thickness: 2px; }
  main { padding: 96px 0 64px; }
  h1 { margin: 0 0 16px; font-size: clamp(2rem, 5vw, 3rem); line-height: 1.15; letter-spacing: -0.02em; color: var(--heading); max-width: 20ch; text-wrap: balance; }
  .lead { margin: 0 0 32px; font-size: 18px; max-width: 60ch; }
  .actions { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
  button, .btn { display: inline-flex; align-items: center; justify-content: center; min-height: 44px; padding: 12px 24px; font: 600 16px/1.2 var(--font); border-radius: 8px; cursor: pointer; border: 1px solid transparent; transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease; }
  .btn-primary { background: var(--primary); color: var(--on-primary); border-color: var(--primary); }
  .btn-primary:hover { background: var(--primary-hover); border-color: var(--primary-hover); }
  .btn-primary:active { background: #1e3a8a; }
  a:focus-visible, button:focus-visible { outline: 2px solid var(--link); outline-offset: 2px; border-radius: 4px; }
  @media (max-width: 768px) { main { padding: 64px 0 48px; } }
  @media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
</head>
<body>
<header>
  <div class="container">
    <a class="brand" href="/">Taskflow</a>
    <nav aria-label="Primary"><a href="/login">Sign in</a></nav>
  </div>
</header>
<main>
  <section class="container" aria-labelledby="hero-title">
    <h1 id="hero-title">Ship work faster with Taskflow</h1>
    <p class="lead">One place for your team's tasks, docs and deadlines.</p>
    <div class="actions">
      <a class="btn btn-primary" href="/signup">Start free trial</a>
      <a class="link" href="/tour">See how it works</a>
    </div>
  </section>
</main>
</body>
</html>
```

## Re-check checklist after the fix

- [ ] Measured contrast: heading `#111` 18.88:1, body `#333` 12.63:1, links/button `#1d4ed8` 6.70:1 on their backgrounds; hover states 8.72:1.
- [ ] Type sizes: body 16px, line-height ≥ 1.5; one H1 at 32–48px; no text under 14px.
- [ ] Tab through: visible `#1d4ed8` 2px focus ring on both links and the button.
- [ ] Hover and active states change colour, not layout.
- [ ] All tap targets ≥ 44×44px; 375px viewport shows no horizontal scroll.
- [ ] Tested in a real browser (not done in this static review).
