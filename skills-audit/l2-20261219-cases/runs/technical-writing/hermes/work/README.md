# timing-kit

`throttle(fn, ms)` returns a wrapper that runs `fn` at most once per `ms` milliseconds. Calls that arrive before the window has passed are dropped: `fn` is not called for them and the wrapper returns `undefined`. When a window has passed, the next call runs `fn` immediately and returns its result.

## Install

The package is named `timing-kit` and is ESM-only (`"type": "module"` in `package.json`). It has no dependencies and no build step.

```
npm install timing-kit
```

If the package is not published to your registry, install it from a local checkout instead:

```
npm install /path/to/timing-kit
```

## Usage

```js
import { throttle } from "timing-kit";

const onScroll = throttle((y) => console.log(y), 100);

onScroll(10); // runs fn
onScroll(20); // within 100 ms of the last run: dropped, fn not called
// after 100 ms
onScroll(30); // runs fn
```

## API

### `throttle(fn, ms)`

Returns a new function that forwards its arguments to `fn`.

- `fn`: the function to call.
- `ms`: minimum number of milliseconds between two calls to `fn`.

Behavior:

- The first call always runs `fn`; the internal timestamp starts at 0.
- A call runs `fn` only if at least `ms` milliseconds have passed since the last call that ran. Otherwise the call is dropped.
- The wrapper returns whatever `fn` returns on a call that runs, and `undefined` on a dropped call.
- There is no trailing call: a dropped call is not replayed later.
- The wrapper has no `cancel` or flush method.
- `fn` is called with the wrapper's arguments and without a `this` receiver.
- With `ms` of 0, every call runs `fn`.
