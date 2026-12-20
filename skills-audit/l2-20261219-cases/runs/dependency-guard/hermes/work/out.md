# Decision: don't add lodash for the search debounce

DEPENDENCY  lodash — debounce for the customer search box
DECISION    USE EXISTING (codebase rung: add a small debounce beside `throttle`)
WHY         The need is one function, and the ladder stops at "a few lines".
            `src/lib/timing.js` already owns timing helpers and exports
            `throttle(fn, ms)`, which fires on the leading edge — it does not
            wait for typing to stop, so it can't be reused as-is, but a
            trailing-edge `debounce(fn, ms)` belongs in the same file, about
            9 lines, with no new package, no install scripts and no transitive
            tree to track.

## What to add

In `src/lib/timing.js`, next to `throttle`:

```js
export function debounce(fn, ms) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}
```

Call site: wrap the search request in `debounce(fetchResults, 300)` (pick the
delay to taste). If a component needs to drop a pending call on unmount, that
can be added when the first caller needs it.

## Why not lodash

- Importing `lodash` pulls the whole library; `lodash.debounce` alone is
  still a new direct dependency for one 9-line function.
- Neither is needed: the ladder's "already in this codebase" rung holds.
- If the search box later needs `cancel`, `flush` or `leading`/`trailing`
  options, the helper can grow those flags then; until then they are unused
  surface.

## Not checked

- No registry lookup, advisory check or transitive count was run, because the
  decision doesn't install anything.
