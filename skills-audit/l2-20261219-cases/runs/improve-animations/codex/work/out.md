# Animation audit and prioritized fix plan

**2026-12-19 · Static review · All fixes TODO.** The supplied snapshot contains two plain CSS files, each two lines long. There is no Git revision, application entry point, markup, script, shared token sheet or test runner. The excerpts below identify the audited version. If they differ at implementation time, recheck the affected plan first.

## Findings in execution order

| # | Severity | Category | Location | Finding | Fix summary |
| --- | --- | --- | --- | --- | --- |
| 1 | HIGH | Easing and frequency | `src/dropdown.css:1` | Both opening and closing start slowly. The duration is already appropriate; the curve delays feedback on a repeatable action. | Keep 200ms and the 8px travel. Use strong ease-out for both properties. |
| 2 | HIGH | Physicality, timing and interruption | `src/toast.css:1–2` | The entire message grows from a point. The 300ms ease-in compounds the delay, and restarting the keyframes replays that tiny first frame. | Start at 95% size, fade in over 200ms and use an entry transition for newly inserted toasts. |
| 3 | MEDIUM | Accessibility | `src/dropdown.css:1–2`, `src/toast.css:1–2` | Neither stylesheet adapts translation or scaling to reduced motion. | Keep a 200ms opacity cue with no spatial movement. Ship with 1 and 2. |

**Why this order:** Assume repeated menu toggles and occasional notifications, not measured usage. The menu fix is one declaration and needs no lifecycle change. The toast has the larger visual defect but needs a mounting check. Apply the reduced-motion rules last so they override both final implementations.

**First 50ms of an uninterrupted entrance:** Solving the CSS Bézier curve for elapsed time gives the following values. These are calculated style values, not captured frames or latency measurements.

| Surface | Current | Proposed |
| --- | --- | --- |
| Menu | 9.3% opacity, −7.25px offset | 77.5% opacity, −1.80px offset |
| Toast | 4.4% opacity, 4.4% of full width and height | 77.5% opacity, 98.9% of full width and height |

Calculation: evaluate `ease-in` = `cubic-bezier(0.42, 0, 1, 1)` at `50/200` for the menu and `50/300` for the toast. Evaluate `cubic-bezier(0.23, 1, 0.32, 1)` at `50/200` for both targets. For progress `p`, opacity is `p`, offset is `−8 × (1 − p)` px and proposed scale is `0.95 + 0.05 × p`.

**Keep:** Both effects indicate state using only opacity and transform. Neither animates layout or uses `transition: all`. The menu already reverses via transitions. Translation alone needs no trigger-specific transform origin. There is no evidence of dropped frames, a keyboard-only shortcut or a particular popup placement. Use restrained feedback for these utility controls. If a common stylesheet is confirmed in the host, define `--ease-out: cubic-bezier(0.23, 1, 0.32, 1)` there once; neither component should depend on loading the other.

**Missed opportunities:** None supported by this snapshot. There is no dismissal, stacking or other state change to assess beyond the two effects shown.

## 1. Make the menu respond immediately

**HIGH · TODO · One declaration in `src/dropdown.css:1`.** Current rules:

```css
.menu { opacity: 0; transform: translateY(-8px); transition: opacity 200ms ease-in, transform 200ms ease-in; }
.menu.open { opacity: 1; transform: translateY(0); }
```

1. Replace only the `transition` on `.menu` with the declaration below. Keep it on the base selector so both directions can retarget mid-flight.
2. Preserve both endpoints, `.open` and the existing zero delay. Do not add scale, keyframes or a wait before the menu accepts input.

```css
transition: opacity 200ms cubic-bezier(0.23, 1, 0.32, 1),
            transform 200ms cubic-bezier(0.23, 1, 0.32, 1);
```

**Verify:** Toggle `.open` on the same mounted menu. At normal speed, the first visible change should follow the toggle promptly. At 10% playback, reverse at 80ms of animation time and reopen before closing finishes. The menu should change direction from its current position and opacity without jumping to either endpoint. Full opens settle at `1 / 0px`; full closes at `0 / −8px`. Check keyboard focus and selection without waiting for the transition.

## 2. Bring the toast in near its final size

**HIGH · TODO · Two rules in `src/toast.css:1–2`.** Current rules:

```css
@keyframes toast-in { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }
.toast { animation: toast-in 300ms ease-in forwards; }
```

1. Check the host first: does each toast enter as a newly rendered element, and does anything depend on `toast-in` or `animationend`? The supplied CSS cannot answer this. If a visible node is reused or an event controls removal, retain the event contract and confirm the lifecycle before replacing the animation.
2. For new elements without event dependencies, replace both rules with the target below. Follow the explicit property list in `src/dropdown.css:1`. Put the visible resting state first and the starting style second. A browser that ignores the starting style should show the message immediately.

```css
.toast {
  opacity: 1;
  transform: scale(1);
  transition: opacity 200ms cubic-bezier(0.23, 1, 0.32, 1),
              transform 200ms cubic-bezier(0.23, 1, 0.32, 1);
}

@starting-style {
  .toast { opacity: 0; transform: scale(0.95); }
}
```

3. Keep notification lifetime, placement and dismissal unchanged. An entry transition can retarget on the same element; it cannot preserve progress across a remount. Do not invent an exit state or a queue.

**Verify:** Insert a toast, then a second 80ms later. At 10% playback, each starts at `0.95 / 0` (scale / opacity) and reaches `1 / 1` in 200ms. The first message must not shrink or fade again when the second arrives. At normal speed, check readability, early dismissal and automatic expiry against the host's existing behavior.

## 3. Respect reduced motion without losing feedback

**MEDIUM · TODO · One final media block per stylesheet.** The current movement comes from `transform: translateY(-8px)` in `src/dropdown.css:1` and `transform: scale(0)` in `src/toast.css:1`. This step assumes the toast now uses a transition; a normal transform declaration alone would not override its original keyframes.

1. Append this block after `.menu.open` in `src/dropdown.css`. Match both selectors to cover the more specific open state.

```css
@media (prefers-reduced-motion: reduce) {
  .menu, .menu.open { transform: none; transition: opacity 200ms ease; }
}
```

2. Append this block **after** `@starting-style` in `src/toast.css` so it wins for both the starting and resting transforms. Keep the opacity endpoints intact.

```css
@media (prefers-reduced-motion: reduce) {
  .toast { transform: none; transition: opacity 200ms ease; }
}
```

**Verify:** In DevTools, emulate `prefers-reduced-motion: reduce`, then toggle the menu and insert a fresh toast. Scrub at 10% playback: computed `transform` stays `none` throughout, the menu fades both ways and the toast fades to full opacity. Switch back to `no-preference` and repeat: the 8px translation and 0.95-to-1 scale return. Keep the override local to these components.

## Acceptance checks for the implementer

Run `rg -n 'transition:|transform:|opacity:|@starting-style|prefers-reduced-motion' src/dropdown.css src/toast.css`. Compare the property lists, endpoints and rule order to the targets above. In the host, confirm computed durations of `0.2s` and delays of `0s` for full transitions, then run the interaction checks at normal speed and 10% playback. Static matches alone do not establish timing, focus, dismissal or perceived smoothness.

Reference points: W3C *CSS Easing Functions Level 1*, “Cubic Bézier Easing Functions”; *CSS Transitions Level 2*, §3.3, “Defining before-change style: the @starting-style rule”. The proposed durations, curve and scale are design choices, not CSS requirements.
