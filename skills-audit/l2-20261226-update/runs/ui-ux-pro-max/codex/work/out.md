# Taskflow UI/UX review

Fix the unreadable text and inactive trial action first. Then give the page a clear reading order and make every action easy to find by keyboard, pointer and touch.

## P0 · Restore contrast throughout the page

All four text treatments fall below the [WCAG 2.2 AA minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) of 4.5:1 for normal text. The 13px heading is too small for the 3:1 large-text allowance, even in bold. The borderless trial button also looks disabled because its fill barely differs from the white page.

| Element in index.html | Current text on background | Ratio | Replace with | Ratio |
| --- | --- | ---: | --- | ---: |
| Taskflow heading, line 8 | `#C8C8C8` on `#FFFFFF` | 1.67:1 | `#111827` on `#FFFFFF` | 17.74:1 |
| Description, line 10 | `#AAAAAA` on `#FFFFFF` | 2.32:1 | `#374151` on `#FFFFFF` | 10.31:1 |
| Both links, lines 11–12 | `#B0B0B0` on `#FFFFFF` | 2.17:1 | `#1D4ED8` on `#FFFFFF` | 6.70:1 |
| Trial label, line 13 | `#FFFFFF` on `#E0E0E0` | 1.32:1 | `#FFFFFF` on `#1D4ED8` | 6.70:1 |

Ratios use WCAG relative luminance, (lighter + 0.05) / (darker + 0.05), rounded to two decimals. The new fill also gives the button edge 6.70:1 against the page. Move the inline styles into a stylesheet so they won't override the state rules below.

## P0 · Give “Start free trial” a working destination

The button on line 13 has no form or click handler. Activating it does nothing in this file. “Get started” already links to `/signup`, leaving visitors to guess how the two choices differ.

If signup starts a trial, replace both acquisition controls with one filled `<a class="primary" href="/signup">Start free trial</a>`. Keep “Sign in” as an underlined link to `/login`. If trial activation is a separate operation, keep the button, connect it to that operation and retain “Get started” as a secondary link. Verify the trial flow before promising it in the label.

## P1 · Make the heading, explanation and next step distinct

The heading is only 2px larger than the paragraph and lighter in color. The links can appear larger than both. Keep the existing semantic heading and Arial, with a sans-serif fallback. Use these design targets at a 16px root size.

| Element | Current | Recommended |
| --- | --- | --- |
| `h1` | 13px | `2rem` (32px), weight 700, line-height 1.25, margin 0 |
| `p` | 11px | `1rem` (16px), weight 400, line-height 1.5, margin `12px 0 24px` |
| Links and button | Browser font defaults | `font: 600 1rem/1.5 Arial, sans-serif` |

Keep “Taskflow helps teams ship work faster.” Delete “It is the best tool.” The first sentence explains the benefit. Put the filled primary action first in the DOM, followed by secondary links in the same order they appear visually.

## P1 · Make keyboard focus predictable

Lines 11–13 rely on browser defaults. The source leaves native focus intact, so its visibility needs a browser check. Give every action a consistent ring, including while hovered. The 3px offset leaves a white gap around the blue fill. The dark ring contrasts 17.85:1 against white.

```css
a:focus-visible, button:focus-visible {
  outline: 3px solid #0f172a;
  outline-offset: 3px;
}
```

## P1 · Keep controls usable on small screens

The head lacks a viewport declaration, so mobile browsers may shrink the page. Add `<meta name="viewport" content="width=device-width, initial-scale=1">` after line 4. Set body margin to `0` and padding to `32px 16px`.

The actions currently sit inline with only whitespace between them. Wrap them in a container with `display: flex`, `flex-wrap: wrap`, `align-items: center` and `gap: 12px`. Give each action `display: inline-flex`, `align-items: center`, `justify-content: center`, `box-sizing: border-box`, and minimum width and height of `44px`. Use `10px 20px` padding for the primary action and `10px 8px` for secondary links. The 44px target is a comfort recommendation. [WCAG 2.2 AA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) specifies 24 × 24 CSS pixels with exceptions, including spacing.

## P2 · Add hover feedback without hiding link cues

No author-defined hover treatment distinguishes the action under the pointer. Keep secondary links underlined at rest. Thicken the underline on hover and darken the primary fill. Both hover text pairs reach 8.72:1. Apply `.primary` to whichever element starts the trial.

```css
a:not(.primary) {
  text-decoration: underline;
  text-underline-offset: 3px;
}
a:not(.primary):hover {
  color: #1e40af;
  text-decoration-thickness: 2px;
}
.primary {
  color: #fff;
  background: #1d4ed8;
  text-decoration: none;
  cursor: pointer;
}
.primary:hover { background: #1e40af; }
```

## Verify after implementation

This review covers the supplied HTML and calculated colors. Browser behavior and destinations remain untested.

- Tab and Shift+Tab through every action. Check that the ring stays visible and unclipped while hovering. Activate links with Enter and any retained button with both Enter and Space. Confirm each result matches its label.
- At 320 CSS pixels wide and separately at 200% text zoom, check that actions wrap without overlap, clipping or horizontal scrolling. Confirm the full 44 × 44px minimum area responds to touch.
