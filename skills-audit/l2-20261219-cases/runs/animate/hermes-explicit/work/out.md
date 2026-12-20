# Toast motion choices

## Gate

- Frequency: occasional (a toast per save), so standard animation is allowed.
- Purpose: feedback — confirming the save was heard.

## Choices

- Entrance curve `ease` — a toast arrives on its own; the gentle symmetric curve matches the recipe's unhurried, composed feel rather than the snappy `--ease-out` used for UI the user is driving.
- Entrance duration 400ms — toasts are a documented exception to the 300ms UI budget; a slower slide reads as calm confirmation instead of a twitch.
- Exit curve `cubic-bezier(0.23, 1, 0.32, 1)` (`--ease-out`) — the user is done reading, so the exit should leave at once and decelerate softly; never `ease-in`.
- Exit duration 200ms — exits are snappier than entrances so a dismissed toast never lingers in the way.
- Hold 3000ms — the requested display time before the exit starts.
- Properties `transform` + `opacity` only — compositor-only, no layout or paint; `translateY(100%)` slides the toast out of its own height.
- Transitions, not keyframes — re-clicking during the hold retargets from the current state and the 3s timer restarts instead of snapping from zero.
- Exit path mirrors the entrance — leaves out the bottom, the way it came in.
- Reduced motion — same timings, opacity only, no slide.
