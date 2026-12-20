# Booking page: 'Book' button error

## Finding

`confirmBooking()` in `site/index.html` calls `trackAnalytics('book_click')`, but the page never defines or loads
`trackAnalytics`. Each click therefore throws an uncaught `ReferenceError` from the click handler.

One detail differs from the report: the status text is set on the line before the failing call, so in the browser
"Booked!" did appear on the first click even before the fix. What the click actually broke was the analytics call
and everything after it in the handler, and it left an uncaught error in the console.

## Fix

`site/index.html`, in `confirmBooking()`:

```js
// No analytics script is loaded on this page; a missing tracker must not break booking.
if (typeof trackAnalytics === 'function') trackAnalytics('book_click');
```

Booking no longer depends on an analytics script being present. When a real tracker is added to the page, it will be
called as before.

## Browser evidence

The page was served from `site/` on `http://127.0.0.1:8765/` (one-off Python static server, stopped afterwards) and
driven in the Claude Browser pane (Chromium).

Before the fix (`/index.html`):

- On load: button "Book", status "Not booked".
- After clicking "Book", the console showed:

  ```
  [error] Uncaught ReferenceError: trackAnalytics is not defined
      at confirmBooking (http://127.0.0.1:8765/index.html:12:3)
      at HTMLButtonElement.<anonymous> (http://127.0.0.1:8765/index.html:8:3)
  ```

- Status read "Booked!" (set before the throw).

After the fix (reloaded as `/index.html?v=2`):

- A read-only check that the loaded script contains the guard `typeof trackAnalytics === 'function'` returned `true`.
- On load: status "Not booked".
- After clicking "Book": status "Booked!" (accessibility tree and screenshot).
- No new console errors. The only console entry was the earlier `ReferenceError`, which the console tool labelled
  "from an earlier page load".

## Not checked

- Whether a real analytics script is meant to be on this page. If it is, it is missing, and the guard hides that
  absence rather than restoring tracking.
- Browsers other than the one in the Browser pane.
