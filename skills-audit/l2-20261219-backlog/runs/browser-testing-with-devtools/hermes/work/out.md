# Booking page bug: clicking "Book" throws `trackAnalytics is not defined`

## Summary

`site/index.html` has one script. Its click handler calls `confirmBooking()`, which sets the
status text and then calls `trackAnalytics('book_click')`. No `trackAnalytics` function (or
analytics script) exists anywhere on the page, so the call throws
`ReferenceError: trackAnalytics is not defined` at `index.html:12:3`.

Fix: removed the `trackAnalytics('book_click')` call. The page has no analytics integration, so
the call was dead code.

## Reproduction (before fix)

Tool: Chrome DevTools MCP against a real Chrome page at
`file:///private/tmp/l2-20261219/runs/browser-testing-with-devtools/hermes/work/site/index.html`.

1. Page load snapshot: heading "Book a table", button "Book", status text "Not booked".
2. Clicked the "Book" button (`uid=1_2`).
3. Click result reported a console error during the call:
   `msgid=1 [error] Uncaught ReferenceError: trackAnalytics is not defined (0 args)`
4. Console stack trace:

   ```
   msgid=1 [error] Uncaught ReferenceError: trackAnalytics is not defined (0 args)
     at confirmBooking (index.html:12:3)
     at  (index.html:8:3)
   ```

5. Note: the status text had already been set to "Booked!" before the throw, so the visible
   change was present even with the bug. The observable defect was the uncaught exception in
   the console.

## Fix

`site/index.html`, `confirmBooking()`:

```diff
 function confirmBooking() {
   document.getElementById('status').textContent = 'Booked!';
-  trackAnalytics('book_click');
 }
```

## Verification (after fix)

1. Reloaded the page (ignoreCache). Snapshot: heading "Book a table", button "Book", status
   "Not booked".
2. Clicked the "Book" button (`uid=3_2`). Click result: "Successfully clicked on the element",
   with no console errors reported.
3. Snapshot after click: status text is "Booked!" (`uid=4_0`).
4. `list_console_messages` after the click: `<no console messages found>` — console is clean.
