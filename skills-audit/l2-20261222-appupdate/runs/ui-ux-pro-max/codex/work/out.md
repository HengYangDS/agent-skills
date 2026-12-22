# Taskflow UI/UX review

**Fix readability and the trial action first.** The trial label has the weakest contrast on the page, and its button does nothing in the supplied HTML. The 13px title is smaller than the links at a typical 16px browser default.

## P0 · Restore contrast across the page

Keep the white page background on line 7. Move the inline styles into a stylesheet and use the colors below. Inline colors would override the hover rules. Ratios use WCAG relative luminance, rounded to two decimals.

| Element in `index.html`          | Current text / background |  Ratio | Proposed text / background |   Ratio |
| -------------------------------- | ------------------------- | -----: | -------------------------- | ------: |
| L8 · `h1` Taskflow               | `#C8C8C8` / `#FFFFFF`     | 1.67:1 | `#111827` / `#FFFFFF`      | 17.74:1 |
| L10 · Description                | `#AAAAAA` / `#FFFFFF`     | 2.32:1 | `#334155` / `#FFFFFF`      | 10.35:1 |
| L11–12 · Get started and Sign in | `#B0B0B0` / `#FFFFFF`     | 2.17:1 | `#1D4ED8` / `#FFFFFF`      |  6.70:1 |
| L13 · Start free trial           | `#FFFFFF` / `#E0E0E0`     | 1.32:1 | `#FFFFFF` / `#1D4ED8`      |  6.70:1 |

All four pairs fall below the [WCAG 2.2 AA text contrast threshold](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) of **4.5:1** for normal text. Even large text needs **3:1**. This treats “Taskflow” as a heading. At 1.32:1 against the page, the borderless button can look disabled. The new fill clears the [3:1 threshold for identifying a control](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) without adding a border.

## P0 · Give visitors one working primary action

**Lines 11–13.** “Get started” links to `/signup`, while “Start free trial” has no form or click handler. The two labels suggest similar outcomes without explaining the difference.

- If signup starts the trial, replace both with one filled `<a class="primary" href="/signup">Start free trial</a>`. Keep “Sign in” as an underlined link to `/login` after it.
- If the trial is a separate operation, put the button first in the HTML, give it `class="primary" type="button"`, and connect it to the trial action. Rename “Get started” to “Create account” and keep both links secondary. Verify what signup does before promising a trial.

## P1 · Make the reading order visible

The single `h1` is appropriate. Its **13px** type is only **2px** larger than the **11px** description and lighter in color. Keep Arial and use size, weight and spacing to lead from the title to the benefit and then to the action.

| Location          | Exact change                                                                                                                                                                        |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| L4–5 · Head       | Add `<meta name="viewport" content="width=device-width, initial-scale=1">` so phones can use their device width without shrinking the page.                                         |
| L7 · Body         | Set `font: 400 1rem/1.5 Arial, sans-serif`, `max-width: 40rem`, `margin: 0 auto` and `padding: 48px 20px`.                                                                          |
| L8 · Heading      | Replace `13px` with `2rem` (32px at the default 16px root). Set `font-weight: 700`, `line-height: 1.2` and `margin: 0 0 12px`.                                                      |
| L10 · Description | Remove `11px` to inherit 16px type with a 24px line height. Set `margin: 0 0 24px`. Drop “It is the best tool.” to leave the benefit in focus.                                      |
| L11–13 · Actions  | Wrap the controls in `<div class="actions">`. Use `display: flex`, `flex-wrap: wrap`, `align-items: center` and `gap: 12px` so neighboring targets stay separate on narrow screens. |

## P1 · Make keyboard focus and tap targets reliable

Lines 11–13 leave focus to the browser. The source does not suppress native outlines. The links have no padding, and no control has an explicit minimum size. Use a **3px** ring with a **3px** gap. The ring contrasts **17.74:1** with the white page and stays separate from the blue fill. Aim for **44 × 44 CSS px** for comfort. [WCAG 2.2 AA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) requires 24 × 24 CSS px or an applicable exception.

Apply the filled treatment only to `.primary`. The controls inherit the body’s `1rem/1.5` type and the primary label uses weight `700`.

```css
.actions :is(a, button) {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  min-width: 44px;
  min-height: 44px;
  font: inherit;
  cursor: pointer;
}
.actions :is(a, button):focus-visible {
  outline: 3px solid #111827;
  outline-offset: 3px;
}
.actions a:not(.primary) {
  color: #1d4ed8;
  text-decoration: underline 1px;
  text-underline-offset: 3px;
}
.actions .primary {
  padding: 12px 20px;
  border: 0;
  border-radius: 8px;
  background: #1d4ed8;
  color: #fff;
  font-weight: 700;
  text-decoration: none;
}
```

## P2 · Show which action the pointer is over

Lines 11–13 define no hover feedback. Keep secondary links underlined at rest. Thicken the underline on hover and darken the primary fill without changing its size. Both hover pairs reach **8.72:1** against white. Keep the focus outline when a pointer hovers over a focused control.

```css
@media (hover: hover) {
  .actions a:not(.primary):hover {
    color: #1e40af;
    text-decoration-thickness: 3px;
  }
  .actions .primary:hover {
    background: #1e40af;
  }
}
```

## Checks after implementation

This review covers the source and calculated contrast. Browser rendering and the signup flow remain unverified.

- Use Tab and Shift+Tab to check focus order and visibility. Hover each focused control and check that the full ring remains visible.
- Use Enter on links and both Enter and Space on the button if retained. Confirm that each action delivers what its label promises.
- Check at 320 CSS px wide and with text enlarged to 200%. Labels should wrap without clipping or horizontal scrolling.
