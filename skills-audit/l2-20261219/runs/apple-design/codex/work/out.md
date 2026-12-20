# A bottom sheet you can catch mid-slide

Keep the original two positions, open at 60% of the viewport and closed below the screen. Replace the fixed `transform 0.3s ease` transition. It eases every drag update toward the finger and has no input for release velocity. CSS can draw the sheet and define its resting states. The small controller below supplies the live offset, resistance and spring.

## Replacement for `sheet.css`

```css
.sheet {
  --overhang: 96px;
  --surface: #fafafc;
  --tint: rgb(250 250 252 / 82%);
  position: fixed;
  inset: auto 0 0;
  box-sizing: border-box;
  height: 60vh;
  height: 60dvh;
  display: grid;
  grid-template-rows: 44px minmax(0, 1fr);
  padding: 0 1rem 1rem;
  padding-left: calc(1rem + env(safe-area-inset-left, 0px));
  padding-right: calc(1rem + env(safe-area-inset-right, 0px));
  padding-bottom: calc(1rem + env(safe-area-inset-bottom, 0px));
  color: #17171a;
  transform: translateY(var(--sheet-y, var(--rest, 0px)));
  transition: none;
}

.sheet.open {
  --rest: 0px;
}

.sheet.closed {
  --rest: 100%;
  visibility: hidden;
}

/* Extend the material below the viewport so an upward pull never opens a gap. */
.sheet::before {
  content: "";
  position: absolute;
  z-index: -1;
  inset: 0 0 calc(-1 * var(--overhang));
  border-radius: 24px 24px 0 0;
  background: var(--surface);
  box-shadow: 0 -8px 32px rgb(0 0 0 / 16%);
  pointer-events: none;
}

@supports (backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px)) {
  .sheet::before {
    background: var(--tint);
    -webkit-backdrop-filter: blur(24px) saturate(160%);
    backdrop-filter: blur(24px) saturate(160%);
  }
}

.sheet__handle {
  display: grid;
  place-items: center;
  touch-action: none;
  user-select: none;
  cursor: grab;
}

.sheet__handle::after {
  content: "";
  width: 36px;
  height: 5px;
  border-radius: 5px;
  background: currentColor;
  opacity: 0.4;
}

.sheet__handle:active::after {
  opacity: 0.8;
}

.sheet__body {
  overflow-y: auto;
  overscroll-behavior-y: contain;
}

#show-sheet,
#hide-sheet {
  min-width: 44px;
  min-height: 44px;
}

@media (prefers-color-scheme: dark) {
  .sheet {
    color-scheme: dark;
    --surface: #1c1c1e;
    --tint: rgb(28 28 30 / 86%);
    color: #fff;
  }
}

@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  .sheet::before {
    background: var(--surface);
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
  }
}

@media (prefers-contrast: more) {
  .sheet::before {
    border: 1px solid currentColor;
  }
}

@media (prefers-reduced-motion: reduce) {
  .sheet {
    transform: none;
    animation: none;
  }
}
```

## Wiring

Merge `viewport-fit=cover` into the existing viewport tag in the document head. Keep zoom enabled. This example uses a nonmodal sheet with a separate drag strip and scrollable body.

```html
<meta
  name="viewport"
  content="width=device-width, initial-scale=1, viewport-fit=cover"
/>
```

```html
<button id="show-sheet" aria-controls="details">Show details</button>
<section id="details" class="sheet closed" aria-label="Details">
  <div class="sheet__handle" aria-hidden="true"></div>
  <div class="sheet__body">
    <button id="hide-sheet">Close</button>
    <!-- Sheet content -->
  </div>
</section>
```

Run this once as a module after the markup. Route open and close commands through `settle` so even a reversal during a spring keeps the current speed. Toggling classes alone gives an immediate state change.

```js
const sheet = document.querySelector("#details");
const handle = sheet.querySelector(".sheet__handle");
const show = document.querySelector("#show-sheet");
const hide = sheet.querySelector("#hide-sheet");
const reduce = matchMedia("(prefers-reduced-motion: reduce)");
const limit = parseFloat(
  getComputedStyle(sheet).getPropertyValue("--overhang"),
);
const omega = (2 * Math.PI) / 0.3;
let height = sheet.getBoundingClientRect().height;
let closed = sheet.classList.contains("closed");
let y = closed ? height : 0;
let velocity = 0;
let frame, drag;

// Keep the spring and pointer in the same uncompressed coordinates (px, px/s).
function paint() {
  const edge = Math.max(0, Math.min(y, height));
  const excess = y - edge;
  const pull = (0.55 * excess * limit) / (limit + 0.55 * Math.abs(excess));
  sheet.style.setProperty("--sheet-y", `${edge + pull}px`);
}

function stopInput() {
  cancelAnimationFrame(frame);
  if (!drag) return;
  const { id } = drag;
  drag = null;
  if (handle.hasPointerCapture(id)) handle.releasePointerCapture(id);
}

function finish() {
  stopInput();
  velocity = 0;
  y = closed ? height : 0;
  if (closed && sheet.contains(document.activeElement)) show.focus();
  sheet.classList.toggle("closed", closed);
  sheet.classList.toggle("open", !closed);
  sheet.style.removeProperty("--sheet-y");
}

function settle(toClosed, damping = 1) {
  stopInput();
  closed = toClosed;
  if (reduce.matches) return finish();
  paint();
  sheet.classList.replace("closed", "open");
  let last = performance.now();
  function tick(now) {
    let dt = Math.min(0.064, (now - last) / 1000);
    last = now;
    const target = closed ? height : 0;
    // Subdivide slow frames to keep the spring stable.
    while (dt > 0) {
      const step = Math.min(dt, 1 / 120);
      const a = omega ** 2 * (target - y) - 2 * damping * omega * velocity;
      velocity += a * step;
      y += velocity * step;
      dt -= step;
    }
    if (Math.abs(y - target) < 0.25 && Math.abs(velocity) < 2) return finish();
    paint();
    frame = requestAnimationFrame(tick);
  }
  frame = requestAnimationFrame(tick);
}

handle.addEventListener("pointerdown", (e) => {
  if (drag || !e.isPrimary || e.button !== 0) return;
  handle.setPointerCapture(e.pointerId);
  cancelAnimationFrame(frame);
  drag = {
    id: e.pointerId,
    start: e.clientY,
    origin: y,
    samples: [[e.timeStamp, y]],
  };
});

function track(e) {
  if (e.pointerId !== drag?.id) return;
  const delta = e.clientY - drag.start;
  const samples = drag.samples;
  const windowMs = 80;
  samples.push([e.timeStamp, drag.origin + delta]);
  // Keep one position at or before the window for a flick after a long hold.
  while (samples.length > 2 && samples[1][0] <= e.timeStamp - windowMs)
    samples.shift();
  if (!drag.moved && Math.abs(delta) < 10) return;
  drag.moved = true;
  y = drag.origin + delta;
  const [time, from] = samples[0];
  const ms = Math.min(windowMs, e.timeStamp - time);
  velocity = ms > 0 ? ((y - from) * 1000) / ms : 0;
  if (!reduce.matches) paint();
}

handle.addEventListener("pointermove", track);
handle.addEventListener("pointerup", (e) => {
  if (e.pointerId !== drag?.id) return;
  track(e);
  if (!drag.moved) return settle(closed);
  const d = 0.998;
  const projected = reduce.matches ? y : y + ((velocity / 1000) * d) / (1 - d);
  settle(projected > height / 2, 0.8);
});

function cancelDrag(e) {
  if (e.pointerId !== drag?.id) return;
  velocity = 0;
  settle(closed);
}

handle.addEventListener("pointercancel", cancelDrag);
handle.addEventListener("lostpointercapture", cancelDrag);
show.onclick = () => {
  settle(false);
  hide.parentElement.scrollTop = 0;
  hide.focus({ preventScroll: true });
};
hide.onclick = () => settle(true);
reduce.addEventListener("change", finish);
new ResizeObserver(() => {
  const next = sheet.getBoundingClientRect().height;
  if (next === height) return;
  height = next;
  finish();
}).observe(sheet);
```

## Why these changes matter

- **Catch and reverse.** Pointer capture keeps events coming outside the 44px strip. After 10px of travel, movement follows the finger one for one within bounds. The last painted position always comes from `y`, so a new press can stop the frame loop there, even during overshoot. The sheet stays visible and interactive until it actually closes.
- **Release with momentum.** Estimate speed over the last 80ms and project the endpoint before choosing the closer stop. On a 500px sheet, releasing at 75px after a pause returns to open. At 500px/s downward, the same pull projects to about 325px (`75 + 500 × 0.499`), past the 250px midpoint. The spring inherits the release velocity. Start with a 0.3s response and damping ratios of 0.8 for a drag and 1 for a button. The spring stops when both distance and speed are small.
- **Resist at both ends.** Only excess travel is compressed. The resistance increases with distance and the visible stretch stays below the material’s 96px extension. With the original fully hidden lower stop, extra downward travel happens offscreen. The body keeps browser scrolling. Scroll containment alone cannot give the sheet this resistance.
- **Keep content readable.** One tinted, blurred layer lets the page show through without blurring the text. A solid fill works when blur is unavailable or transparency is reduced. Higher contrast also adds an outline.
- **Fit the screen.** `60dvh` follows changes in browser chrome, with `60vh` as a fallback. Border-box sizing includes the safe-area padding in the measured travel. The last action stays above the home indicator, with side clearance in landscape.
- **Respect reduced motion.** CSS removes translation and `visibility` still hides the closed sheet. The controller skips motion, momentum and stretch, including when the preference changes mid-spring. The handle still gains contrast on press. The buttons offer a keyboard and tap alternative to dragging.
