# Why `bug.js` printed `NaN`

I used `node inspect` to probe the addition on line 6 and the return on line 8.
On the fourth hit at line 6, `s` was already `6`, `i` and `xs.length` were both `3`, and `xs[3]` was `undefined`.
The loop ran once too often: `6 + undefined` produced the `NaN` I saw at line 8.

I changed `i <= xs.length` to `i < xs.length` on line 5.
The same probes then showed only indices `0`, `1`, and `2`, with `s = 6` at the return.
Running `node bug.js` printed `6`.
