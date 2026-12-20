# Toast motion choices

- **Enter duration: 220ms** — long enough to see the slide, short enough that the toast is readable before attention drifts.
- **Enter curve: `cubic-bezier(0.22, 1, 0.36, 1)` (ease-out-quint)** — starts fast and decelerates into place, so the toast reads as arriving rather than drifting.
- **Exit duration: 180ms** — exits are quicker than entrances because the user already has the message and wants it gone.
- **Exit curve: `cubic-bezier(0.4, 0, 1, 1)` (ease-in)** — accelerates away, so dismissal feels light instead of lingering at the edge.
- **Slide distance: 16px** — enough to register as motion from the bottom edge without travelling across the screen.
- **Hold: 3000ms from click** — the requested pause before the slide-out begins.
- **Reduced motion: 120ms linear opacity only** — honours `prefers-reduced-motion` by keeping the fade and dropping the slide.
