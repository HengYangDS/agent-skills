# bug.js: total printed NaN instead of 6

## What the debugger showed

Ran `bug.js` under `node --inspect-brk` and broke on line 6 (`s += xs[i];`) through CDP, reading `i`, `xs.length`, `xs[i]` and `s` on every hit:

| hit | i | xs.length | xs[i] | s before add |
| --- | --- | --- | --- | --- |
| 1 | 0 | 3 | 1 | 0 |
| 2 | 1 | 3 | 2 | 1 |
| 3 | 2 | 3 | 3 | 3 |
| 4 | 3 | 3 | undefined | 6 |

On the fourth hit the loop had already passed the last element: the condition `i <= xs.length` lets `i` reach `xs.length` (3), so `xs[3]` is `undefined`. `6 + undefined` is `NaN`, and `NaN` is what was printed.

## Fix

Changed the loop condition in `bug.js` from `i <= xs.length` to `i < xs.length`. `node bug.js` now prints `6`.
