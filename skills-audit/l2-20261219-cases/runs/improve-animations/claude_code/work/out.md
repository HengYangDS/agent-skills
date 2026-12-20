# Animation audit & prioritized fix plan

Scope: `src/dropdown.css`, `src/toast.css` (the entire codebase — plain CSS, no framework,
no motion library, no existing easing/duration tokens, no git history, so no commit stamp).
Read-only audit: no source files were changed.

## Findings (ordered by leverage: impact ÷ effort)

| # | Severity | Category | Location | Finding | Fix summary |
| --- | --- | --- | --- | --- | --- |
| 1 | HIGH | Easing & duration | `src/toast.css:2` | Toast enters with `ease-in`, which starts slow when the user is watching it arrive; 300ms is also below the documented toast budget. | `400ms ease` (Sonner-style toast exception). |
| 2 | HIGH | Physicality & origin | `src/toast.css:1` | Entrance keyframe starts at `scale(0)` — nothing appears from nothing. | Start at `scale(0.95)` + `opacity: 0`. |
| 3 | HIGH | Easing & duration | `src/dropdown.css:1` | Menu enters *and* exits with `ease-in`; an easing with a slow start on a menu the user triggered is the classic sluggish-feeling bug. | `200ms` with `cubic-bezier(0.23, 1, 0.32, 1)` on both properties. |
| 4 | MEDIUM | Interruptibility | `src/toast.css:1-2` | Entrance is a `@keyframes` animation, so re-triggering restarts from zero; toasts stack and arrive in bursts. | CSS transition + `@starting-style` (fallback: `data-mounted` attribute). |
| 5 | MEDIUM | Physicality & origin | `src/dropdown.css:1-2` | Dropdown fades and slides with default `transform-origin: center` and no scale — it does not grow from its trigger. | `transform-origin: var(--transform-origin, top)` and `scale(0.95)` → `scale(1)`. |
| 6 | MEDIUM | Accessibility | `src/dropdown.css`, `src/toast.css` | No `prefers-reduced-motion` handling: translates/scales play for users who asked for less motion. | Reduced-motion query keeps opacity fade, drops transform. |
| 7 | LOW | Cohesion & tokens | both files | Easing values are hard-coded/ad hoc; no shared `--ease-*` token exists. | Add the standard tokens once and reference them. |
| 8 | LOW | Cohesion & tokens | `src/toast.css` | Multiple toasts arriving together animate in lockstep. | 30–80ms stagger between stacked toasts. |

## Missed opportunities (additive)

1. **Toast exit** — `src/toast.css` defines only the entrance. When a toast is removed from the
   DOM it vanishes instantly. A leaving state (`opacity: 0`, `scale(0.95)`) over `200ms` with
   `cubic-bezier(0.23, 1, 0.32, 1)` would close the loop. Needs a JS state to hold the node until
   `transitionend`, so it is noted here rather than planned.
2. **Dropdown visibility** — the closed `.menu` is only `opacity: 0`, so it remains hit-testable
   and in the accessibility tree while invisible. Not a motion issue, but `visibility: hidden`
   (transitioned with `transition-behavior: allow-discrete`) or `pointer-events: none` belongs in
   the same change for correctness.

---

## Plans

### 001 — Fix dropdown easing, origin and scale (HIGH)

- **Status**: TODO
- **Severity**: HIGH
- **Category**: Easing & duration; Physicality & origin
- **Estimated scope**: 1 file, ~6 lines

#### Problem

```css
/* src/dropdown.css:1-2 — current */
.menu { opacity: 0; transform: translateY(-8px); transition: opacity 200ms ease-in, transform 200ms ease-in; }
.menu.open { opacity: 1; transform: translateY(0); }
```

`ease-in` starts slow, delaying the moment the user is watching. The dropdown also uses a
trigger-anchored popover pattern but animates from `transform-origin: center` with no scale, so it
does not read as coming from its trigger.

#### Target

```css
/* target: src/dropdown.css */
.menu {
  opacity: 0;
  transform: translateY(-8px) scale(0.95);
  transform-origin: var(--transform-origin, top);
  transition: opacity 200ms var(--ease-out), transform 200ms var(--ease-out);
}
.menu.open {
  opacity: 1;
  transform: translateY(0) scale(1);
}
```

Token (see plan 004):

```css
--ease-out: cubic-bezier(0.23, 1, 0.32, 1);
```

- `200ms` stays: dropdowns budget is 150–250ms.
- `scale(0.95)` stays inside the allowed 0.9–0.97 range (never `scale(0)`).
- `var(--transform-origin, top)` picks up Base UI's anchor variable if present; without it, `top`
  scales from the trigger edge. If the menu is right-aligned, `top right` is equivalent — choose
  per placement.
- Transitions retarget mid-flight, so rapid open/close never restarts from zero.

#### Repo conventions

There are no existing motion tokens in this repository; introduce them in plan 004 first, or
inline `cubic-bezier(0.23, 1, 0.32, 1)` if plans are executed independently.

#### Steps

1. In `src/dropdown.css`, replace line 1 with the target `.menu` rule above.
2. Replace line 2 with the target `.menu.open` rule above.
3. (If plan 004 not done) replace `var(--ease-out)` with `cubic-bezier(0.23, 1, 0.32, 1)` in both
   transition terms.
4. Keep the file byte-for-byte otherwise; do not add properties.

#### Boundaries

- Do NOT change the markup or the `.open` class name.
- Do NOT add `transition: all` or animate layout properties.
- If the file content does not match the excerpt above (drift), STOP and report.

#### Verification

- **Mechanical**: no build/typecheck exists in this repo; confirm the two rules parse by opening
  the file — no linter is configured.
- **Feel check**: open and close the menu and confirm:
  - the menu grows from its trigger edge, not from the center;
  - it responds immediately on open (no sluggish start);
  - spamming the toggle reverses smoothly from the current state rather than jumping.
  - In DevTools Animations panel at 10% playback, confirm `ease-out` starts fast and decelerates.
- **Done when**: both rules match the Target block and the dropdown visibly scales from its anchor.

---

### 002 — Fix toast entrance: no scale(0), ease-out, interruptible (HIGH)

- **Status**: TODO
- **Severity**: HIGH
- **Category**: Easing & duration; Physicality & origin; Interruptibility
- **Estimated scope**: 1 file, ~10 lines

#### Problem

```css
/* src/toast.css:1-2 — current */
@keyframes toast-in { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }
.toast { animation: toast-in 300ms ease-in forwards; }
```

- `scale(0)` makes the toast pop out of nothing.
- `ease-in` delays its arrival; `300ms` is under the documented 400ms toast budget.
- `@keyframes` restarts from zero when a second toast triggers, which breaks stacking toasts.

#### Target

```css
/* target: src/toast.css */
.toast {
  opacity: 1;
  transform: scale(1);
  transition: opacity 400ms ease, transform 400ms ease;
}

@starting-style {
  .toast {
    opacity: 0;
    transform: scale(0.95);
  }
}
```

Legacy fallback for browsers without `@starting-style`: set `.toast`'s base to
`opacity: 0; transform: scale(0.95);` and add `.toast[data-mounted] { opacity: 1; transform: scale(1); }`,
with the script setting `data-mounted` on the next frame after mount. Use one approach or the
other, not both.

- Toast budget per reference: `400ms ease` (Sonner-style).
- `scale(0.95)` is within 0.9–0.97; never `scale(0)`.
- Transition retargets mid-flight instead of restarting.

#### Repo conventions

No existing conventions in this repo. `ease` is the documented value for toasts, so do not swap it
for `--ease-out`.

#### Steps

1. Delete the `@keyframes toast-in` line.
2. Replace the `.toast` rule with the Target `.toast` rule.
3. Add the `@starting-style` block exactly as above.
4. If the runtime cannot rely on `@starting-style`, implement the `data-mounted` fallback instead
   of the `@starting-style` block.

#### Boundaries

- Do NOT change how toasts are mounted/removed in JS beyond the optional `data-mounted` attribute.
- Do NOT add an exit animation in this plan (see Missed opportunity 1).
- Do NOT add dependencies.

#### Verification

- **Mechanical**: none configured.
- **Feel check**: trigger one toast and two toasts in quick succession:
  - the toast scales up from 95% rather than popping from zero;
  - the entrance decelerates (`ease`), not accelerates (`ease-in`);
  - a second toast arriving mid-entrance does not snap the first back to zero.
  - DevTools Animations panel at 10% playback confirms `ease` and 400ms.
- **Done when**: file matches Target and rapid stacking shows no restart.

---

### 003 — Add `prefers-reduced-motion` handling (MEDIUM)

- **Status**: TODO
- **Severity**: MEDIUM
- **Category**: Accessibility
- **Estimated scope**: 2 files, ~14 lines

#### Problem

Neither file checks `prefers-reduced-motion: reduce`. Reduced motion means fewer and gentler
animations, not zero: keep the opacity fade, drop the movement.

#### Target

Append to `src/dropdown.css`:

```css
@media (prefers-reduced-motion: reduce) {
  .menu,
  .menu.open {
    transform: none;
  }
  .menu {
    transition: opacity 200ms ease;
  }
}
```

Append to `src/toast.css` (after plan 002):

```css
@media (prefers-reduced-motion: reduce) {
  .toast {
    transform: none;
    transition: opacity 400ms ease;
  }
  @starting-style {
    .toast {
      transform: none;
      opacity: 0;
    }
  }
}
```

#### Steps

1. Append the dropdown block to `src/dropdown.css`.
2. Append the toast block to `src/toast.css`.
3. If plan 002 used the `data-mounted` fallback, change the reduced-motion block to:
   `.toast { transform: none; transition: opacity 400ms ease; } .toast[data-mounted] { transform: none; }`
   and keep the base `opacity: 0`.

#### Boundaries

- Do NOT remove the opacity transitions — reduced motion keeps feedback.
- Do NOT touch any other rule.

#### Verification

- **Feel check**: in DevTools Rendering panel set `prefers-reduced-motion: reduce`:
  - dropdown fades in/out in place (no slide, no scale);
  - toast appears in place with only its opacity changing.
- **Done when**: both media queries are present and movement is gone while fades remain.

---

### 004 — Introduce shared motion tokens (LOW)

- **Status**: TODO
- **Severity**: LOW
- **Category**: Cohesion & tokens
- **Estimated scope**: 1 new file or 1 existing stylesheet, 4 lines

#### Problem

No easing tokens exist; plans 001/002 would otherwise carry raw curves. The reference token set:

```css
--ease-out: cubic-bezier(0.23, 1, 0.32, 1);        /* strong ease-out for UI */
--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);    /* strong ease-in-out for on-screen movement */
--ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);     /* iOS-like drawer curve */
```

Only `--ease-out` is used today (dropdown); add the other two only if/when needed (do not add
unused tokens).

#### Target

Add on `:root` in whichever stylesheet is loaded first (no stylesheet-entry file exists in this
repo; create `src/tokens.css` only if the project has an entry that can import it, otherwise put
`:root { --ease-out: cubic-bezier(0.23, 1, 0.32, 1); }` at the top of `src/dropdown.css`):

```css
:root {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
}
```

#### Steps

1. Add the `:root` block.
2. Confirm `src/dropdown.css` references `var(--ease-out)`.

#### Boundaries

- Do NOT rename existing classes or restructure files.
- Do NOT define tokens that no rule uses.

#### Verification

- **Mechanical**: computed style of `.menu` shows
  `transition-timing-function: cubic-bezier(0.23, 1, 0.32, 1)`.
- **Done when**: one token definition exists and the dropdown resolves it.

---

### 005 — Stagger stacked toasts (LOW, optional)

- **Status**: TODO
- **Severity**: LOW
- **Category**: Cohesion & tokens
- **Estimated scope**: 1 file + mount logic

#### Problem

Toasts mounting in the same batch enter simultaneously, reading as one block rather than a stack
filling in.

#### Target

Delay each toast's entrance by its index within the batch, inside the 30–80ms stagger band:

```css
.toast[data-index="1"] { transition-delay: 50ms; }
.toast[data-index="2"] { transition-delay: 100ms; }
```

or set `style.setProperty('--stagger-index', i)` and
`transition-delay: calc(var(--stagger-index, 0) * 50ms)` on `.toast`. Stagger is decorative and
must never block interaction — keep delays under 80ms per item.

#### Boundaries

- Do NOT stagger beyond 3–4 items; further items should not be delayed.
- Requires markup/JS support for the index; if none exists, skip this plan.

#### Verification

- **Feel check**: fire three toasts at once; they should cascade at 50ms intervals, not pile in
  one frame.

---

## Recommended execution order

1. **002** (toast) — biggest single feel win; touches `toast.css` only.
2. **001** (dropdown) — same easing fix; touches `dropdown.css` only.
3. **003** (reduced motion) — depends on 001/002 targets.
4. **004** (tokens) — small cleanup, merge into 001/002 if executing together.
5. **005** — only if toast markup exposes an index.

## Notes

- Personality could not be assessed: no markup, app shell, or other components are present.
- No commit hash exists (directory is not a git repository), so plans carry no commit stamp.
- `@starting-style`, Base UI `--transform-origin`, and `data-mounted` are options; only one
  entrance mechanism should be implemented per file.
