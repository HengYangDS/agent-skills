| Before | After | Why |
| --- | --- | --- |
| `motion.css:1` — `.menu` uses `transition: all` | Remove the container transition. On a control that moves, name only `transform`. | `all` also picks up unrelated changes, including the sizing and spacing on hover. |
| `motion.css:1` — `1.2s` for both hover and return | Make hover feedback immediate. If motion is essential, keep it under 300ms. | At 1,200ms, the menu can still be moving after the pointer has moved on. |
| `motion.css:1` — `ease-in` | For retained press motion, use `cubic-bezier(0.23, 1, 0.32, 1)` (strong ease-out). | The slow start delays the first visible response to input. |
| `motion.css:2` — `.menu:hover` sets `margin-top: 40px` and `width: 120%` | Keep the menu and its hit area fixed. Use a color cue; if a lift is necessary, apply `translateY()` to an inner visual only. | Both properties affect layout and can displace nearby content. An interpolated change requires layout each frame; an auto width can jump instead. Moving the target can also break hover. |
| `motion.css:2` — unguarded `:hover` | Scope hover styles to `@media (hover: hover) and (pointer: fine)`. | Touch taps can otherwise leave hover feedback stuck on. |
| `motion.css:1`–`2` — hover only; no press state in this file | If the menu has a pressable trigger, give that control `transition: transform 100ms cubic-bezier(0.23, 1, 0.32, 1)` at rest. On pointer press (`:active`), set `transform: scale(0.97)` and `transition-duration: 160ms`. | A press should acknowledge contact, not resize the menu. The shorter release retargets smoothly even on a quick tap. Keep keyboard feedback immediate. |
| `motion.css:3` — `.modal` runs `bounce 3s infinite` | Remove the loop. If opening needs a cue, transition once over 200ms on the open-state change, then stay still. | A repeating three-second cycle distracts from reading. The keyframes move one way and reset rather than bouncing back. |
| `motion.css:4` — `bounce` animates `top` from `0` to `10px` | Delete the unused keyframes with the loop. For a justified entrance, use `transform: scale(0.95)` to `scale(1)` with opacity and the strong ease-out above. | `top` has no effect on a statically positioned modal. Where it does move the box, it can require layout on every frame. |
| `motion.css:1`–`4` — no `prefers-reduced-motion` handling | Under `@media (prefers-reduced-motion: reduce)`, omit movement and scaling, including pressed-state transforms. Retain color feedback and an optional opacity-only modal fade. | Shortening a transition alone still moves the target. Users need the state cue without the displacement. |

## Verdict

**Feel-breaking regressions.** The menu moves away from the pointer just as the user tries to interact with it (`motion.css:1`–`2`). Keep the target stationary.

**Missed simplifications.** Remove the modal loop rather than optimizing an idle animation that communicates no state change (`motion.css:3`).

**Performance.** Keep geometry out of motion (`motion.css:2`, `motion.css:4`). This is a static review: the starting width, modal positioning and actual frame cost depend on the page.

**Interruptibility & timing.** Keep CSS transitions for rapid press and release. The markup is unavailable, so the press recommendation applies only to an actual control, not necessarily `.menu` (`motion.css:1`).

**Accessibility.** Check that tapping leaves no hover state and that reduced motion preserves visible feedback without moving either component (`motion.css:1`–`4`).

**Block** — the slow hover, layout-changing motion and unbounded modal animation need correction regardless of whether `.menu` is itself pressable.
