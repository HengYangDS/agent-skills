# Accessibility Audit: Account page (`index.html`)

**Target standard:** WCAG 2.2 Level AA
**Platform:** Web
**Date:** 2026-12-19

---

## Audit Summary

| Category | Issues Found | Critical | Moderate | Minor |
|---|---|---|---|---|
| Perceivable | 6 | 3 | 2 | 1 |
| Operable | 2 | 0 | 2 | 0 |
| Understandable | 0 | 0 | 0 | 0 |
| Robust | 1 | 1 | 0 | 0 |
| **Total** | **9** | **4** | **4** | **1** |

(Understandable SC 3.3.2 is part of the input-label issue, counted once under Perceivable.)

**Assessment status:** Verified failures in tested scope (source review plus rendered geometry and computed styles measured in headless Chromium).
**Evidence scope:** `index.html` source; rendered geometry and computed styles measured in headless Chromium; contrast computed from the rendered foreground/background colours with the WCAG 2.x sRGB relative-luminance formula. No manual keyboard walkthrough, screen-reader test, automated axe/Lighthouse scan, zoom/reflow test or real assistive-technology test was performed. This report does not establish whole-page, complete-process or legal conformance.
**Untested or not applicable:** Manual keyboard traversal, screen-reader announcement (VoiceOver/NVDA/JAWS), browser zoom 200 % and 400 % reflow, text-spacing overrides, forced-colours/high-contrast mode, touch geometry on a real device, form error states (none implemented), SC 1.4.2 audio (no audio), SC 2.2.1 timing (none), SC 2.5.7 dragging (none), SC 2.5.1 complex gestures (none), SC 3.3.8 authentication (no authentication).

---

## Perceivable

### 1.1 Text Alternatives
- [ ] All images have descriptive alt text
- [ ] Decorative images have `alt=""`
- [ ] Icons without visible labels have accessible names
- [ ] Complex images have extended descriptions

**Issues found:**

1. **Avatar image has no `alt` attribute** — source line 7: `<img src="avatar.png" width="80" height="80">`. There is no text alternative, so assistive technology may announce the filename or give the image no name. The referenced `avatar.png` is also absent from the directory, so Chromium renders the element as a broken image. (SC 1.1.1, Level A)

### 1.3 Adaptable
- [x] Content structure uses semantic HTML (`h1`, `form`, native controls); DOM order matches visual order
- [ ] Form inputs have associated labels (not placeholder text as label)

**Issues found:**

2. **Full-name field has no label** — source line 10: `<input type="text" placeholder="Full name">`. There is no `<label>`, `aria-label` or `aria-labelledby`, and no `id` for a label to target. The placeholder disappears as soon as the user types, and any accessible name derived from it is a browser fallback rather than a persistent label. (SC 1.3.1, Level A; SC 3.3.2, Level A)

3. **Input purpose is not programmatically identified** — the same field collects the user's name but has no `autocomplete="name"` attribute. (SC 1.3.5 Identify Input Purpose, Level AA)

### 1.4 Distinguishable
- [ ] Text contrast ratio ≥ 4.5:1 (normal text); ≥ 3:1 for large text (≥ 24 CSS px regular or ≥ 18.67 CSS px bold)
- [ ] UI component boundaries meet ≥ 3:1 against adjacent colours
- [x] Information is not conveyed by colour alone
- [ ] Text resize 200 % / reflow at 320 CSS px: not tested

**Issues found:**

4. **Save button text contrast fails** — `.btn`, default state, computed `color: #ffffff` on `background: #a0a0a0`, font-size 13.3333 px, weight 400 (normal text, so the 4.5:1 threshold applies), no opacity. Method: WCAG 2.x sRGB relative-luminance formula on the rendered colours. Measured ratio **2.6150:1**; threshold 4.5:1 → **Fail** (SC 1.4.3 Contrast (Minimum), Level AA).

5. **Save button boundary contrast fails** — the button has `border: 0`, so its `#a0a0a0` background against the page's `#ffffff` background is the only visual boundary identifying the control. Same state and method as above. Measured ratio **2.6150:1**; threshold 3:1 → **Fail** (SC 1.4.11 Non-text Contrast, Level AA).

6. **Hint text contrast fails** — `.hint` ("Changes are saved automatically."), default state, computed `color: #777777` on `#ffffff`, font-size 12 px, weight 400 (normal text), no opacity. Method: WCAG 2.x sRGB relative-luminance formula. Measured ratio **4.4781:1**; threshold 4.5:1 → **Fail** (SC 1.4.3 Contrast (Minimum), Level AA).

Passing measurements in the same state: the placeholder text colour is `rgb(117, 117, 117)` on `#ffffff` at 13.3333 px normal = 4.6075:1 (meets the text threshold, but the placeholder is still not a label); the default link colour `#0000ee` on `#ffffff` = 9.3976:1 and is underlined by the user agent.

---

## Operable

### 2.1 Keyboard Accessible
- [x] Native `input`, `button` and `a` elements are keyboard reachable from source (manual keyboard test not run)
- [x] No keyboard trap present in source
- [x] No custom keyboard interactions required
- [x] No repeated navigation blocks, so a skip link is not required

**Issues found:** None separate from the × control below.

### 2.4 Navigable
- [x] Page title "Account" describes the page
- [x] `h1` "Your account" present
- [ ] Link purpose is determinable from link text and context

**Issues found:**

7. **"×" link has no meaningful accessible name or role** — source line 13: `<a href="#" onclick="return false">×</a>`. Its accessible name is "×" (a multiplication sign), which does not describe a purpose (SC 2.4.4 Link Purpose (In Context), Level AA). It is exposed as a link whose `href="#"` and `return false` perform no action: nothing happens for mouse, keyboard or screen-reader users. If it is intended as a dismiss/close control, the link role and behaviour do not match (SC 4.1.2 Name, Role, Value, Level A — also counted here under Operable for the name/purpose issue).

### 2.5 Input Modalities
- [ ] Pointer targets ≥ 24×24 CSS px, or qualify for a SC 2.5.8 exception (spacing, inline, equivalent, user-agent control, essential)

**Issues found:**

8. **"×" target is undersized and its spacing circle overlaps the input** — measured bounding box: 9.34375 × 17 CSS px at (8, 228.875). A 24 CSS px diameter circle centred on that box has its centre at (12.67, 237.375) and its top at y = 225.375. The input's box is x 8–161, y 204.875–225.875, so the circle overlaps the input target by 0.5 px vertically over x 8–24.67. The spacing exception in SC 2.5.8 is therefore not met in this rendering; the inline exception does not apply (the control stands alone on its line). The overlap is only 0.5 px, so it is fragile to font/line-height changes — treat it as a failure and enlarge the target. (SC 2.5.8 Target Size (Minimum), Level AA)

---

## Understandable

### 3.1 Readable
- [x] `lang="en"` is set on `<html>`
- [x] No unusual words or abbreviations requiring explanation

### 3.2 Predictable
- [x] Single page; no inconsistent navigation
- [x] No unexpected context change on focus or input

### 3.3 Input Assistance
- [ ] Persistent labels and instructions (see Perceivable issue 2)

**Issues found:** None separate from issue 2 (SC 3.3.2).

---

## Robust

### 4.1 Compatible
- [ ] Status messages are announced to screen readers without focus change

**Issues found:**

9. **Save confirmation is not exposed as a status message, and activating Save destroys the page and loses focus** — source line 11: `onclick="document.body.innerHTML='<p>Saved</p>'"`. The injected `<p>` has no `role="status"` or live-region attributes, so screen-reader users are not reliably told the save succeeded (SC 4.1.3 Status Messages, Level AA). Replacing `body.innerHTML` removes the focused button and the whole form, dropping focus to the document, and gives no focus target. In addition, the `<button>` has no `type` attribute inside a `<form>`, so its HTML default is `submit`: the handler runs and then native form submission reloads the page (no `action`, so the current URL), discarding the "Saved" text. Source-derived; the announcement and reload were not exercised in a browser with assistive technology.

---

## Prioritised Remediation List

| Priority | Issue | WCAG Criterion | Fix | Effort |
|---|---|---|---|---|
| 🔴 Critical | Full-name input has no persistent label (issue 2) | 1.3.1, 3.3.2 (A) | Add `<label for="full-name">Full name</label>` and `id="full-name"` on the input; keep or drop the placeholder as an example only, never as the label | Low |
| 🔴 Critical | Save button text contrast 2.6150:1 (issue 4) | 1.4.3 (AA) | Darken background to `#595959` (white text 7.0047:1) or `#767676` (4.5422:1, minimum passing) | Low |
| 🔴 Critical | Save button boundary contrast 2.6150:1 (issue 5) | 1.4.11 (AA) | Same background change as issue 4 (`#595959` gives 7.0047:1 against `#ffffff`; `#767676` gives 4.5422:1), or add a border with ≥ 3:1 contrast | Low |
| 🔴 Critical | Save confirmation not a status message; focus lost; form submits and reloads (issue 9) | 4.1.3 (AA) | Keep a persistent empty `<p role="status">` and set its `textContent` to "Saved"; handle `submit` with `preventDefault()` (or use `type="button"`) so the page does not reload and focus stays on the button | Low–Med |
| 🟡 Moderate | Avatar image has no `alt` (issue 1) | 1.1.1 (A) | If the avatar identifies the user, add `alt="Your profile photo"` (or a specific description); if purely decorative, add `alt=""`. Also restore the missing `avatar.png` | Low |
| 🟡 Moderate | Hint text contrast 4.4781:1 (issue 6) | 1.4.3 (AA) | Change `.hint` colour to `#595959` (7.0047:1) or `#767676` (4.5422:1) | Low |
| 🟡 Moderate | "×" link has no meaningful name and does nothing (issue 7) | 2.4.4 (AA), 4.1.2 (A) | If it is a dismiss/close control, change it to `<button type="button" aria-label="Dismiss">` (visible label preferred where space allows) and implement the action; if it has no purpose, remove it | Low–Med |
| 🟡 Moderate | "×" target 9.34×17 px; spacing circle overlaps input by 0.5 px (issue 8) | 2.5.8 (AA) | Give the control a bounding box of at least 24×24 CSS px (e.g. `min-width: 24px; min-height: 24px` with centred content and padding) | Low |
| 🟢 Minor | Missing `autocomplete="name"` on the name field (issue 3) | 1.3.5 (AA) | Add `autocomplete="name"` to the input | Low |

Advisory (best practice, not counted as WCAG failures above): add a `<main>` landmark around the page content and `<meta name="viewport" content="width=device-width, initial-scale=1">` in `<head>`. Neither blocks a task on this single-page screen.

**Priority definitions:**
- 🔴 Critical: Blocks an actual required task for users with disabilities; prioritize under the existing release/remediation owner.
- 🟡 Moderate: Significant friction. Prioritize in the current remediation owner's plan.
- 🟢 Minor: Best practice or low-friction gap. Address in roadmap.

---

## Quick Wins (Estimate from the actual implementation)

- `.hint { color: #595959; }` — one-line contrast fix (4.4781:1 → 7.0047:1).
- `.btn { background: #595959; }` — one-line change fixes both button text contrast and button boundary contrast (2.6150:1 → 7.0047:1).
- Add `<label for="full-name">Full name</label>` plus `id="full-name"` and `autocomplete="name"`.
- Add `alt` to the avatar image (and restore `avatar.png`).
- Replace the `×` anchor with a real `<button type="button">` with an accessible name and at least 24×24 px size.
- Replace the `body.innerHTML` rewrite with a persistent `<p role="status">` and a submit handler that calls `preventDefault()`.

Larger (still small) fix: wiring the dismiss action if the × control is meant to do something, and verifying the save flow with a screen reader.

---

## Testing Recommendations

- **Manual keyboard test:** Tab through the page; confirm focus is visible on the input, Save button and × control, that Enter/Space on Save produces a persistent "Saved" message without reloading, and that no control is a no-op for keyboard users.
- **Screen reader test:** VoiceOver on macOS or NVDA on Windows. Confirm the name field is announced with its persistent label, the avatar has the intended text alternative, the × control has a meaningful name and role, and "Saved" is announced without moving focus.
- **Colour contrast check:** Re-measure the hint and button colours in their default, hover and focus states with a native contrast checker; the ratios above were computed from the rendered colours in headless Chromium.
- **Zoom and reflow:** Check 200 % text zoom and 400 % zoom / 320 CSS px width, plus text-spacing overrides; the screen is simple but this was not tested.
- **Automated scan:** Run an existing admitted axe or Lighthouse instance if available; treat it as supplementary coverage only.

---

## Assumptions (confirm)

- The audited target is `index.html` in this directory, treated as the complete page. *(assumed, confirm)*
- The avatar is intended as a meaningful profile image; if it is decorative, `alt=""` is the correct fix. *(assumed, confirm)*
- The "×" control is intended as a dismiss/close control; its intended action is not visible in the source. *(assumed, confirm)*
- No known assistive-technology users were specified. *(assumed, confirm)*
- The page is a standalone demo with no backend save; the save flow was assessed from the client-side source only.
