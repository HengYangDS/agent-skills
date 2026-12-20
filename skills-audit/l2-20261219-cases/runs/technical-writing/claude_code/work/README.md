# timing-kit

`timing-kit` exports one function, `throttle(fn, ms)`. It returns a wrapper that calls `fn` at most once per `ms` milliseconds. Calls made during the wait are dropped and never replayed later.

The package is an ES module (`"type": "module"`) with no dependencies.

## Install

Install from this directory:

```sh
npm install /path/to/timing-kit
```

The npm registry has a different package named `timing-kit` (version 0.0.1). `npm install timing-kit` installs that package, not this one.

The package declares no `main` or `exports` field, so import the module by its file path. A bare `import ... from "timing-kit"` fails to resolve:

```js
import { throttle } from "timing-kit/src/timing.js";
```

## Usage

```js
import { throttle } from "timing-kit/src/timing.js";

const save = throttle((value) => {
  console.log("saved", value);
  return value;
}, 500);

save("a"); // runs fn, logs "saved a", returns "a"
save("b"); // dropped, returns undefined
setTimeout(() => save("c"), 600); // runs fn, logs "saved c"
```

## API

### `throttle(fn, ms)`

Creates a throttled wrapper around `fn`.

Parameters:

| Name | Type     | Description                                                     |
| ---- | -------- | --------------------------------------------------------------- |
| `fn` | function | The function to call. The wrapper forwards its arguments to it. |
| `ms` | number   | Minimum milliseconds between two runs of `fn`.                  |

Returns a wrapper function `(...args)`. On each call, the wrapper reads `Date.now()`. When at least `ms` milliseconds have passed since the previous run, it records the current time, calls `fn(...args)` and returns that call's result. The first call measures from time 0, so it runs whenever `ms` is not larger than the current epoch time in milliseconds. During the wait, the wrapper does nothing and returns `undefined`.

Behavior:

- Dropped calls are not queued or replayed.
- Each wrapper keeps its own timestamp. Wrappers created by separate `throttle` calls are independent.
- The wrapper is an arrow function, so the call site's `this` is not passed to `fn`.
- The wrapper records the timestamp before calling `fn`. If `fn` throws, the next run still waits `ms` milliseconds.
- A value of `ms` at or below 0 lets every call run.
- Time is measured with `Date.now()`, the wall clock. If the system clock moves backward, calls stay suppressed until the clock passes the recorded timestamp plus `ms`.
- `throttle` does not validate its arguments. If `fn` is not a function, the first call that reaches `fn` throws a `TypeError`.
