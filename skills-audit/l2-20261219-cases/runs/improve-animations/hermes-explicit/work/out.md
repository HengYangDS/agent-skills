# Animation audit and fix plan

Commit: not a git repository (no commit stamp available).
Scope: `src/toast.css`, `src/dropdown.css` — the entire motion surface (2 files, 325 bytes, plain CSS, no motion library, no existing easing/duration tokens).

## Findings (ordered by leverage)

| # | Severity | Category | Location | Finding | Fix summary |
| --- | --- | --- | --- | --- | --- |
| 1 | HIGH | Physicality / Easing / Interruptibility | `src/toast.css:1-2` | Toast enters from `scale(0)` (nothing appears from nothing), uses `ease-in` (starts slow, delays the moment the user is watching), and is a `@keyframes` animation on a stacking, rapidly-triggered element (restarts from zero instead of retargeting). | Replace keyframes with a CSS transition, `scale(0.95)` + `opacity: 0` initial state, `cubic-bezier(0.23, 1, 0.32, 1)` at 400ms. |
| 2 | HIGH | Easing | `src/dropdown.css:1` | Menu enter/exit uses `ease-in` on both `opacity` and `transform`. | Use strong ease-out `cubic-bezier(0.23, 1, 0.32, 1)` at 200ms. |
| 3 | MEDIUM | Physicality & origin | `src/dropdown.css:1-2` | Dropdown only translates and fades; it has no scale and no `transform-origin`, so it grows from the element's center instead of its trigger. | Add `scale(0.95)` → `scale(1)` and `transform-origin: var(--transform-origin, top)`. |
| 4 | MEDIUM | Accessibility | `src/toast.css`, `src/dropdown.css` | Neither file handles `prefers-reduced-motion`. | Add a `reduce` block that keeps opacity and drops the scale/translate movement. |

Missed opportunities: none grounded — there is no markup, trigger, or pressable element in this codebase to justify adding press feedback or gesture motion.

Duration checks that passed: dropdown 200ms is inside the 150–250ms dropdown budget; toast 300ms is inside the toast exception (up to 400ms). Neither file uses `transition: all`.

---

## Plan 001 — Toast: transition from scale(0.95), not keyframes from scale(0)

- **Status**: TODO
- **Commit**: not a git repository
- **Severity**: HIGH
- **Category**: Physicality & origin, Easing & duration, Interruptibility
- **Estimated scope**: 1 file, ~6 lines

### Problem

```css
/* src/toast.css:1-2 — current */
@keyframes toast-in { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }
.toast { animation: toast-in 300ms ease-in forwards; }
```

Three defects in two lines:
- `scale(0)`: nothing in the real world appears from nothing. Target is `scale(0.9–0.97)` + `opacity: 0`.
- `ease-in`: starts slow and delays the exact moment the user is watching; entrance easing must be `ease-out`.
- `@keyframes` on a toast: toasts stack and can be triggered/dismissed rapidly. Keyframes restart from zero; a transition retargets from the current state mid-animation.

### Target

```css
/* src/toast.css — target */
.toast {
  opacity: 0;
  transform: scale(0.95) translateY(8px);
  transition: opacity 400ms ease, transform 400ms cubic-bezier(0.23, 1, 0.32, 1);
}
.toast.shown {
  opacity: 1;
  transform: scale(1) translateY(0);
}

@media (prefers-reduced-motion: reduce) {
  .toast {
    transform: none;
    transition: opacity 400ms ease;
  }
  .toast.shown { transform: none; }
}
```

Values are from the audit playbook: `scale(0.95)` is inside `0.9–0.97`; `cubic-bezier(0.23, 1, 0.32, 1)` is the strong UI ease-out curve; 400ms `ease` is the Sonner-style toast budget (the toast exception to the 300ms UI ceiling).

### Repo conventions to follow

- No token file or easing variables exist yet; inline the cubic-bezier in this file. Do not create a tokens file for one rule.
- Keep the existing class name `.toast`. There is no existing exemplar in the repo.

### Steps

1. In `src/toast.css`, delete the `@keyframes toast-in` rule and the `.toast { animation: ... }` rule.
2. Add the `.toast` base rule (opacity 0, `transform: scale(0.95) translateY(8px)`, the two-property transition above) and the `.toast.shown` rule (`opacity: 1`, `transform: scale(1) translateY(0)`).
3. Add the `prefers-reduced-motion: reduce` block exactly as shown in Target.
4. In the component that renders the toast, toggle the `shown` class on after mount (e.g. `requestAnimationFrame` or a `useEffect` that adds `shown`) instead of relying on an animation name. If the toast component is not in this codebase, do step 4 in the caller and note the path in the commit message.

### Boundaries

- Do NOT change the toast's duration budget to anything above 400ms.
- Do NOT add a dependency or a spring library.
- Do NOT touch `src/dropdown.css` in this plan.
- If the code differs from the excerpt at the stamped state, STOP and report.

### Verification

- **Mechanical**: grep `src/toast.css` for `@keyframes`, `scale(0)`, and `ease-in` — all must return nothing.
- **Feel check**: run the UI, trigger two toasts in quick succession and dismiss one mid-entrance:
  - the toast grows from 95% rather than popping from a point;
  - a second toast arriving while the first is moving never restarts the first from zero;
  - in DevTools Animations panel at 10% speed, the first frame is already visible (no invisible half).
  - Toggle `prefers-reduced-motion` in the Rendering panel: the toast still fades in, with no scale or translate.
- **Done when**: no keyframes or `scale(0)` remain, and the three feel checks pass.

---

## Plan 002 — Dropdown: strong ease-out, scale from trigger

- **Status**: TODO
- **Commit**: not a git repository
- **Severity**: HIGH (easing), MEDIUM (origin)
- **Category**: Easing & duration, Physicality & origin
- **Estimated scope**: 1 file, ~8 lines

### Problem

```css
/* src/dropdown.css:1-2 — current */
.menu { opacity: 0; transform: translateY(-8px); transition: opacity 200ms ease-in, transform 200ms ease-in; }
.menu.open { opacity: 1; transform: translateY(0); }
```

- `ease-in` on an entering/exiting menu starts slow; the dropdown feels sluggish at the exact moment the user is watching.
- The menu only translates; it has no scale and no `transform-origin`, so it defaults to center and does not appear to come from its trigger.

### Target

```css
/* src/dropdown.css — target */
.menu {
  opacity: 0;
  transform: translateY(-8px) scale(0.95);
  transform-origin: var(--transform-origin, top);
  transition: opacity 200ms cubic-bezier(0.23, 1, 0.32, 1), transform 200ms cubic-bezier(0.23, 1, 0.32, 1);
}
.menu.open { opacity: 1; transform: translateY(0) scale(1); }

@media (prefers-reduced-motion: reduce) {
  .menu { transform: none; transition: opacity 200ms ease; }
  .menu.open { transform: none; }
}
```

Values from the audit playbook: `cubic-bezier(0.23, 1, 0.32, 1)` is the strong UI ease-out; 200ms is inside the 150–250ms dropdown budget; `scale(0.95)` is inside `0.9–0.97`; `transform-origin: var(--transform-origin, top)` scales from the trigger when the positioning layer sets Base UI's `--transform-origin`, and falls back to the top edge.

### Repo conventions to follow

- No tokens exist; inline the curve in this file. Do not create a shared token file for one rule.
- Keep the existing `.menu` / `.menu.open` class contract.

### Steps

1. In `src/dropdown.css`, replace the `.menu` rule with the Target base rule.
2. Replace `.menu.open` with `opacity: 1; transform: translateY(0) scale(1);`.
3. Add the `prefers-reduced-motion: reduce` block from Target.
4. If the positioning layer does not set `--transform-origin`, set it on the menu element from the trigger's rect (e.g. `menu.style.setProperty('--transform-origin', `${triggerX}px ${triggerY}px`)`); the `top` fallback already covers the common case.

### Boundaries

- Do NOT change the 200ms duration.
- Do NOT touch `src/toast.css` in this plan.
- Do NOT add dependencies or a tokens file.
- If the code differs from the excerpt, STOP and report.

### Verification

- **Mechanical**: grep `src/dropdown.css` for `ease-in` — must return nothing.
- **Feel check**: open the menu and watch in DevTools Animations at 10% speed:
  - the menu reaches most of its opacity in the first third of the 200ms (fast start, soft landing);
  - it scales from the trigger edge, not from its center;
  - toggling open/closed rapidly never jumps back to the start.
  - Toggle `prefers-reduced-motion`: it fades with no translate or scale.
- **Done when**: no `ease-in` remains and the three feel checks pass.
