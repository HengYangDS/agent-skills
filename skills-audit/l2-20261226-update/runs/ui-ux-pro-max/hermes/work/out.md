# UI/UX Review — `index.html`

**Scope:** static 16-line page (`index.html`). Reviewed source and computed styles in Chromium.
**Verdict:** not shippable. Every text element fails WCAG AA contrast, the primary CTA is nearly invisible, the type scale is inverted, and no interaction states are authored.

**What is already fine:** `<html lang="en">`, a meaningful `<title>`, and the `header` / `main` landmarks are present.

## Prioritized issues and exact fixes

### P0 — 1. Fix contrast on all text

All four text treatments fail WCAG 2.2 AA (4.5:1 required at these sizes; "large text" starts at 24px regular or 18.66px bold, and the button text is only 13.33px).

| Element | Current values | Current contrast | Required | Fix |
|---|---|---:|---:|---|
| `h1` (line 8) | `#c8c8c8` on `#ffffff` | **1.67:1** | 4.5:1 | `color: #1a1a1a` → **17.4:1** |
| `p` (line 10) | `#aaaaaa` on `#ffffff` | **2.32:1** | 4.5:1 | `color: #4a4a4a` → **8.86:1** |
| Links (lines 11–12) | `#b0b0b0` on `#ffffff` | **2.17:1** | 4.5:1 | `color: #005ea5` → **6.68:1** |
| Button (line 13) | `#ffffff` on `#e0e0e0` | **1.32:1** | 4.5:1 | `background: #005ea5`, keep `color: #ffffff` → **6.68:1** |

Do not stop at the default state: use the interaction colors defined below so hover/focus/active also pass.

### P0 — 2. Make the primary CTA read as a button, not a disabled chip

The button is white text on `#e0e0e0` (1.32:1), has no padding control, no border radius, and keeps the browser default `cursor: default`, `font-size: 13.3333px`, and `padding: 1px 6px` (observed computed values). It looks disabled and is hard to find.

Change line 13 to these values:

```css
background: #005ea5;
color: #ffffff;
font: inherit;          /* body 16px; avoids the 13.33px UA default */
font-weight: 600;
padding: 12px 24px;
min-height: 44px;
border: 0;
border-radius: 6px;
cursor: pointer;
```

Add hover and active states:

```css
button:hover  { background: #00447a; } /* 9.96:1 with white text */
button:active { background: #00365f; } /* 12.4:1 with white text */
```

### P1 — 3. Fix the type scale and restore the heading hierarchy

Current: `h1` is **13px** and the paragraph is **11px**. The brand heading is therefore smaller and lighter than body text, and 11px is below comfortable reading size on any screen. The `h1` also has only default line-height and browser margins (`8.71px 0`), so spacing is accidental.

Exact values:

```css
body {
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  font-size: 16px;
  line-height: 1.5;
  color: #1a1a1a;
  background: #ffffff;
}

h1 {
  margin: 0 0 16px;
  font-size: 28px;
  line-height: 1.2;
  font-weight: 700;
  color: #1a1a1a;
}

p {
  margin: 0 0 24px;
  font-size: 16px;
  line-height: 1.5;
  color: #4a4a4a;
  max-width: 60ch;
}
```

The result is a clear 28px / 16px scale, with the page heading larger, darker, and heavier than supporting text.

### P1 — 4. Establish one clear action hierarchy and add spacing

Current weaknesses:

- All three actions are visually similar; the only button is the least visible element.
- "Get started" and "Start free trial" both look like conversion CTAs. If they lead to the same trial flow, keep one primary CTA and remove or relabel the other; if they differ, label the secondary link for its actual destination.
- The two links are inline anchors separated only by one whitespace character; the button follows immediately with no action-row spacing.
- Standalone action links have no padding, so their clickable height is only the 16px line box.

Recommended structure: "Start free trial" is the single filled primary button; "Get started" and "Sign in" are text links. Put the actions in one row with explicit gaps:

```css
nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px 24px;       /* 16px row gap, 24px column gap */
}
```

Wrap the three actions in `<nav aria-label="Account">`. If "Get started" duplicates the trial flow, remove it rather than giving two actions the same emphasis.

### P1 — 5. Replace browser-default focus with an explicit focus-visible state

No focus style is authored. The observed Chromium default is a **1px `auto` outline in `#005fcc` at 1px offset** on keyboard focus. That is thin, browser-dependent, and easy to miss next to low-contrast links.

Add this rule for every interactive element:

```css
a:focus-visible,
button:focus-visible {
  outline: 3px solid #1a1a1a; /* 17.4:1 against the white page */
  outline-offset: 2px;
}
```

Keep the outline visible on both dark and light components. The 2px offset creates a white gap between the blue button and the dark ring.

### P1 — 6. Add responsive viewport and page layout

There is no viewport meta tag, so mobile browsers use a virtual layout viewport and scale the already-tiny 11px text down further. The body also has the browser-default `8px` margin and no content measure; on wide screens the text and actions sit at the extreme left.

Add inside `<head>`:

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

Then set:

```css
body { margin: 0; }
header,
main {
  width: min(100% - 48px, 640px);
  margin-inline: auto;
}
header { padding-top: 32px; }
main   { padding: 24px 0 48px; }
```

This gives 24px side gutters on narrow screens, a 640px maximum content width, and aligned header/main content.

### P2 — 7. Add hover and active states to links and button

There are currently no authored hover or active styles. Links keep the same `#b0b0b0` color and underline; the button does not change on hover and keeps `cursor: default`.

Exact states:

```css
a {
  color: #005ea5;
  font-weight: 500;
  text-decoration: underline;
  text-underline-offset: 3px;
}
a:hover {
  color: #003d6b;                 /* 11.17:1 */
  text-decoration-thickness: 2px;
}

button:hover  { background: #00447a; }
button:active { background: #00365f; }

@media (prefers-reduced-motion: no-preference) {
  a, button {
    transition: background-color 150ms ease, color 150ms ease;
  }
}
```

Keep the underline on links in every state so hover is not communicated by color alone.

### P2 — 8. Meet touch-target size for standalone actions

Links are inline text with a 16px line box; the button has no minimum height. Make all standalone actions at least 44px tall and keep spacing between them:

```css
nav a,
nav button {
  min-height: 44px;
}

nav a {
  display: inline-flex;
  align-items: center;
}
```

The existing `gap: 16px 24px` on `nav` plus the button's `min-height: 44px` and `padding: 12px 24px` gives every action a usable target.

### P3 — 9. Semantic and maintainability cleanup

- Wrap the action links in `<nav aria-label="Account">` so assistive technology can jump to them; a bare pair of anchors is not a landmark.
- Give the button an explicit `type="button"` (`<button type="button">`) even though it is outside a form today.
- Move the inline `style` attributes into a single `<style>` block or stylesheet. Inline styles leave no place for the `:hover`, `:active`, and `:focus-visible` rules this page needs.
- Use one font stack (`system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`) instead of bare `Arial`, and use `font: inherit` on the button so it does not fall back to the 13.33px UA font size.
- The button's current `border: none` does not itself remove the browser focus ring, but it removes the visual boundary; the explicit `:focus-visible` ring above is required once custom styling is added.

## Consolidated CSS to use

Replace the inline styles with this stylesheet (and add the viewport meta, `<nav aria-label="Account">`, and `type="button"` changes noted above):

```css
:root {
  --bg: #ffffff;
  --text: #1a1a1a;
  --text-body: #4a4a4a;
  --link: #005ea5;
  --link-hover: #003d6b;
  --primary: #005ea5;
  --primary-hover: #00447a;
  --primary-active: #00365f;
  --focus: #1a1a1a;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  font-size: 16px;
  line-height: 1.5;
}

header,
main {
  width: min(100% - 48px, 640px);
  margin-inline: auto;
}

header { padding-top: 32px; }
main   { padding: 24px 0 48px; }

h1 {
  margin: 0 0 16px;
  font-size: 28px;
  line-height: 1.2;
  font-weight: 700;
  color: var(--text);
}

p {
  margin: 0 0 24px;
  max-width: 60ch;
  color: var(--text-body);
}

nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px 24px;
}

a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--link);
  font-weight: 500;
  text-decoration: underline;
  text-underline-offset: 3px;
}

a:hover {
  color: var(--link-hover);
  text-decoration-thickness: 2px;
}

button {
  min-height: 44px;
  padding: 12px 24px;
  border: 0;
  border-radius: 6px;
  background: var(--primary);
  color: #ffffff;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

button:hover  { background: var(--primary-hover); }
button:active { background: var(--primary-active); }

a:focus-visible,
button:focus-visible {
  outline: 3px solid var(--focus);
  outline-offset: 2px;
}

@media (prefers-reduced-motion: no-preference) {
  a, button {
    transition: background-color 150ms ease, color 150ms ease;
  }
}
```
