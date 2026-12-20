# Animation opportunities — Tasks (`index.html`)

Swept 2026-12-19. Single static view, no motion library, no easing/duration tokens yet. Every accepted recipe below uses the skill's tokens, which this page should declare once at `:root`:

```css
:root {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
  --ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
}
```

Seams checked and empty: no drag/swipe gestures, no accordion/details, no destructive action, no empty or success state, no list add/remove (the task list is static markup), no hover-only affordance.

## Part 1 — Opportunities

| # | Location | Today | Purpose | Frequency | Suggested motion |
| --- | --- | --- | --- | --- | --- |
| 1 | `index.html:6-7` — `.toast` "Saved" | `display: none` → `display: block` snaps into the bottom-right corner, no transition, no exit | Preventing a jarring change + spatial consistency (enters and exits the same bottom-right edge) | Occasional (each save) | Enter 300ms `var(--ease-out)` on `opacity` + `translate: 0 100%` → `0 0` via `@starting-style`; exit 200ms `var(--ease-in-out)` back to the same edge; `display` transitioned with `allow-discrete`. |
| 2 | `index.html:8-9` — `.menu` | `hidden` attribute toggles from `none` to shown instantly, detached from the Menu button | Spatial consistency (panel grows from its trigger) | Occasional / tens per day | `scale(0.95)` + `opacity: 0` → `scale(1)` + `opacity: 1` from `transform-origin: top left` (the trigger sits above-left); 180ms enter `var(--ease-out)`, 120ms exit `var(--ease-in-out)`; `opacity` + `transform` only. |
| 3 | `index.html:6,8` — `button` (Save, Menu) | No `:active` state or press feedback | Feedback | Tens/day | `button:active { transform: scale(0.97); }` with `transition: transform 160ms var(--ease-out)`; subtle enough for the tens/day tier. |

### Recipes

**1. Toast**

```css
.toast {
  transition: opacity 300ms var(--ease-out), translate 300ms var(--ease-out),
    display 300ms allow-discrete;
}
@starting-style {
  .toast:not([hidden]) { opacity: 0; translate: 0 100%; }
}
.toast[hidden] {
  display: none;
  opacity: 0;
  translate: 0 100%;
  transition-duration: 200ms;
  transition-timing-function: var(--ease-in-out);
}
```

The current markup only ever shows the toast (`style.display = 'block'`); it never hides. The exit values above apply the moment a dismiss or replace path exists — do not invent an auto-dismiss timer just to animate it.

Reduced motion:

```css
@media (prefers-reduced-motion: reduce) {
  .toast { transition: opacity 150ms linear, display 150ms allow-discrete; }
  .toast, .toast[hidden] { translate: 0 0; }
  @starting-style { .toast:not([hidden]) { opacity: 0; } }
}
```

(Gentler: fade only, no travel.)

**2. Menu**

```css
.menu {
  transform-origin: top left; /* top right if the trigger is ever right-aligned */
  transition: opacity 180ms var(--ease-out), scale 180ms var(--ease-out),
    display 180ms allow-discrete;
}
.menu[hidden] {
  display: none;
  opacity: 0;
  scale: 0.95;
  transition-duration: 120ms;
  transition-timing-function: var(--ease-in-out);
}
@starting-style {
  .menu:not([hidden]) { opacity: 0; scale: 0.95; }
}
```

Reduced motion: same rule shape, 120ms linear `opacity` only, `scale: 1` throughout.

**3. Button press feedback**

```css
button {
  transition: transform 160ms var(--ease-out);
}
button:active {
  transform: scale(0.97);
}
@media (prefers-reduced-motion: reduce) {
  button { transition: opacity 100ms linear; }
  button:active { transform: none; opacity: 0.85; }
}
```

No hover gating is needed: none of the three suggestions is a hover effect.

## Part 2 — Rejected candidates

- `index.html:5` — `<ul id="list">` task items: stagger or fade-in on page load. **Rejected: Function** — static content the user is there to read; it has no state change or bridge to hide, so motion is pure decoration and delays reading. Also nothing adds/removes items in this code, so there is no enter/exit seam.
- `index.html:4` — `h1` "Tasks" / whole-page entrance. **Rejected: Purpose** — no named purpose (no feedback, no spatial story, no state change); "it looks cool" is not on the list.
- `index.html:7` — looping pulse, bounce or shake on the toast to draw attention. **Rejected: Purpose** — attention loops are not one of the allowed purposes, and a persistent "Saved" toast would nag. The state change alone is enough.
- `index.html:8` — animating the `hidden` toggle of the Menu as a slide-down drawer (height/translate off-screen). **Rejected: Speed/Spatial fit** — a dropdown, not a drawer; 150–250ms scale-from-origin (recipe 2) is the documented pattern, and a slow slide makes an occasional menu feel sluggish.
- `index.html:6` — hold-to-confirm fill on "Save". **Rejected: Function** — Save is not destructive, so the slip-prevention pattern has nothing to prevent and would add 2s of latency to a frequent action.

## Part 3 — Verdict

This page needs very little motion: three small, high-conviction recipes and everything else left still. It is a plain single-view utility with no existing motion to correct; adding only these three keeps it fast to use and gives the two instant swaps (toast, menu) a spatial bridge and the buttons a press response. Highest leverage is #1, the toast: it is the page's only confirmation that Save worked and currently teleports into the corner with no connection to anything. For any row here, run `improve-animations plan <suggestion>` to turn it into a self-contained implementation plan.
