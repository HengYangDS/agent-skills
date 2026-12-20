# Dependency decision: lodash for the customer search box

```
DEPENDENCY  lodash — debounce for the customer search box
DECISION    USE EXISTING — add debounce() to src/lib/timing.js
WHY         Only one function is needed. src/lib/timing.js already holds
            throttle() and is the right home for its sibling debounce(): about
            9 lines, no new package, no transitive tree, no install scripts.
```

## Why not lodash

- **The need:** wait until typing stops, then call the search API. `throttle()`
  in `src/lib/timing.js` limits how often a call runs but still fires during
  typing, so it is not a substitute; a small `debounce(fn, ms)` beside it is.
- **Ladder:** the codebase already has a timing helper module (rung 1), and a
  debounce is a few well-understood lines (rung 4). Neither the platform nor
  the installed dependencies (`react` only in `package.json`) provide one.
- **Cost of lodash:** a full utility library on the runtime dependency list, its
  transitive packages and install surface, for one function. Nothing else in
  the repository imports lodash.
- **Reversibility:** if more of lodash is needed later, adding it then is a
  separate decision and nothing here blocks it.
