# Accessibility audit: Your account

**Target:** WCAG 2.2 Level AA (A and AA) · **Platform:** Web, local `index.html` · **Date:** 19 December 2026

**Fix Save first.** The page promises automatic saving, then reports “Saved” without keeping the name. It removes the form and the user's place in it. Someone who cannot see the whole screen has no focused confirmation or way to check the value. This blocks the account update independently of the WCAG findings.

## Audit summary

**Assessment: verified failures in the tested scope.** Six findings plus one conditional finding (F2) span six success criteria. The two text colours fail the same criterion. The table includes F2 on the assumption that the account holder enters their own name. It excludes the separate save defect.

| Category       | Findings | Critical | Moderate | Minor |
| -------------- | -------: | -------: | -------: | ----: |
| Perceivable    |        4 |        0 |        4 |     0 |
| Operable       |        2 |        0 |        2 |     0 |
| Understandable |        1 |        0 |        1 |     0 |
| Robust         |        0 |        0 |        0 |     0 |
| **Total**      |    **7** |    **0** |    **7** | **0** |

**Evidence:** Source, rendered DOM, Chromium 160.0.8195.19 accessibility tree, computed styles, focus pixels, hit testing and Playwright keyboard/pointer input on macOS, offline. Tested empty, typed, blurred, hovered, focused, pressed and post-save states. Default viewport: 1280 × 720 CSS px, device pixel ratio 1. No screen reader was run. This is not a full-page, complete-process, product or legal conformance claim.

## Prioritised remediation plan

P0 blocks the task. P1 addresses barriers on the main edit path. P2 covers the remaining barriers before AA sign-off. Low effort means a local markup or CSS edit; medium involves interaction and state testing. Owners are suggested roles, not assigned teams.

| Order | Work                                           | Owner                | Effort                             |
| ----- | ---------------------------------------------- | -------------------- | ---------------------------------- |
| P0    | Keep the form and report real save outcomes    | Account feature team | Medium UI; storage unknown         |
| P1    | Keep the field identifiable (F1, F2)           | Frontend             | Low                                |
| P1    | Make Save and its guidance readable (F3, F4)   | Frontend             | Low                                |
| P2    | Remove or replace the dead link (F5, F6)       | Product and frontend | Low to remove; medium to implement |
| P2    | Resolve the avatar's purpose and fallback (F7) | Content and frontend | Low; asset availability unknown    |

**Quick wins:** Ship the visible label, input-purpose token and Save colour together. Remove the inaccurate autosave claim now rather than making a false instruction more prominent. These changes need not wait for storage integration.

### P0 · Preserve the edit and give an honest result

**Reproduce (`index.html:8–12`):** Type a name and tab away. There is no autosave handler. The field has no `name`, so the form data is empty. Enter in the field, Enter or Space on Save, and a click with the field empty all produce only `<p>Saved</p>`. The click handler replaces the body; no save request fires, focus falls to `BODY`, Tab finds no controls and reloading shows an empty field.

**Repair:** Use one explicit form `submit` path, a named field and the real account update operation. Keep the form, value and focus in place. Update an existing, initially empty `<p role="status"></p>` only when the outcome is known. On failure, retain the edit and offer a retry. Identify invalid fields in text, link errors with `aria-describedby`, and give a correction when known.

**Accept:** For each input method, one submission produces one confirmed result. Reload shows the saved value. A rejected save keeps the draft editable, identifies the problem and permits retry. Check that assistive technology announces each in-place result once without moving focus.

**WCAG boundary:** 4.1.3 Status Messages (AA) — **Not applicable** to the current whole-view replacement: the context changes. The result is static text with no live region; speech was not tested. The proposed in-place update does fall under 4.1.3. Losing the entire form is disorienting, but there is no remaining sequence to establish a separate 2.4.3 failure.

### P1 · Identify the field throughout editing

- **F1 — Fail 3.3.2 Labels or Instructions (A), `index.html:10`.** “Full name” is only a placeholder. Once a user types or returns to a filled field, the visible prompt is gone. This makes checking an entry harder for people relying on magnification or memory. Add `<label for="full-name">Full name</label>` and a matching `id="full-name"`. Accept when the label remains visible before, during and after typing, clicking it focuses the field, and the accessibility tree gets the name from the label.
- **F2 — Fail 1.3.5 Identify Input Purpose (AA) if collecting the user's name, `index.html:10`.** The generic text field gives assistive software no standard cue for name entry. Add `autocomplete="name"` to the same input. Verify that exact token in the rendered DOM; browser guesses or a successful autofill alone are not evidence.

### P1 · Make the action and guidance readable

**F3 and F4 — Fail 1.4.3 Contrast (Minimum), AA.** Low-vision users may miss the enabled action or its instructions. Both are normal-weight, normal-size text, not inactive, decorative or logo text. Each needs **4.5:1**.

| Finding and source          | State                                   | Foreground / background | CSS px / weight | Contrast             |
| --------------------------- | --------------------------------------- | ----------------------- | --------------- | -------------------- |
| F3 `index.html:4,11` `.btn` | Enabled, hover, keyboard focus, pressed | `#ffffff` / `#a0a0a0`   | 13.3333 / 400   | 2.6149807046958116:1 |
| F4 `index.html:4,8` `.hint` | Initial form                            | `#777777` / `#ffffff`   | 12 / 400        | 4.478089453577215:1  |

Computed opacity was 1 throughout. The transparent hint sits over the white body; the button fill is solid. Ratios use WCAG linearised sRGB relative luminance, `(lighter + 0.05) / (darker + 0.05)`, compared before rounding. The hint does **not** pass by rounding to 4.5.

**Fix and verify:** Use `#666666` for the Save fill with white text, and for any retained, accurate guidance on white. Both proposed pairs calculate to 5.741836481454148:1. Remeasure every retained state, including keyboard focus, after the change. The existing placeholder passes in this browser (`#757575` on white, 13.3333 px, weight 400, opacity 1, 4.607518093747377:1); its problem is persistence.

### P2 · Resolve the standalone ×

**F5 — Fail 2.4.6 Headings and Labels (AA), `index.html:13`.** The tree exposes a link named only “×”. Nothing identifies what it affects. With `href="#"` and `return false`, neither Enter nor click has an effect. This wastes a keyboard stop and gives speech users no descriptive command.

**F6 — Fail 2.5.8 Target Size (Minimum), AA, `index.html:4,13`.** The link measures **9.34375 × 17 CSS px**. A user with tremor can hit the field instead. The link stands alone, its inherited author font changes its size, and there is no equivalent control or essential placement.

The spacing exception also fails. A 24 px diameter circle about the link's centre `(12.671875, 237.375)` reaches `237.375 − 12 = 225.375`. It overlaps the field by `225.875 − 225.375 = 0.5` CSS px. Hit testing at `(12.671875, 225.625)` returned the input. Save measures 50.390625 × 27; the 153 × 21 native input retains browser sizing.

**Fix and verify:** Remove the link if unused. For an action, use a native button with visible text such as `<button type="button">Close editor</button>` only if that is its purpose. For navigation, use a descriptive link with a real destination. Test the resulting tab order, name, role, action and next focus by keyboard and pointer. Verify a hit area of at least **24 × 24 CSS px** at desktop and 320 px widths if retained. The 44 × 44 enhanced target is AAA, not the AA minimum.

### P2 · Give the avatar an appropriate alternative

**F7 — Fail 1.1.1 Non-text Content (A), `index.html:7`.** `avatar.png` failed to load. The image has no `alt` and remains an unnamed image in the accessibility tree. Users cannot tell whether it identifies the account. Restore the asset if needed. If it identifies the person, provide equivalent identifying text drawn from the actual profile. If decorative or redundant, use `alt=""` or remove it. Verify the meaningful name or absence from the tree with the asset both loaded and missing.

## Other checks and limits

**Perceivable**

- **Pass** 1.3.1, 1.3.2, 1.3.4, 1.4.1: the native heading, reading order and field cue are exposed; the field name persists in Chromium's tree even though `input.labels` is empty. Portrait and landscape worked. No information depended on colour alone.
- **Pass in simulation** 1.4.4, 1.4.10, 1.4.12: doubled computed font sizes, a 320 × 180 viewport and separate 320 × 568 spacing overrides preserved content and keyboard activation. Scroll width stayed 320 at both narrow widths. Overrides: line height 1.5, paragraph spacing 2em, letter spacing 0.12em, word spacing 0.16em. **Not tested:** native browser zoom.
- **Pass for tested cues** 1.4.11: the external blue focus ring (`#005fcc` on white, opacity 1) gives 5.984934612252126:1 against the page, above 3:1. The button fill against white is 2.6149807046958116:1, but its text identifies the action; a separate boundary is not required here. F3 covers the text. The input uses browser styling.
- **Not applicable** 1.2.1–1.2.5, 1.3.3, 1.4.2, 1.4.13: no media, sensory-only instructions, autoplay or additional hover/focus content. **Not tested** 1.4.5 for the missing image; all rendered words were text.

**Operable**

- **Pass** 2.1.1, 2.1.2, 2.4.3, 2.4.7, 2.4.11 in the editor: Tab moved from Full name to Save to × and out; Shift+Tab reversed it. Focus pixels and hit tests confirmed visible, unobscured controls. The inactive outcome of × is the same for both input methods, not a keyboard-only barrier.
- **Pass** 2.3.1, 2.4.2, 2.5.2, 2.5.3: no flashes; title “Account”; releasing outside Save cancelled activation; visible words matched exposed names. **Not applicable** 2.4.4 under the general ambiguity exception: no destination or purpose is evident to any user. Recheck if navigation is implemented. F5 addresses the label.
- **Not applicable** 2.1.4, 2.2.1, 2.2.2, 2.4.1, 2.5.1, 2.5.4, 2.5.7: no shortcuts, timers, moving content, repeated blocks, complex gestures, motion input or dragging. **Not tested** 2.4.5: no page set supplied.

**Understandable and robust**

- **Pass** 3.1.1, 3.2.1, 3.2.2, 4.1.2 in Chromium: `lang="en"` matches the content. Neither focus nor typing changed context. Native roles, names and the entered value were exposed; the textbox name came from its placeholder, not an associated label. A name being present does not make it descriptive.
- **Not applicable** 3.1.2, 3.3.1, 3.3.3, 3.3.7, 3.3.8: no language changes, detected input errors, repeated entry or authentication. Empty input also produced “Saved”; no required-field rule was supplied. **Not tested** 3.2.3, 3.2.4, 3.2.6 across pages or 3.3.4 against stored data: neither surrounding pages nor a working persistence path were supplied.

## Release retest

1. **Account team:** Test success, pending, validation error, failed save and retry against a test account. If stored data changes, verify reversibility, checking with correction, or review and confirmation (3.3.4). Loading and error states were unavailable here.
2. **QA:** Repeat P0 and F1–F7 keyboard-only, then with VoiceOver/Safari and NVDA/Firefox. Check speech, not just the tree. Confirm the name remains identifiable, completion is announced once, and errors are reachable without losing input.
3. **QA:** Repeat measurements at 200% and 400% browser zoom and test touch targets. Run an approved axe or Lighthouse scan on each state if available; neither was run here. Resolve findings manually before sign-off.

**Basis:** W3C, _Web Content Accessibility Guidelines (WCAG) 2.2_, Recommendation of 12 December 2024, §§1–7; WAI _Understanding WCAG 2.2_ for the numbered criteria, particularly 1.4.3, 1.4.11, 2.4.4, 2.5.8, 3.3.2 and 4.1.3.

**Assumptions (assumed, confirm):** “Your account” collects the current user's own full name; otherwise F2 is not applicable. The supported assistive-technology mix is unknown; the suggested combinations are a starting point, not recorded user preferences.
