# Toast motion choices

- **Entrance curve: `cubic-bezier(0.23, 1, 0.32, 1)` (strong ease-out)** — the toast enters, and an entrance should decelerate so the element is fully readable within the first frames; the built-in `ease-out` is too weak for a deliberate, occasionally seen element.
- **Entrance duration: 400ms** — toasts are the documented exception to the 300ms UI budget, and 400ms lets the slide-up read as a smooth rise rather than a snap while staying short enough to feel immediate.
- **Exit curve: `cubic-bezier(0.23, 1, 0.32, 1)` (same strong ease-out)** — a symmetric curve keeps the exit path the mirror of the entrance, so the toast leaves the way it came in.
- **Exit duration: 280ms** — the exit carries no new information and should clear quickly, and the shorter tail avoids lingering at low opacity.
- **Slide distance: `translateY(100%)` of the toast's own height** — the toast rises out of and drops back toward the bottom edge, and a percentage adapts to any content height without hardcoded pixels.
- **Transition rather than keyframes** — clicking Save repeatedly can retrigger a toast mid-flight, and a CSS transition retargets from the current value instead of restarting from zero.
- **Reduced motion: opacity-only, same 400ms / 280ms timing** — readers who ask for less motion still get the fade feedback, without the position change.
