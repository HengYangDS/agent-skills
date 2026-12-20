# Motion review: Tasks

## 1. Opportunities

**Give the save confirmation a brief entrance. Keep the tasks still.** The menu earns a transition only if it opens next to its button.

| #   | Location                                          | Today                                                                                                                                           | Purpose                                                                                                  | Frequency                                                   | Suggested motion                                                                                                                                                                                                                                                                                                 |
| --- | ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | `index.html:6` → `index.html:7` (Save → Saved)    | The first click switches the fixed toast from `display: none` to `block`. The message appears in the bottom-right corner, away from the button. | **Feedback** — draw the eye to the confirmation without moving the list.                                 | Occasional reveal; once per page load today.                | On reveal, animate `transform: translateY(12px) → translateY(0)` and `opacity: 0 → 1` together over **200ms** with `var(--ease-out)`, no delay. Keep the 16px bottom and right insets. **Reduced motion:** opacity only, `0.6 → 1` over **125ms** with `var(--ease-out)`.                                        |
| 2   | `index.html:8` → `index.html:9` (Menu → Settings) | The click clears `hidden`. The panel's `top: 40px` is unrelated to the button, so it can appear detached.                                       | **Spatial consistency** — show which button owns Settings while keeping the link immediately actionable. | Occasional pointer or touch open; once per page load today. | **Only when anchored** 4px below the button, left edges aligned: set `transform-origin: top left`; animate `transform: scale(0.97) → scale(1)` and `opacity: 0 → 1` together over **150ms** with `var(--ease-out)`, no delay. **Reduced motion:** opacity only, `0.7 → 1` over **125ms** with `var(--ease-out)`. |

`index.html:2` defines no motion tokens. For both recipes, `--ease-out` means `cubic-bezier(0.23, 1, 0.32, 1)`. Use the first frame only when going from hidden to visible (`@starting-style`). Show the element and enable interaction immediately. Keyboard activation and focus changes are instant, including in reduced-motion mode.

**State comes first.** Save only reveals text; it does not persist anything. Neither handler hides its target, so a second click produces no new reveal. Do not replay the entrance on an already visible element or infer a dismissal timer. If dismissal is added, the toast can retrace its entrance (`translateY(0) → translateY(12px)`, `opacity: 1 → 0`, **160ms** with `var(--ease-out)`; reduced motion: opacity only, `1 → 0` over **125ms** with the same curve). Close the menu instantly.

## 2. Rejected candidates

- `index.html:5` — Stagger “Write report” and “Send invoice.” **Function:** both tasks are present at load. Delaying the second line slows scanning and implies an order of arrival that does not exist.
- `index.html:8` — Fly the menu from the button to its current position. **Purpose:** a long flight cannot fix a detached destination. Keep the current reveal instant unless the panel is anchored.
- `index.html:6`, `index.html:8` — Add press scaling to both buttons. **Frequency:** these are repeatable controls. The native buttons retain browser feedback; no observed gap justifies a second movement on every press. A press effect would not confirm another save.
- `index.html:9` — Slide Settings on hover or animate keyboard focus. **Frequency and function:** focus must be immediate, and the only link should stay where the pointer is aimed.
- `index.html:4` — Fade in the Tasks heading. **Purpose:** the heading marks the page, not a change of state. It should be readable on the first frame.

The markup has no insertion or removal flow, expandable sections, destructive actions, gestures, onboarding or empty state. A routine save is not a celebration.

## 3. Verdict

This view is close to right without motion. Start with **Saved**: it is the only result that appears away from the user's action and for which motion helps at the current position. Fix menu placement before considering its entrance. This is a source review, not a browser test; the sandbox blocked Chromium, so frequency estimates and perceived timing still need a hands-on check. For an implementation plan: `improve-animations plan Save confirmation entrance`.
