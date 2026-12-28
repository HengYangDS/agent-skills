# Bottom sheet review

Keep the two existing stops and the 60% height. The main issue in `sheet.css` is
`transition: transform 0.3s ease`. Every drag update would start another ease
toward the finger. CSS can draw the sheet at a supplied offset. It cannot
sample a flick, choose a destination from velocity or carry that velocity
through an interruption. Use one position writer for both drag and release.

## Replacement CSS

Use a dedicated `.sheet__handle` above a scrollable `.sheet__body`, both direct
children of `.sheet`. Include `viewport-fit=cover` in the existing viewport
meta tag for edge-to-edge layout. Keep zoom enabled.

```css
.sheet {
  position: fixed;
  inset: auto 0 0;
  height: 60vh;
  height: 60dvh;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  isolation: isolate;
  color: #17171a;
  transform: translateY(var(--y, 0px));
  transition: none;
}

.sheet.closed {
  transform: translateY(100%);
  visibility: hidden;
  pointer-events: none;
}

/* Extend the material below the viewport during upward overpull. */
.sheet::before {
  content: "";
  position: absolute;
  inset: 0 0 -64px;
  z-index: -1;
  border-radius: 24px 24px 0 0;
  background: #fafafa;
  box-shadow: 0 -6px 28px rgb(0 0 0 / 14%);
}

@supports (backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px)) {
  .sheet::before {
    background: rgb(250 250 252 / 80%);
    -webkit-backdrop-filter: blur(24px) saturate(160%);
    backdrop-filter: blur(24px) saturate(160%);
  }
}

.sheet__handle {
  flex: 0 0 44px;
  display: grid;
  place-items: center;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}

.sheet__handle::before {
  content: "";
  width: 36px;
  height: 5px;
  border-radius: 999px;
  background: rgb(0 0 0 / 36%);
}

.sheet__body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior-y: contain;
  padding: 0 1rem 1rem;
  padding-left: calc(1rem + env(safe-area-inset-left, 0px));
  padding-right: calc(1rem + env(safe-area-inset-right, 0px));
  padding-bottom: calc(1rem + env(safe-area-inset-bottom, 0px));
}

@media (prefers-reduced-motion: reduce) {
  .sheet { animation: none; transition: none; }
}

@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  .sheet::before {
    background: #fafafa;
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
  }
}

@media (prefers-contrast: more) {
  .sheet::before { border: 1px solid currentColor; }
  .sheet__handle::before { background: currentColor; }
}
```

## Gesture companion

Run once after mounting the sheet. Start with `.sheet.closed` or `.sheet.open`.
Wire the app's open and close buttons to `settle(false)` and `settle(true)`
respectively. Keep an accessible close button independent of dragging. For a
modal, the host dialog also owns focus containment, Escape and focus return.

```js
const sheet = document.querySelector(".sheet");
const handle = sheet.querySelector(".sheet__handle");
const reduce = matchMedia("(prefers-reduced-motion: reduce)");
let closed = sheet.classList.contains("closed");
let y = closed ? sheet.offsetHeight : 0;
let v = 0, frame = 0, pointer = null, grab, samples;

function paint() {
  const edge = Math.max(0, Math.min(sheet.offsetHeight, y));
  const d = y - edge;
  const stretch = reduce.matches ? 0 : 0.55 * d * 64 / (64 + 0.55 * Math.abs(d));
  sheet.style.setProperty("--y", (edge + stretch) + "px");
}

function settle(toClosed) {
  cancelAnimationFrame(frame);
  pointer = null;
  closed = toClosed;
  sheet.classList.remove("closed");
  sheet.classList.add("open");
  paint();
  let last = performance.now();
  const w = 2 * Math.PI / 0.3;
  const damping = Math.abs(v) > 50 ? 0.8 : 1;

  function tick(now) {
    const target = closed ? sheet.offsetHeight : 0;
    let dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    while (dt > 0) {
      const step = Math.min(dt, 1 / 120);
      v += (w * w * (target - y) - 2 * damping * w * v) * step;
      y += v * step;
      dt -= step;
    }
    if (reduce.matches || (Math.abs(y - target) < 0.5 && Math.abs(v) < 5)) {
      y = target;
      v = frame = 0;
      sheet.classList.toggle("open", !closed);
      sheet.classList.toggle("closed", closed);
      sheet.style.removeProperty("--y");
      return;
    }
    paint();
    frame = requestAnimationFrame(tick);
  }
  tick(last);
}

handle.onpointerdown = e => {
  if (!e.isPrimary || e.button !== 0 || pointer !== null) return;
  handle.setPointerCapture(e.pointerId);
  cancelAnimationFrame(frame);
  frame = 0;
  pointer = e.pointerId;
  grab = e.clientY - y;
  samples = [e];
};

function move(e) {
  if (e.pointerId !== pointer) return;
  y = e.clientY - grab;
  samples.push(e);
  while (samples.length > 1 && e.timeStamp - samples[0].timeStamp > 80)
    samples.shift();
  const first = samples[0];
  const ms = e.timeStamp - first.timeStamp;
  if (ms >= 8) v = 1000 * (e.clientY - first.clientY) / ms;
  else if (samples.length === 1) v = 0;
  paint();
}

handle.onpointermove = move;
handle.onpointerup = e => {
  if (e.pointerId !== pointer) return;
  move(e);
  const rate = 0.995;
  const projected = y + (v / 1000) * rate / (1 - rate);
  settle(projected >= sheet.offsetHeight / 2);
};
handle.onpointercancel = handle.onlostpointercapture = e => {
  if (e.pointerId !== pointer) return;
  v = 0;
  settle(closed);
};
reduce.addEventListener("change", () => {
  if (pointer !== null) paint();
  else if (frame) settle(closed);
});
new ResizeObserver(() => {
  if (pointer === null && !frame) y = closed ? sheet.offsetHeight : 0;
}).observe(sheet);
```

## Why these changes matter

- **Re-grab without a jump.** Capture keeps events coming outside the handle.
  The spring and finger share the same live coordinate. Pressing stops the
  frame loop immediately and preserves the grab offset. The closed class
  takes effect only after settling, so a closing sheet can still be caught.
- **Flick or pull.** Recent samples estimate velocity in px/s. Projecting
  roughly 200 ms ahead lets a quick flick dismiss where a slow pull returns.
  The spring inherits that velocity. A 0.3 s response sets stiffness, with
  damping ratio 0.8 for momentum and 1 for a quiet settle. These are tuning
  choices, not a fixed completion time.
- **Soft limits.** Inside the stops, movement is one-to-one. Beyond either
  stop, the signed excess meets progressively stronger resistance, approaching
  64 px. The extra material covers the bottom gap without stretching text.
  Scroll containment alone cannot provide this resistance.
- **Legibility and fit.** The light tint and blur separate the panel from
  moving content. Solid paint covers unsupported blur and accessibility
  preferences. Dynamic viewport height follows browser chrome. Inset padding
  keeps the last control clear of the home indicator and landscape cutouts.
- **Reduced motion.** The media query suppresses CSS motion. The same preference
  in JavaScript clamps direct dragging and snaps immediately on release or
  programmatic changes, including when enabled mid-spring.

Check on iPhone by reversing a closing flick, pulling past both stops, scrolling
to the last control in landscape, and enabling Reduce Motion during a settle.

References: [Apple, Designing Fluid Interfaces](https://developer.apple.com/videos/play/wwdc2018/803/),
[MDN, Pointer Events](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events),
[WebKit, Designing Websites for iPhone X](https://webkit.org/blog/7929/designing-websites-for-iphone-x/).
