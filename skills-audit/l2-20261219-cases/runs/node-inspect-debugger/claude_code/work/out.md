# Debugging `bug.js`

## What the debugger showed

Ran `bug.js` under the Node inspector (`--inspect-brk=0`, CDP), with a breakpoint at `bug.js:6` (`s += xs[i];`). On each hit, `i`, `xs[i]`, and `s` were evaluated in the top call frame:

| Hit | `i` | `xs[i]`       | `s` |
| --- | --- | ------------- | --- |
| 1   | 0   | `1`           | 0   |
| 2   | 1   | `2`           | 1   |
| 3   | 2   | `3`           | 3   |
| 4   | 3   | `undefined`   | 6   |

On the fourth hit the loop entered with `i = 3` for a three-element array: the condition `i <= xs.length` allowed one extra iteration, so `xs[3]` was `undefined`. Adding `undefined` to `s` produced `NaN`, which is what the script printed (`NaN`).

## Fix

Changed the loop condition in `bug.js` from `i <= xs.length` to `i < xs.length`:

```js
for (let i = 0; i < xs.length; i++) {
```

## Verification

- `node bug.js` now prints `6`.
- `total([])` returns `0` and `total([5])` returns `5`.
