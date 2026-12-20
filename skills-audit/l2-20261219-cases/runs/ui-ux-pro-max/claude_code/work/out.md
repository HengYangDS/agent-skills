# UI/UX Review — Taskflow landing page (`index.html`)

**Evidence scope:** source-only review of `index.html` (16 lines). Every element carries inline styles, so the declared hex values and sizes are the rendered values. Contrast ratios were computed with the WCAG 2.2 sRGB formula on the declared colors; nothing was tested in a browser, with a keyboard, or with a screen reader.

## Findings in priority order

| # | Priority | Finding | Lines | WCAG | Fix (exact) |
|---|----------|---------|-------|------|-------------|
| 1 | P0 | Button text `#ffffff` on `#e0e0e0` = **1.320:1**. The primary CTA is the least visible element on the page. | 13 | 1.4.3 | Background `#e0e0e0` → `#1d4ed8` (white on it = 6.702:1). Hover `#1e40af` (8.722:1); active `#1e3a8a` (10.358:1). |
| 2 | P0 | Link color `#b0b0b0` on white = **2.169:1** for both "Get started" and "Sign in". | 11, 12 | 1.4.3 | `color: #b0b0b0` → `#1d4ed8` (6.702:1); hover `#1e40af` (8.722:1). Keep the underline. |
| 3 | P0 | Paragraph `#aaaaaa` on white = **2.323:1**, and it is 11px. | 10 | 1.4.3 | `color: #aaaaaa` → `#4b5563` (7.557:1); `font-size: 11px` → `1rem` (16px) or `1.125rem` (18px). |
| 4 | P0 | H1 `#c8c8c8` on white = **1.673:1**. | 8 | 1.4.3 | `color: #c8c8c8` → `#1f2937` (14.679:1); `font-size: 13px` → `2.25rem` (36px), `line-height: 1.2`. |
| 5 | P0 | Button boundary `#e0e0e0` against white page = **1.320:1** (< 3:1), and `border: none` leaves no other edge. | 13 | 1.4.11 | The `#1d4ed8` fill from #1 fixes this too: 6.702:1 against white. |
| 6 | P0 | Primary CTA "Start free trial" is a `<button>` with no form, handler or `href`; clicking it does nothing. Two signup CTAs point to different places ("Get started" → `/signup`, the button → nowhere). | 11, 13 | 3.2.4 / usability | Make the CTA `<a class="button-primary" href="/signup">Start free trial</a>` and remove the duplicate "Get started" link. Keep "Sign in" → `/login` as the one secondary link. |
| 7 | P0 | No viewport meta tag. On phones the page lays out at ~980px and is scaled down, so the 11px body becomes unreadable. | 5–6 | 1.4.10 | Add `<meta name="viewport" content="width=device-width, initial-scale=1">` in `<head>`. |
| 8 | P1 | Type scale is inverted and below the 16px floor: `<p>` 11px, `<h1>` 13px, links 16px (inherited), `<button>` ~13.3px (browser default). Three sizes in one 10-word page. | 8, 10, 11–13 | 1.3.1 / 2.4.6 / best practice | Scale: body `1rem`/16px, `line-height: 1.5`; h1 `2.25rem`/36px, `line-height: 1.2`, `font-weight: 700`; lead paragraph `1.125rem`/18px, `line-height: 1.6`, `max-width: 60ch`. Use `rem`, not `px`. |
| 9 | P1 | Visual hierarchy is broken: the brand name is the only `<h1>` and it is smaller and lighter than the links; there is no headline for the value proposition; the button is less prominent than the paragraph. | 8–13 | 1.3.1 / 2.4.6 | Brand becomes a non-heading `<span class="brand">` (20px, 700). Add `<h1>Ship work faster</h1>` as the hero headline, the paragraph as supporting copy, one primary button-style link plus one secondary "Sign in". |
| 10 | P1 | No author-defined `:focus-visible` styles. Links and button rely on each browser's default ring, which does not match the design and is easy to lose against the restyled button. | 11–13 | 2.4.7 | `:focus-visible { outline: 2px solid #1d4ed8; outline-offset: 2px; border-radius: 8px; }` on both link and button. Ring sits on white (6.702:1). |
| 11 | P1 | No hover or active states on any control; links and button look identical at rest and under the pointer. | 11–13 | best practice (1.4.1 when color is the only cue) | Links: `:hover { color: #1e40af; text-decoration-thickness: 2px; text-underline-offset: 3px; }`. Button: `:hover { background: #1e40af; }`, `:active { background: #1e3a8a; }`, `transition: background-color 150ms ease; cursor: pointer;`. |
| 12 | P1 | Targets are below 24×24 CSS px: the two anchors are ~18px tall and sit one space (~4px) apart; the button is ~20px tall and abuts "Sign in". | 11–13 | 2.5.8 (AA) | All controls `display: inline-flex; align-items: center; justify-content: center; min-height: 44px; padding: 0 20px;` (nav link `padding: 0 12px`). CTA row `display: flex; flex-wrap: wrap; gap: 12px;`. |
| 13 | P1 | Inline `style=` on every element makes hover, focus, and media queries impossible, and duplicates colors/sizes with no tokens. | 7–13 | maintainability | Move all styling into one `<style>` block in `<head>` with custom properties (see reference below). |
| 14 | P2 | Arial only, no fallback stack, no `meta description`, title is just the brand name. | 5, 7 | best practice | `font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;`. Title: `Taskflow — Ship work faster`. Add `<meta name="description" content="Taskflow gives teams one place to plan, track and ship work.">`. |
| 15 | P2 | Auth links are not in a `<nav>` landmark. | 11–12 | best practice | Wrap "Sign in" in `<nav aria-label="Account">`. |
| 16 | P2 | Copy claim "It is the best tool." is unsubstantiated and gives no information. | 10 | best practice | Replace with a concrete line: "Taskflow gives your team one place to plan, track and ship work." |
| 17 | P2 | No responsive rules; on narrow screens the inline link row wraps with no gap. | 11–13 | 1.4.10 | Add `@media (max-width: 640px) { .hero { padding: 48px 16px; } .hero h1 { font-size: 2rem; } }` and `flex-wrap: wrap` on the CTA row. |

## Measured contrast (current values)

| Element | Foreground | Background | Size / weight | Ratio | Required | Result |
|---|---|---|---|---|---|---|
| `h1` "Taskflow" (line 8) | `#c8c8c8` | `#ffffff` | 13px, 700 | 1.673:1 | 4.5:1 (1.4.3) | Fail |
| `p` (line 10) | `#aaaaaa` | `#ffffff` | 11px, 400 | 2.323:1 | 4.5:1 (1.4.3) | Fail |
| `a` "Get started" / "Sign in" (lines 11–12) | `#b0b0b0` | `#ffffff` | 16px, 400 | 2.169:1 | 4.5:1 (1.4.3) | Fail |
| `button` label (line 13) | `#ffffff` | `#e0e0e0` | ~13.3px, 400 | 1.320:1 | 4.5:1 (1.4.3) | Fail |
| `button` fill vs page (line 13) | `#e0e0e0` | `#ffffff` | — | 1.320:1 | 3:1 (1.4.11) | Fail |

None of these are large text (large = ≥24px regular or ≥18.67px bold), so all four text pairs need 4.5:1.

## Proposed palette (all values measured)

| Token | Value | Ratio on `#ffffff` |
|---|---|---|
| `--color-text` | `#1f2937` | 14.679:1 |
| `--color-muted` | `#4b5563` | 7.557:1 |
| `--color-link` | `#1d4ed8` | 6.702:1 |
| `--color-link-hover` | `#1e40af` | 8.722:1 |
| `--color-primary` | `#1d4ed8` | fill vs white 6.702:1; white text on it 6.702:1 |
| `--color-primary-hover` | `#1e40af` | white text on it 8.722:1 |
| `--color-primary-active` | `#1e3a8a` | white text on it 10.358:1 |
| `--focus-ring` | `#1d4ed8` | 6.702:1 against white |

## Reference implementation

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow — Ship work faster</title>
<meta name="description" content="Taskflow gives teams one place to plan, track and ship work.">
<style>
  :root {
    --color-bg: #ffffff;
    --color-text: #1f2937;
    --color-muted: #4b5563;
    --color-link: #1d4ed8;
    --color-link-hover: #1e40af;
    --color-primary: #1d4ed8;
    --color-primary-hover: #1e40af;
    --color-primary-active: #1e3a8a;
    --color-on-primary: #ffffff;
    --focus-ring: #1d4ed8;
    --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: var(--font-sans);
    font-size: 1rem;
    line-height: 1.5;
    color: var(--color-text);
    background: var(--color-bg);
  }
  .site-header, .hero {
    max-width: 1120px;
    margin: 0 auto;
    padding-inline: 24px;
  }
  .site-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-block: 20px;
  }
  .brand { font-size: 1.25rem; font-weight: 700; }
  .hero { padding-block: 72px 64px; }
  .hero h1 {
    margin: 0 0 16px;
    font-size: 2.25rem;
    line-height: 1.2;
    letter-spacing: -0.01em;
  }
  .hero p {
    margin: 0 0 32px;
    max-width: 60ch;
    font-size: 1.125rem;
    line-height: 1.6;
    color: var(--color-muted);
  }
  .actions { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }
  .button-primary,
  .nav-link {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 44px;
    font-size: 1rem;
    font-weight: 600;
    text-decoration: none;
    border-radius: 8px;
  }
  .button-primary { padding: 0 20px; color: var(--color-on-primary); background: var(--color-primary); }
  .nav-link { padding: 0 12px; color: var(--color-link); text-decoration: underline; text-underline-offset: 3px; }
  .button-primary:hover { background: var(--color-primary-hover); }
  .button-primary:active { background: var(--color-primary-active); }
  .button-primary, .nav-link { transition: background-color 150ms ease, color 150ms ease; }
  .nav-link:hover { color: var(--color-link-hover); text-decoration-thickness: 2px; }
  .button-primary:focus-visible,
  .nav-link:focus-visible { outline: 2px solid var(--focus-ring); outline-offset: 2px; }
  @media (prefers-reduced-motion: reduce) {
    .button-primary, .nav-link { transition: none; }
  }
  @media (max-width: 640px) {
    .site-header { padding: 16px; }
    .hero { padding: 48px 16px; }
    .hero h1 { font-size: 2rem; }
  }
</style>
</head>
<body>
<header class="site-header">
  <span class="brand">Taskflow</span>
  <nav aria-label="Account">
    <a class="nav-link" href="/login">Sign in</a>
  </nav>
</header>
<main class="hero">
  <h1>Ship work faster</h1>
  <p>Taskflow gives your team one place to plan, track and ship work.</p>
  <div class="actions">
    <a class="button-primary" href="/signup">Start free trial</a>
  </div>
</main>
</body>
</html>
```

## What was not tested

- No browser render, keyboard pass, zoom/reflow pass at 320px, or screen-reader pass was run; the page is static and its declared inline styles are authoritative, so the contrast failures are exact, while focus-ring visibility in real browsers is unverified.
- WCAG 2.4.7 (Focus Visible) is not failed outright by the source: the browser default ring remains. Finding #10 asks for an explicit, on-brand ring rather than fixing a removed one.
- The `/signup` and `/login` targets, and the missing form or handler behind the `<button>`, were not exercised; finding #6 is based on the markup having no `href`, `form`, or script.
