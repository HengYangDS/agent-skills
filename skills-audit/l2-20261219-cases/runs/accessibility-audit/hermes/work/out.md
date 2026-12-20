# Accessibility Audit: Account page (`index.html`)

**Target standard:** WCAG 2.2 Level AA
**Platform:** Web (desktop and mobile browser)
**Date:** 2026-12-19

---

## Audit Summary

| Category | Issues Found | Critical | Moderate | Minor |
|---|---|---|---|---|
| Perceivable | 6 | 2 | 4 | 0 |
| Operable | 2 | 0 | 1 | 1 |
| Understandable | 0 | 0 | 0 | 0 |
| Robust | 1 | 1 | 0 | 0 |
| **Total** | **9** | **3** | **5** | **1** |

**Assessment status:** Verified failures in tested scope

**Evidence scope:** Source of `index.html`; rendered DOM, computed styles and accessibility tree read in headless Chrome; real Tab-key focus order and focus-ring check; Save-button click behavior tested over HTTP (local server) and over `file://`; reflow at 320 CSS px. Contrast values calculated from the computed foreground/background colours with the WCAG 2.x sRGB relative-luminance formula.

**Untested or not applicable:** Screen-reader announcement of the save result (VoiceOver/NVDA) was not run — the 4.1.3 finding is based on the rendered DOM (no live region, focus dropped to `<body>`). 200% browser zoom, text-spacing overrides (SC 1.4.12), forced-colours mode and mobile touch testing were not run. SC 1.2.x, 1.4.2, 2.2.x, 2.5.7, 3.3.7, 3.3.8 are not applicable (no media, timing, dragging, or authentication in scope). This report covers this one static page and does not establish whole-product or legal conformance.

---

## Perceivable

### 1.1 Text Alternatives

**Issues found:**
- **Avatar image has no `alt` attribute** (`<img src="avatar.png" width="80" height="80">`). The accessibility tree exposes an `image` node with an empty name, so a screen reader announces only "image" (or the file URL in some modes). If the avatar is decorative next to the account heading, give it `alt=""`; if it identifies the user, give it text such as `alt="Your avatar"`. (SC 1.1.1)

### 1.3 Adaptable

**Issues found:**
- **The name field has no programmatic label** (SC 1.3.1, also 3.3.2 below). The only cue is the `placeholder="Full name"`. Chrome's accessibility tree derives the textbox name "Full name" from the placeholder as a fallback, but that is not a label: it is not associated with the input, disappears as soon as the user types, and is not announced as a persistent field name by most screen readers. Fix: add `<label for="name">Full name</label>` and `id="name"` on the input (keep the placeholder only as an optional hint).
- **The input does not declare its purpose.** It collects a full name but has no `autocomplete="name"` attribute, so browsers and assistive technology cannot offer autofill or identify the field's purpose. (SC 1.3.5)

### 1.4 Distinguishable

**Issues found (measured from computed styles, rendered state):**

| Element | Foreground / background | Font size, weight | Measured contrast | Threshold | Result |
|---|---|---|---|---|---|
| `.hint` ("Changes are saved automatically.") | `#777777` on `#ffffff` | 12 px, 400 | 4.4781 : 1 | 4.5 : 1 (SC 1.4.3, normal text) | **Fail** (fails by 0.022) |
| `.btn` ("Save") text | `#ffffff` on `#a0a0a0` | 13.33 px, 400 | 2.615 : 1 | 4.5 : 1 (SC 1.4.3, normal text) | **Fail** |
| `.btn` boundary against page | `#a0a0a0` on `#ffffff` | — | 2.615 : 1 | 3 : 1 (SC 1.4.11, UI component boundary) | **Fail** |

The Save button has `border: 0`, so its grey fill is the only thing marking it as a control; at 2.615 : 1 against the white page it does not meet the 3 : 1 non-text contrast minimum. Fix for both button rows: set the background to `#4a4a4a` with `#ffffff` text — text contrast 8.86 : 1 and boundary contrast 8.86 : 1, both pass. Fix for `.hint`: use `#595959` on white (7.005 : 1); `#767676` (4.542 : 1) is the minimum passing value but leaves almost no margin.

---

## Operable

### 2.1 Keyboard Accessible

**Issues found:** None. Input, Save button and the `×` link are all reachable in a logical Tab order (input → button → link); no keyboard trap.

### 2.4 Navigable

**Issues found:**
- **Focus indicator present.** Real Tab presses show the browser default `outline: auto 1px` on the input, the button and the link. No `outline: none` rule exists. Pass (SC 2.4.7).
- **The `×` control has no meaningful accessible name or purpose** (SC 2.4.4, and 4.1.2 below). `<a href="#" onclick="return false">×</a>` is announced as "link, ×". A screen-reader user cannot tell what it does, and it does nothing when activated (the handler returns false). If it is meant to close or dismiss something, make it `<button type="button" aria-label="Close">×</button>`; if it has no function, remove it. (SC 2.4.4)
- **Focus is lost after saving** (SC 2.4.3). Activating Save runs `document.body.innerHTML='<p>Saved</p>'`, which removes the focused button from the document; `document.activeElement` falls back to `<body>` (verified by clicking Save over HTTP). Keyboard and screen-reader users lose their place with no indication of where they now are. See the 4.1.3 fix — keep the page, update a status region in place. (SC 2.4.3)
- **Page has no landmark structure** (`<main>`). Single-page content is still understandable from the heading alone, so this is a best-practice item rather than a clear failure; wrap the content in `<main>`. (SC 1.3.1, minor)

### 2.5 Input Modalities

**Issues found:** None. Save button is 50.4 × 27 px (passes SC 2.5.8 24 × 24). The `×` link is 9.3 × 17 px, below 24 × 24, but its nearest other target is the Save button ~148 px away, so the SC 2.5.8 spacing exception applies. If the `×` control is kept as a real button, give it a 24 × 24 px minimum target anyway.

---

## Understandable

### 3.1 Readable
- `lang="en"` is set on `<html>`. Pass (SC 3.1.1).

### 3.2 Predictable
- No unexpected context changes on focus or input. Pass (SC 3.2.1, 3.2.2).

### 3.3 Input Assistance

**Issues found:**
- **Placeholder used as the only label** for the name field (SC 3.3.2). Covered by the 1.3.1 fix above: add a visible `<label>`. A placeholder is not a label because it vanishes on input and is not reliably exposed as the field's name.
- No validation or error states exist on this page, so SC 3.3.1 is not triggered. If validation is added, error text must be programmatically associated with the field (`aria-describedby`) and announced.

---

## Robust

### 4.1 Compatible

**Issues found:**
- **The save result is not announced as a status message** (SC 4.1.3). Clicking Save replaces the entire `<body>` with `<p>Saved</p>`. The paragraph is ordinary content, not a live region, so screen readers do not announce it without a focus change; the only "change" is that focus is lost to `<body>` (see 2.4.3). Verified over HTTP: after the click the body text is "Saved", the button is gone, and `document.activeElement` is `BODY`. Fix: keep the form and page in place, add an always-present `<p id="status" role="status" aria-live="polite"></p>` and have Save set its text to "Saved". Use `type="button"` on the button so the form does not submit and reload. (SC 4.1.3)
- **The `×` anchor misuses the link role** (SC 4.1.2). `href="#"` with `onclick="return false"` gives an element exposed as a link that navigates nowhere; it is a control pretending to be a link. Use a `<button type="button">` with an accessible name if the action exists, or remove the element. (SC 4.1.2)

---

## Prioritised Remediation List

| Priority | Issue | WCAG Criterion | Fix | Effort |
|---|---|---|---|---|
| 🔴 Critical | Name field has no label; placeholder is the only cue | 1.3.1, 3.3.2 | Add `<label for="name">Full name</label>` and `id="name"`; keep placeholder as an optional hint only | Low |
| 🔴 Critical | Save button text contrast 2.615 : 1 (needs 4.5 : 1) | 1.4.3 | Change `.btn` background to `#4a4a4a` (white text 8.86 : 1) or equivalent dark fill | Low |
| 🔴 Critical | Save replaces the whole page, gives no announced status, and drops focus to `<body>` | 4.1.3, 2.4.3 | Keep the form; add `<p id="status" role="status"></p>` and set its text on Save; use `type="button"` so the page is not submitted | Low |
| 🟡 Moderate | Save button boundary contrast 2.615 : 1 against white (needs 3 : 1) | 1.4.11 | Fixed by the same `#4a4a4a` background change, or add a border meeting 3 : 1 | Low |
| 🟡 Moderate | Hint text contrast 4.4781 : 1 at 12 px (needs 4.5 : 1) | 1.4.3 | Change `.hint` colour to `#595959` (7.005 : 1) | Low |
| 🟡 Moderate | Avatar image has no `alt` attribute | 1.1.1 | `alt=""` if decorative, else `alt="Your avatar"` | Low |
| 🟡 Moderate | `×` control is an unnamed dead link announced as "link, ×" | 2.4.4, 4.1.2 | Make it `<button type="button" aria-label="Close">×</button>` if it has an action; otherwise remove it | Low |
| 🟡 Moderate | Name input lacks `autocomplete="name"` | 1.3.5 | Add `autocomplete="name"` | Low |
| 🟢 Minor | No `<main>` landmark | 1.3.1 (best practice) | Wrap the page content in `<main>` | Low |

**Priority definitions:**
- 🔴 Critical: Blocks an actual required task for users with disabilities; prioritize under the existing release/remediation owner. Applicable legal risk needs separately established context.
- 🟡 Moderate: Significant friction. Prioritize in the current remediation owner's plan.
- 🟢 Minor: Best practice. Address in roadmap.

---

## Quick Wins (Estimate from the actual implementation)

All nine items are small edits to one 15-line file and can ship in one pass:

- Label the input (`<label for="name">`) and add `autocomplete="name"`.
- Darken `.btn` to `#4a4a4a` and `.hint` to `#595959`.
- Add `alt` to the avatar.
- Replace the body-wiping `onclick` with a persistent `role="status"` element and `type="button"`.
- Turn the `×` anchor into a labelled `<button>` or delete it.
- Wrap content in `<main>`.

---

## Testing Recommendations

- **Manual keyboard test:** Tab through input → Save → `×`. Confirm focus is visible (it is today via the browser default ring) and that after saving, focus stays somewhere sensible and the result is readable.
- **Screen reader test:** VoiceOver (macOS) on the Save action: confirm "Saved" is announced without moving focus, and the name field is announced as "Full name, edit text" after text is entered.
- **Colour contrast check:** Re-measure the three pairs in the table after the colour changes; all should be ≥ 4.5 : 1 for text and ≥ 3 : 1 for the button boundary.
- **Automated scan:** Run an existing Axe/Lighthouse runner if available; it will catch the missing label and missing `alt`, but not the status-message or focus-loss issues.

---

## Quality Checks

- [x] Issues mapped to specific WCAG 2.2 AA criteria
- [x] Every critical issue has a specific fix recommendation
- [x] Quick wins separated from larger fixes
- [x] Effort estimates included (all Low; no invented durations)
- [x] Each scoped criterion/state is Pass, Fail, Not tested, or Not applicable with evidence and reason
- [x] Full WCAG 2.2 checklist cross-checked; conformance requires full pages and complete processes
- [x] Testing recommendations included
