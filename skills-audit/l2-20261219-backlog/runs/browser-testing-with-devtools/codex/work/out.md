# Booking button: browser findings

I reproduced the JavaScript error, but not the missing confirmation. The original page displayed `Booked!` before the error occurred. The fixed page displays the same confirmation without throwing.

## Cause and fix

In [site/index.html](site/index.html), `confirmBooking()` sets `#status` to `Booked!` on line 11, then called `trackAnalytics('book_click')` unconditionally on line 12. The page supplies no tracker. I guarded the call with `typeof trackAnalytics === 'function'` so the event still fires when a tracker is available.

## Browser evidence

I opened the local file in a fresh headless Chromium 160.0.8195.19 session for each run. Playwright clicked the visible **Book** button by role and name. Times are local to Shanghai on December 19, 2026.

| Run | Before click | After click | Browser diagnostics |
| --- | --- | --- | --- |
| Original, 19:25 | `Not booked` | [Booked!](before-fix.png) | 1 uncaught exception |
| Fixed, 19:26 | [Not booked](initial.png) | [Booked!](after-fix.png) | 0 uncaught exceptions, 0 console errors or warnings |

Original exception (local paths shortened):

```text
Uncaught ReferenceError: trackAnalytics is not defined
    at confirmBooking (site/index.html:12:3)
    at HTMLButtonElement.<anonymous> (site/index.html:8:3)
```

Both runs reported `typeof trackAnalytics` as `undefined`. After the fix, the browser check asserted that `#status` was visible and read exactly `Booked!` after the click. The two post-click screenshots were byte-for-byte identical. Only the local HTML file was requested; this verifies the page confirmation, not a server-side reservation or analytics delivery.
