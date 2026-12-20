**Decision: USE EXISTING — skip `lodash` for customer search.**

Add a small trailing `debounce` helper beside `throttle` in `src/lib/timing.js`. The existing `throttle` can send a request while the user is still typing and skip the final query.

Reset a browser timer on each input with `clearTimeout` and `setTimeout`. Once the delay has elapsed since the last keystroke, call the API once with the latest query. This covers the only feature we need without adding a dependency to maintain.
