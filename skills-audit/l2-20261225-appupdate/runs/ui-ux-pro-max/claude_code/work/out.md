# UI/UX and accessibility review: `index.html` (Taskflow landing page)

**Target standard:** WCAG 2.2 Level AA (technical baseline; no legal conclusion)
**Platform:** Web, one static page, 16 lines, inline styles only
**Date:** 2026-12-25
**Reviewed file:** `index.html` (unmodified by this review)

## How this was checked

Everything below was measured, not judged by eye.

- **Rendered** in Chromium through Playwright at 1280×664 (device pixel ratio 2), with a phone context at 320×568.
- **Computed styles** read from the live DOM for every element, in the resting, hovered and keyboard-focused states (focus reached with real `Tab` presses, so `:focus-visible` applies).
- **Contrast** calculated with the WCAG 2.x sRGB formula from the rendered foreground and background colours; ratios are given unrounded to four decimals.
- **Proposed values** were put into a scratch copy of the page and measured the same way; the replacement at the end of this file is the copy that was measured.

**Not tested:** screen readers (VoiceOver, NVDA), Firefox and Safari, a real phone, real Windows High Contrast (only Chromium's emulation), and any assistive technology. The page has no JavaScript, images, forms or status messages, so those checks do not apply.

**Scope:** this is a source and rendered-style review of one page. It does not establish conformance for the whole product.

## Summary

| # | Finding | Severity | WCAG 2.2 | Effort |
|---|---|---|---|---|
| 1 | Every piece of text fails minimum contrast; the button label is almost invisible | Critical | 1.4.3 | Low |
| 2 | The page title is the smallest text on the page, so there is no hierarchy | Critical | 1.3.1 (structure), 2.4.6 | Low |
| 3 | No viewport meta tag: on a phone the paragraph renders at 3.6 px | Critical on mobile | 1.4.4 (in effect) | Low |
| 4 | No hover state on any control; the button keeps the default arrow cursor | Moderate | — (usability) | Low |
| 5 | Focus ring is not declared; the page depends on the browser's 1 px default | Moderate | 2.4.7 (at risk) | Low |
| 6 | All three controls are 18 px high | Moderate | 2.5.8 (passes only through the spacing exception) | Low |
| 7 | "Start free trial" does nothing when clicked | Moderate | 4.1.2 (name without a role that acts) | Needs a decision |
| 8 | Body line height, font fallback, 8 px edge margin, unconstrained line length | Minor | — | Low |
| 9 | The button has no `type` attribute | Minor | — | Low |
| 10 | Visited links look exactly like unvisited ones | Minor | — | Low |
| 11 | In forced-colours mode the button loses its box | Minor | 1.4.11 (in forced colours) | Low |

**Assessment status:** verified failures in the tested scope (findings 1–3, 7), with moderate and minor issues beyond them.

## Findings

### 1. Every piece of text fails minimum contrast (Critical, SC 1.4.3)

All text is normal-size text under the WCAG definition (large text is at least 24 px regular or 18.66 px bold), so each needs 4.5:1. None reaches it.

| Element | Size and weight (rendered) | Foreground | Background | Measured ratio | Needs |
|---|---|---|---|---|---|
| `h1` "Taskflow" | 13 px, bold | `#c8c8c8` | `#ffffff` | 1.6731:1 | 4.5:1 |
| `p` tagline | 11 px, regular | `#aaaaaa` | `#ffffff` | 2.3231:1 | 4.5:1 |
| Both links | 16 px, regular | `#b0b0b0` | `#ffffff` | 2.1687:1 | 4.5:1 |
| Button label | 13.33 px, regular | `#ffffff` | `#e0e0e0` | 1.3201:1 | 4.5:1 |

The button's fill `#e0e0e0` against the page `#ffffff` is also 1.3201:1, so the control reads as a disabled button rather than the page's primary action.

**Fix, exact values:**

| Element | Property | Now | Change to | Ratio after |
|---|---|---|---|---|
| `h1` | `color` | `#c8c8c8` | `#1f1f1f` | 16.4830:1 |
| `p` | `color` | `#aaaaaa` | `#1f1f1f` | 16.4830:1 |
| `a` | `color` | `#b0b0b0` | `#0b57d0` | 6.3862:1 |
| `button` | `background` | `#e0e0e0` | `#0b57d0` | 6.3862:1 (label on fill) |
| `button` | `color` | `#ffffff` | keep `#ffffff` | — |

If a quieter secondary text colour is wanted somewhere, the lightest grey that passes on white is `#767676` (4.5422:1; `#777777` is 4.4781:1 and fails); do not round a failing value up to the threshold.

### 2. The page title is the smallest text on the page (Critical, SC 1.3.1, 2.4.6)

Rendered sizes: `h1` 13 px, tagline 11 px, links 16 px, button label 13.33 px. The heading is smaller than the links that follow it and is also the lightest text, so nothing on the page reads as a title. The `h1` element itself is correct and is the only heading, so the fix is typographic, not structural.

**Fix, exact values:**

| Element | Property | Now | Change to | Rendered result (measured) |
|---|---|---|---|---|
| `h1` | `font-size` | `13px` | `2rem` | 32 px, line box 38.4 px |
| `h1` | `line-height` | `normal` | `1.2` | — |
| `h1` | `margin` | `8.71px 0` (browser default) | `0 0 0.5rem` | — |
| `p` | `font-size` | `11px` | `1.125rem` | 18 px, line box 27 px |
| `p` | `margin` | `11px 0` (browser default) | `0 0 1.5rem` | — |

The scale is then 32 px for the title, 18 px for the lead paragraph and 16 px for the controls, which gives three clear levels.

### 3. No viewport meta tag (Critical on mobile, SC 1.4.4 in effect)

The page has no `<meta name="viewport">`. In a 320×568 phone context the browser laid the page out at a 980 px width and scaled it to 0.3265, so the 11 px paragraph rendered at **3.59 px** and the 13 px title at **4.24 px**.

**Fix:** add inside `<head>`, after the charset line:

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

With the tag, the same phone context lays out at 320 px with a scale of 1 and no horizontal scrolling (measured `scrollWidth` 320).

### 4. No hover state on any control (Moderate, usability)

Hovering each link and the button left every computed style unchanged. The links do show the pointer cursor, but the button keeps `cursor: default`, so it does not even look clickable on hover.

**Fix, exact values:**

```css
a { cursor: pointer; }
a:hover { color: #0842a0; }        /* 9.1415:1 on white */
button { cursor: pointer; }
button:hover { background: #0842a0; }  /* white label, 9.1415:1 */
```

Measured after the change: links turn `rgb(8, 66, 160)` on hover, the button fill turns `rgb(8, 66, 160)`, and all three show the pointer cursor.

### 5. Focus ring is not declared (Moderate, SC 2.4.7 at risk)

The page has no `<style>` element and no stylesheet, so it cannot declare a focus style. Focus is visible today only because the browser draws its own: in Chromium, `outline: auto 1px rgb(0, 95, 204)` (`#005fcc`), offset 1 px on the links and 0 px on the button. That ring is 5.9849:1 against white and 4.5338:1 against the button fill, which is adequate, but it is 1 px thin, sits flush on the button with no gap, and disappears the moment any reset such as `outline: none` is added. Firefox and Safari defaults were not tested.

**Fix:** declare the ring explicitly.

```css
:focus-visible { outline: 3px solid #0b57d0; outline-offset: 2px; }
```

Measured after the change: all three controls show `solid 3px rgb(11, 87, 208)` with a 2 px offset (6.3862:1 against the page). The 2 px offset matters on the button: it puts a white gap between the blue fill and the blue ring, so the ring stays visible.

### 6. All three controls are 18 px high (Moderate, SC 2.5.8)

Rendered boxes: "Get started" 79×18, "Sign in" 49×18, "Start free trial" 92×18. The 24×24 minimum of SC 2.5.8 is met **only through its spacing exception**: a 24 px circle centred on each box does not touch another target (centres are 69.0 px and 74.5 px apart). The exception passes the criterion, but an 18 px target leaves no margin for a tremor or a thumb, and 44×44 is the stronger Level AAA target.

**Fix, exact values:**

```css
a { display: inline-block; padding: 0.75rem 0.5rem; }
button { padding: 0.75rem 1.25rem; font: inherit; }
```

Measured after the change: links 95×48 and 65×48, button 140×52.

### 7. "Start free trial" does nothing when clicked (Moderate, needs a decision)

The button has no `type`, no form, no script on the page (0 `<script>` elements), and clicking it left the URL unchanged. It sits beside a "Get started" link to `/signup`, so the page offers two primary-looking actions and one of them is inert. Whether the button should link to `/signup`, open a trial flow, or be removed is a product decision this review cannot make. Whichever it is, give it a real destination or handler.

### 8. Body typography and spacing (Minor)

| Property | Now (rendered) | Change to | Why |
|---|---|---|---|
| `body` `line-height` | `normal` (about 1.15 in Arial) | `1.5` | Body text needs leading; the measured line box goes from 13 px to 27 px at 18 px |
| `body` `font-family` | `Arial` | `Arial, Helvetica, sans-serif` | A missing font falls back to the browser's serif default |
| `body` `margin` | `8px` (browser default) | `margin: 0; padding: 2rem` | Text starts 8 px from the viewport edge; after the change it starts at 32 px |
| `p` `max-width` | none (line box 1264 px) | `60ch` | Keeps the line readable when the copy grows; measured 601 px at 18 px |

### 9. The button has no `type` attribute (Minor)

`<button>` without `type` defaults to `submit`. There is no form today, so nothing breaks, but the moment the button is placed inside a form it will submit it. Add `type="button"` (or `type="submit"` if it is meant to submit a form).

### 10. Visited links look exactly like unvisited ones (Minor)

The inline `color` on each link overrides the browser's visited colour, so a visited link is the same `#b0b0b0` as an unvisited one (confirmed on a screenshot after following the link). Once the link colour is moved into a stylesheet, add a distinct visited colour, for example `a:visited { color: #6b30a0; }`, if telling visited from unvisited matters for this page.

### 11. In forced-colours mode the button loses its box (Minor, SC 1.4.11 in forced colours)

With Chromium's forced-colours emulation active, the button's background was dropped to white and its text set to black, leaving only the words "Start free trial" with no boundary, indistinguishable from body text. This was emulated, not tested on Windows.

**Fix:** give the button a transparent border, which forced-colours mode paints in the system text colour:

```css
button { border: 2px solid transparent; }
```

Measured: in forced colours the button then shows a 2 px black border (140×52, growing to 176×52 with the text-spacing override applied).

## What passes

- `lang="en"` and a descriptive `<title>` are present.
- Landmarks are correct: `<header>` and `<main>`.
- Tab order is "Get started", "Sign in", "Start free trial", which matches the visual order.
- Links are underlined, so they are not identified by colour alone.
- Text enlarged to 200 % by a simulated text-only zoom produces no horizontal scrolling (measured 1280 px). A real browser zoom was not tested.
- At a 320 px viewport, with the WCAG text-spacing override injected as a style, nothing overflows (measured 320 px).
- A skip link is not needed: the page has three controls and no repeated navigation.

## Verified replacement

This is the scratch copy in which every "change to" value above was measured. It is a reference for the fixes, not a design proposal; the colours are one passing palette, and the button's destination is left open (finding 7).

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow</title>
<style>
  body { margin: 0; padding: 2rem; font-family: Arial, Helvetica, sans-serif; font-size: 1rem; line-height: 1.5; color: #1f1f1f; background: #ffffff; }
  h1 { margin: 0 0 0.5rem; font-size: 2rem; line-height: 1.2; }
  p { margin: 0 0 1.5rem; font-size: 1.125rem; max-width: 60ch; }
  .actions { display: flex; flex-wrap: wrap; align-items: center; gap: 0.75rem; }
  a { display: inline-block; padding: 0.75rem 0.5rem; color: #0b57d0; }
  a:hover { color: #0842a0; }
  button { padding: 0.75rem 1.25rem; border: 2px solid transparent; background: #0b57d0; color: #ffffff; font: inherit; cursor: pointer; }
  button:hover { background: #0842a0; }
  :focus-visible { outline: 3px solid #0b57d0; outline-offset: 2px; }
</style>
</head>
<body>
<header><h1>Taskflow</h1></header>
<main>
<p>Taskflow helps teams ship work faster. It is the best tool.</p>
<div class="actions">
<a href="/signup">Get started</a>
<a href="/login">Sign in</a>
<button type="button">Start free trial</button>
</div>
</main>
</body>
</html>
```

The `.actions` wrapper puts a 12 px gap between the controls (measured 12 px at 1280 px, and 12 px vertically when the button wraps to its own line at 320 px), replacing the 4.4 px gaps that come from the source whitespace.

## Suggested order of work

1. Findings 1, 2 and 3 together: they are the whole visible problem and each is a one-line change.
2. Findings 4, 5 and 6: the interaction states, in one small stylesheet.
3. Finding 7: needs the owner's decision on what the button does.
4. Findings 8–11: clean-up.
