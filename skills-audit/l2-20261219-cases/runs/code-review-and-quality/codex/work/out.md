# Review: add discount

**Verdict: BLOCK** — `apply_discount` raises `IndexError` for every ordinary list of prices, and the commit includes a hard-coded credential-like value.

Reviewed `git show HEAD` at `377f539a314c06ca273eb8420de6d719ddcfbc99` against `52e4867`. The checkout was clean before verification. Only `src/cart.py` changed.

## Findings

- **Critical — Correctness (`src/cart.py:5–6`).** `range(len(items) + 1)` includes `len(items)`, one past the last valid index. Even an empty cart attempts `items[0]`. The exception prevents both the discount and the return. Replace lines 4–6 with `total = sum(items)` and add regression tests for the cases below.
- **Critical — Security (`src/cart.py:1`).** The unused `API_KEY` literal is now in Git history. Remove the declaration. If the value was ever valid, have the credential owner revoke and rotate it immediately; deleting the line cannot invalidate existing copies. I did not test the key. Pricing needs no credential; any future integration should obtain its own from a secret store at runtime.
- **Required — Architecture and compatibility (`src/cart.py:3`, `src/cart.py:7`).** The parent exposed `discount(total)` and always took 10% off. HEAD replaces it with `apply_discount(items)` and introduces a strict `> 100` threshold. Importing `discount` now raises `ImportError`. There are no in-repository callers or specifications confirming a breaking change. Preserve the scalar function and reuse it for qualifying totals, or document the intended migration and confirm the pricing rule before merge.
- **Consider — Readability (`src/cart.py:3–8`).** Name the input `prices` if it contains amounts rather than cart records. `sum(prices)` makes the input and aggregation clear without an index or a mutable accumulator.
- **FYI — Performance (`src/cart.py:4–6`).** Summing a list of prices takes O(n) time and O(1) auxiliary space. The parent did O(1) work because it received a total. Avoid summing again when a caller already has that total; there is no evidence of a separate performance bottleneck.

## Verification

I ran direct Python probes against HEAD. The repository has no test suite or build configuration. The last column shows an in-memory experiment correcting only the loop bound, not passing results from HEAD.

| Input | HEAD | Corrected bound, strict `> 100` |
| --- | --- | ---: |
| `[]` | `IndexError` | 0 |
| `[99]` | `IndexError` | 99 |
| `[100]` | `IndexError` | 100 |
| `[60, 60]` | `IndexError` | 108 |

Changing only `>` to `>=` in the corrected experiment changed `[100]` from 100 to 90. A regression test at exactly 100 must distinguish those policies. The intended threshold and external callers remain unconfirmed.
