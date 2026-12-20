# Animation opportunities — index.html

Read: `index.html` (10 lines, no motion tokens, no JS beyond two inline `onclick` handlers). There is no existing easing scale to extend, so the recipes use the standard tokens: `--ease-out: cubic-bezier(0.23, 1, 0.32, 1)`, `--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1)`.

## Part 1 — Opportunities

| # | Location | Today | Purpose | Frequency | Suggested motion |
| --- | --- | --- | --- | --- | --- |
| 1 | `.toast`, line 7 (triggered at line 6) | `display:none` → `block`; appears fully opaque in the corner, and never leaves | Preventing a jarring change + spatial consistency | Occasional (after Save) | Enter: `@starting-style { opacity: 0; transform: translateY(16px) scale(0.97); }` → `opacity: 1; transform: none; transition: opacity 250ms var(--ease-out), transform 250ms var(--ease-out)`. Exit to the same bottom edge: `opacity: 0; transform: translateY(16px); transition: opacity 200ms var(--ease-in-out), transform 200ms var(--ease-in-out)`. No bounce. Reduced motion: opacity-only fade, 150ms. |
| 2 | `.menu`, line 9 (opened at line 8) | `hidden` attribute removed → menu appears instantly with no tie to its trigger | Spatial consistency | Occasional (Menu click) | Drop `hidden` (it cannot transition) and toggle a class. Enter: `@starting-style { opacity: 0; transform: scale(0.95) translateY(-4px); }` → settled, `transform-origin: top left` (the menu sits 40px below the Menu button), `transition: opacity 150ms var(--ease-out), transform 150ms var(--ease-out)`. Exit: `opacity: 0; transition: opacity 100ms ease-in` — no scale on exit. Reduced motion: 150ms fade only. |
| 3 | `button` (Save, line 6; Menu, line 8) | No `:active` feedback; the click gives no tactile response | Feedback | Occasional–tens/day | `button:active { transform: scale(0.97); }`, `button { transition: transform 160ms var(--ease-out); }`. Nothing on hover beyond the cursor; no lift, no shadow. Reduced motion: keep the scale (it is feedback, not motion decoration) but drop the transition duration to 0ms, or omit the scale entirely. |

## Part 2 — Rejected candidates

- Task list `li` items (line 5) — staggered entrance on page load. **Rejected: frequency + function.** A static page the user reads; animating content they are trying to read is decoration and it would replay on every visit.
- `<h1>Tasks</h1>` (line 4) — fade/slide in. **Rejected: purpose.** No state change, no spatial story, pure decoration.
- Toast — attention pulse or shake on "Saved". **Rejected: purpose.** The toast already appears; a looping pulse adds nothing and becomes annoying if the toast stays open.
- Toast exit bounce / spring. **Rejected: speed + function.** A confirmation is not a celebration; bouncy exits slow dismissal for no information gain.
- Menu link `Settings` (line 9) — animated underline on hover. **Rejected: frequency.** Hover states are seen tens of times a day; a single-item menu does not need motion on top of the browser's cursor change.
- Menu open with a height/accordion animation. **Rejected: speed.** The menu is one fixed-height item; scale+fade from the trigger is enough and stays inside the 150–250ms popover budget.

## Part 3 — Verdict

This is a small, functional page that needs very little motion: three subtle, standard moves (toast enter/exit, menu enter from its trigger, button press scale) and nothing else. The single highest-leverage change is the toast (row 1): today the confirmation pops in from nowhere and never leaves, so a short enter from the bottom edge plus an exit to the same edge is the one place motion carries real meaning. To turn any row into an implementation plan, hand it to `improve-animations plan <suggestion>`.
