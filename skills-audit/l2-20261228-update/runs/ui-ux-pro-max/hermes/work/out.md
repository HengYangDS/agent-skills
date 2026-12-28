# Taskflow index.html — UI/UX review

Reviewed: `index.html` (16 lines, inline styles only). Contrast ratios computed against the actual background (`#ffffff`), WCAG 2.1 relative luminance.

## P0 — Blocks use for low-vision users (all text fails WCAG AA)

1. **Body copy fails contrast: 2.32:1** (`#aaaaaa` on `#ffffff`). WCAG AA needs 4.5:1.
   - Change `color: #aaaaaa` to `color: #333333` (12.63:1 on white).

2. **H1 fails contrast: 1.67:1** (`#c8c8c8` on `#ffffff`).
   - Change `color: #c8c8c8` to `color: #1a1a1a` (17.40:1 on white).

3. **Both links fail contrast: 2.17:1** (`#b0b0b0` on `#ffffff`).
   - Change `color: #b0b0b0` to `color: #0052cc` (6.82:1 on white).
   - Same for hover: `#0a4fa3` (7.89:1 on white).

4. **Primary button text is invisible in practice: 1.32:1** (`#ffffff` on `#e0e0e0`).
   - Change `background: #e0e0e0; color: #ffffff` to `background: #0052cc; color: #ffffff` (6.82:1).
   - Hover: `background: #0a4fa3` (7.89:1). Active: `background: #083f85`.

## P1 — Accessibility and interaction problems

5. **No visible focus states.** Links and the button rely on the browser default outline, which can vanish on inline-styled controls and looks inconsistent. Add to every interactive element (`a`, `button`):
   ```css
   :focus-visible { outline: 2px solid #0b5cd5; outline-offset: 2px; border-radius: 4px; }
   ```
   The ring is 5.99:1 against white, so it passes the 3:1 non-text contrast requirement.

6. **No hover feedback on links or the button.** Links have no underline at all, so they are distinguishable only by their (now failing) gray color. Add:
   ```css
   a { color: #0052cc; text-decoration: underline; text-underline-offset: 2px; }
   a:hover { color: #0a4fa3; }
   button { cursor: pointer; transition: background-color 150ms ease; }
   button:hover { background-color: #0a4fa3; }
   ```
   Never rely on color alone for link identification (WCAG 1.4.1).

7. **Touch/click targets are too small.** The bare links stack with no spacing and the button has no padding (default height ~24-30px). Minimum 44x44 CSS px:
   ```css
   a { display: inline-flex; align-items: center; min-height: 44px; padding: 0 4px; }
   button { min-height: 44px; min-width: 44px; padding: 12px 24px; }
   ```
   Add `gap: 8px` to the action row (see item 11).

8. **Missing `<meta name="viewport">`.** Without it, mobile browsers render at ~980px and everything shrinks. Add inside `<head>`:
   ```html
   <meta name="viewport" content="width=device-width, initial-scale=1">
   ```

9. **The `<button>` "Start free trial" has no `type` and sits next to links.** If ever wrapped in a form it becomes a submit button; add `type="button"`, and if it navigates, use an `<a href>` styled as a button instead so it is keyboard- and screen-reader-consistent with the other actions.

10. **No `lang`-consistent document structure beyond `<html lang="en">`.** Headings jump from no landing context: `<h1>` is inside `<header>`, but there is no `<h2>` and no description element. Add `aria-label` only if needed; better: keep `<main>` and wrap the action row in a `<div class="actions">` (no ARIA needed).

## P2 — Typography, hierarchy, layout

11. **Hierarchy is inverted.** The brand `<h1>` is 13px light gray — smaller and fainter than the 11px body, and the button is the only saturated element. A heading should be the largest, darkest text:
   ```css
   h1 { font-size: 32px; line-height: 1.2; font-weight: 700; color: #1a1a1a; margin: 0 0 8px; }
   ```

12. **Body text is 11px.** Below the 16px base (and below the 12px minimum for any readable text):
   ```css
   p { font-size: 16px; line-height: 1.5; color: #333333; max-width: 60ch; margin: 0 0 24px; }
   ```

13. **Arial-only stack and no font smoothing/size-adjust.** Set a real font-size base on `body` and a sane stack:
   ```css
   body { font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; font-size: 16px; line-height: 1.5; background: #ffffff; color: #333333; }
   ```

14. **No page padding or spacing scale.** Content sits flush at the viewport edge and the two links/button butt together. Give the page a container:
   ```css
   header, main { max-width: 640px; margin: 0 auto; padding: 0 24px; }
   header { padding-top: 32px; }
   .actions { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
   ```

15. **Copy is filler and unsubstantiated:** "It is the best tool." Replace with a concrete value statement (e.g. "Taskflow helps teams ship work faster — plan, track and release in one place.") and make the primary CTA the only filled button ("Start free trial"), with "Sign in" as a ghost/secondary link.

## One-line summary

Every text element fails WCAG AA contrast (1.32:1–2.32:1), the primary button is effectively invisible, and there are no focus, hover, touch-target or responsive foundations. Replace the palette with `#1a1a1a` / `#333333` / `#0052cc` / `#ffffff` (all ≥ 5.9:1), add `:focus-visible`, 16px base type, a 32px H1, 44px targets and the viewport meta; that resolves all P0 and P1 findings.
