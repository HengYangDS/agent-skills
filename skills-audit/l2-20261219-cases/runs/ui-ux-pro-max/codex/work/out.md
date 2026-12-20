# Taskflow UI/UX review

Fix readability and the trial action first. The faintest text on the page is the label on the control asking visitors to act, and that control has no action in `index.html`.

## P0 — Restore contrast and make the trial work

**Text contrast (lines 7–13).** All four pairs fall below the WCAG 2.2 AA threshold of **4.5:1** for normal text (SC 1.4.3). Even bold, the `13px` heading is below the large-text cutoff of `14pt` (about `18.7px` bold, or `24px` regular). The large-text threshold is **3:1**. Even if “Taskflow” qualifies for the logotype exception, it is the only heading and should be easy to read. Ratios use the declared sRGB colors, rounded only for display.

| Element                             | Current text / background |  Ratio | Recommended text / background |   Ratio |
| ----------------------------------- | ------------------------- | -----: | ----------------------------- | ------: |
| `h1` Taskflow · 8                   | `#c8c8c8` / `#ffffff`     | 1.67:1 | `#111827` / `#ffffff`         | 17.74:1 |
| `p` Description · 10                | `#aaaaaa` / `#ffffff`     | 2.32:1 | `#374151` / `#ffffff`         | 10.31:1 |
| `a` Get started and Sign in · 11–12 | `#b0b0b0` / `#ffffff`     | 2.17:1 | `#1d4ed8` / `#ffffff`         |  6.70:1 |
| `button` Start free trial · 13      | `#ffffff` / `#e0e0e0`     | 1.32:1 | `#ffffff` / `#1d4ed8`         |  6.70:1 |

With `border: none`, the pale fill also gives the button just **1.32:1** against the white page. It looks disabled. The blue fill raises that boundary to **6.70:1**, above the **3:1** target for essential control cues (SC 1.4.11).

**Action hierarchy (lines 11–13).** “Get started” links to `/signup`, “Sign in” links to `/login`, and “Start free trial” has neither a form nor a click handler. The two onboarding labels suggest competing paths without explaining the difference. I recommend one prominent trial action:

- If `/signup` starts the trial, replace the first link and the inert button with one `<a class="primary" href="/signup">Start free trial</a>`. Keep “Sign in” as an underlined secondary link.
- If the trial is a separate in-page action, wire the native `<button type="button" class="primary">` to that action. Rename “Get started” to “Create account” and keep both links secondary. Put the primary action first in the DOM and on screen.

## P1 — Make the page easy to scan and operate

Move the inline styles into a `<style>` block in `<head>` and remove the corresponding `style` attributes. Otherwise the inline colors can override the hover rules. Keep the white page background and the single semantic `h1`.

- **Type (lines 7–10).** The title is only `2px` larger than the description (`13px − 11px`) and can be smaller than the links. Set `body` to `font: 400 1rem/1.5 Arial, sans-serif`. Change `h1` from `13px` to `2rem` with `font-weight: 700; line-height: 1.2; margin: 0 0 12px`. Let `p` inherit `1rem` instead of `11px` and use `margin: 0 0 24px`. At a `16px` root this gives a `32px` title, `16px` body text and a `24px` body line height. The larger gap before the actions keeps the title and explanation together.
- **Mobile layout (lines 3–6, 11–13).** Add `<meta name="viewport" content="width=device-width, initial-scale=1">` so phones need not shrink a desktop layout. Give `body` `margin: 0 auto; max-width: 60ch; padding: 32px 16px`. Wrap the actions in a container with `display: flex; flex-wrap: wrap; gap: 12px; align-items: center` instead of relying on spaces between inline elements.
- **Hit areas (lines 11–13).** Set `a, button` to `display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; min-width: 44px; min-height: 44px; font: inherit`. Give `.primary` `padding: 10px 20px; border: 0; border-radius: 8px; font-weight: 700; text-decoration: none` and the white-on-blue pair above. The `44px` target is a comfort recommendation; SC 2.5.8 AA specifies `24 × 24` CSS pixels with exceptions. Actual target sizes were not measured.
- **Keyboard focus (lines 11–13).** The source leaves focus to the browser; it does not suppress the native outline. For consistent visibility (SC 2.4.7), use `a:focus-visible, button:focus-visible { outline: 3px solid #111827; outline-offset: 3px; }`. The white gap separates the ring from the blue fill. Keep the native fallback and the ring visible during hover.

## P2 — Add pointer feedback and tighten the copy

There are no authored hover or pressed states. Set `cursor: pointer` on enabled actions. Keep secondary links underlined at rest (`text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px`). Use these rules after the base styles; the darker colors retain **8.72:1** and **10.36:1** against white, respectively.

```css
@media (hover: hover) {
  a:not(.primary):hover {
    color: #1e40af;
    text-decoration-thickness: 2px;
  }
  .primary:hover {
    background-color: #1e40af;
  }
}
a:not(.primary):active {
  color: #1e3a8a;
}
.primary:active {
  background-color: #1e3a8a;
}
```

On line 10, cut “It is the best tool.” Keep the benefit: “Taskflow helps teams ship work faster.”

**Verification after implementation:** Tab and Shift+Tab through the actions in reading order. Check the entire ring stays visible, including on hover. Use Enter on links and Enter or Space on a button; confirm the intended destination or result. At 320 CSS pixels wide and separately at 200% zoom, check that text and actions wrap without clipping or horizontal scrolling. This review covers source and calculated contrast, not a live browser or the signup flow.
