# timing-kit

[`throttle(fn, ms)`](src/timing.js#L1) returns a function that runs `fn` at most once every `ms` milliseconds. It drops calls that arrive too soon without scheduling them for later.

## Install

Run this command in your npm project. Replace `../timing-kit` with the path to the directory that contains the library's [`package.json`](package.json).

```sh
npm install ../timing-kit
```

## Usage

In a JavaScript ES module, create one wrapper and reuse it for each progress update:

```js
import { throttle } from "timing-kit/src/timing.js";

const report = throttle((percent) => console.log(`${percent}%`), 1000);
report(10);
report(20);
```

If the calls are less than a second apart, the example prints only `10%`.

## API: `throttle(fn, ms)`

Each wrapper tracks its own interval. Neither parameter has a default.

| Parameter | Type     | Usage                                                        |
| --------- | -------- | ------------------------------------------------------------ |
| `fn`      | Function | Receives the arguments you pass to the wrapper.              |
| `ms`      | Number   | Sets the minimum time in milliseconds between calls to `fn`. |

The interval starts when `fn` begins to run. The wrapper returns the result of `fn` for that call. A skipped call returns `undefined` without restarting the interval.
