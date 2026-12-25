# Taskflow UI/UX review

Fix the text contrast and the inactive trial action first. The hardest label to read is “Start free trial,” and activating it has no effect in the supplied HTML.

## P0 · Restore legibility and a working path to signup

All four color pairs fall below the [WCAG 2.2 AA normal-text minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) of 4.5:1. Even the bold 13px heading is too small for the 3:1 large-text threshold. Ratios use the lighter relative luminance plus 0.05 divided by the darker plus 0.05, rounded to two decimals.

| Element in index.html | Current foreground on background | Contrast | Recommended foreground on background | Contrast |
| --- | --- | ---: | --- | ---: |
| Taskflow heading, line 8 | `#c8c8c8` on `#ffffff` | 1.67:1 | `#111827` on `#ffffff` | 17.74:1 |
| Description, line 10 | `#aaaaaa` on `#ffffff` | 2.32:1 | `#374151` on `#ffffff` | 10.31:1 |
| Both links, lines 11–12 | `#b0b0b0` on `#ffffff` | 2.17:1 | `#1d4ed8` on `#ffffff` | 6.70:1 |
| Trial button, line 13 | `#ffffff` on `#e0e0e0` | 1.32:1 | `#ffffff` on `#1d4ed8` | 6.70:1 |

**Give visitors one clear next step.** The borderless gray button looks disabled and has no form or click handler. “Get started” already points to `/signup`. If signup starts a trial, merge the two into `<a class="primary" href="/signup">Start free trial</a>` and keep “Sign in” second. If the flows differ, retain both, rename “Get started” to “Create account,” and connect `<button type="button" class="primary">` to the actual trial action. Put the primary action first in the DOM. The file cannot establish what signup includes.

## P1 · Make the page easy to scan and navigate

Move the inline styles on lines 7–13 into a stylesheet or a `<style>` block. Leaving inline colors in place would override the hover rules below.

- **Type.** The heading is only 2px larger than the 11px description and lighter than the copy. Change the heading from 13px to `font: 700 2rem/1.2 Arial, sans-serif` and the body to `font: 400 1rem/1.5 Arial, sans-serif`. Remove the paragraph’s 11px override and set `button { font: inherit; }`. At default settings this gives a 32px heading and 16px copy with 24px line spacing.
- **Spacing and targets.** Replace browser-default spacing with `body { max-width: 40rem; margin: 0 auto; padding: 32px 16px; }`, `h1 { margin: 0 0 12px; }` and `p { margin: 0 0 24px; }`. Wrap the actions in a flex container with `flex-wrap: wrap; gap: 12px;`. Give each control `display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: 44px; min-height: 44px;`. Use `padding: 10px 20px; border-radius: 8px; font-weight: 700;` on the primary action. The 44px target is a usability recommendation.
- **Mobile scaling.** Add `<meta name="viewport" content="width=device-width, initial-scale=1">` inside `<head>` so phones use the device width and visitors can still zoom.
- **Keyboard focus.** The page relies on browser defaults. It does not suppress the native outline. Add the rule below for a consistent indicator on both links and buttons. The 3px offset leaves white space between the dark ring and blue fill.

```css
a:focus-visible, button:focus-visible {
  outline: 3px solid #0f172a;
  outline-offset: 3px;
}
```

## P2 · Make hover feedback visible

Neither control type has a custom hover state. Keep secondary links underlined at rest and thicken the underline on hover. Darken the primary fill while keeping the label white. Both hover pairs reach 8.72:1. Apply the primary colors from P0 to `.primary` whether it is a link or a button.

```css
a:not(.primary) {
  text-decoration: underline 1px;
  text-underline-offset: 3px;
}
a:not(.primary):hover {
  color: #1e40af;
  text-decoration-thickness: 2px;
}
.primary { cursor: pointer; text-decoration: none; }
.primary:hover { background-color: #1e40af; }
```

## Verify after implementation

Tab and Shift+Tab through every action in visual order. Check that the entire ring stays visible, including while hovering. Activate links with Enter and any retained button with Enter and Space. Confirm each reaches its intended outcome. At 320 CSS pixels wide and at 200% text zoom, check for wrapping without clipping or horizontal scrolling.

This review used the source and calculated colors. Browser behavior and destinations remain untested. The action hierarchy is a design recommendation based on this page. The UI/UX Pro Max landing-page search returned no matching pattern.
