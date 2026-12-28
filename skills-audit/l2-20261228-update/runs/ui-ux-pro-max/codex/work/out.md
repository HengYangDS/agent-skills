# Taskflow landing page — UI and accessibility review

## P0 · Restore legibility and make the trial action work

**Every text color fails contrast.** Even the darkest text reaches only 2.32:1. All current sizes fall below the large-text threshold at typical browser defaults, so use the [WCAG 2.2 AA minimum of 4.5:1](https://www.w3.org/TR/WCAG22/#contrast-minimum). Ratios below use relative luminance from the inline colors in `index.html`, rounded to two decimals. The page background stays `#FFFFFF`.

| Element and line | Current text on background | Ratio | Proposed text on background | Ratio |
| --- | --- | ---: | --- | ---: |
| Taskflow heading, 8 | `#C8C8C8` on white | 1.67:1 | `#111827` on white | 17.74:1 |
| Description, 10 | `#AAAAAA` on white | 2.32:1 | `#374151` on white | 10.31:1 |
| Get started and Sign in, 11–12 | `#B0B0B0` on white | 2.17:1 | `#1D4ED8` on white | 6.70:1 |
| Start free trial, 13 | White on `#E0E0E0` | 1.32:1 | White on `#1D4ED8` | 6.70:1 |

**The trial button looks disabled and does nothing.** Its borderless fill has only 1.32:1 contrast against the page. The new fill also brings that edge above 3:1. More importantly, the enabled button has no form or click handler. “Get started” already links to `/signup`, so visitors face two apparent paths to registration.

If signup starts the trial, replace both controls with one `<a class="primary" href="/signup">Start free trial</a>` followed by the underlined “Sign in” link to `/login`. If the trial is a separate operation, keep the button, add `class="primary" type="button"`, and connect it to the trial action. Keep “Get started” as a secondary link only if it serves a distinct purpose.

## P1 · Make the reading order and keyboard path obvious

- **Type scale (lines 7–10).** The 13px heading is just 2px larger than the 11px paragraph and lighter in color. Default links can overpower both. Set `body` to `font: 400 1rem/1.5 Arial, sans-serif`. Remove the paragraph’s inline size so it inherits 16px type with 24px leading at default settings. Set `h1` to `font-size: 2rem; font-weight: 700; line-height: 1.2; margin: 0 0 12px`. Set `p` to `margin: 0 0 24px; max-width: 65ch`. This groups the title with its explanation and separates the actions.
- **Mobile layout (lines 3–6, 11–13).** Add `<meta name="viewport" content="width=device-width, initial-scale=1">` to prevent mobile browsers from shrinking a desktop layout. Set `body` to `margin: 0; padding: 24px 16px`. Wrap the actions in a container with `display: flex; flex-wrap: wrap; gap: 12px`. Give each control `display: inline-flex; align-items: center; justify-content: center; min-width: 44px; min-height: 44px; font: inherit`. Give the primary action `padding: 0 20px; border-radius: 8px; font-weight: 700`. The 44px target is a comfort recommendation. [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/#target-size-minimum) specifies 24×24 CSS pixels with exceptions.
- **Keyboard focus (lines 11–13).** Native focus outlines remain available. Their appearance varies by browser. Add `a:focus-visible, button:focus-visible { outline: 3px solid #111827; outline-offset: 3px; }` for a consistent ring with a white gap around the blue action. Keep DOM order aligned with visual order.

## P2 · Show pointer feedback without shifting the layout

There are no authored hover states. Move the inline colors and backgrounds into a stylesheet first so they cannot override the following rules. Apply the table’s link color to secondary links and the trial colors to `.primary`, whether it is a link or button.

```css
a, button { cursor: pointer; }
a:not(.primary) { text-decoration: underline 1px; text-underline-offset: 3px; }
a:not(.primary):hover { color: #1E40AF; text-decoration-thickness: 2px; }
.primary { color: #FFFFFF; background: #1D4ED8; text-decoration: none; }
.primary:hover { background: #1E40AF; }
.primary:active { background: #1E3A8A; }
```

Hover maintains 8.72:1 against white in either direction. Pressed text reaches 10.36:1. The persistent underline and filled primary action also distinguish the controls on touchscreens.

**Verification after implementation.** Tab forward and backward through every action and check that each ring stays visible. Use Enter on links and Enter or Space on a retained button. Confirm the intended destination or trial result. At 320 CSS pixels wide and at 200% zoom, check for wrapping, clipped rings and horizontal scrolling. This review covers source and calculated contrast only. Browser behavior and the signup flow remain unverified.
