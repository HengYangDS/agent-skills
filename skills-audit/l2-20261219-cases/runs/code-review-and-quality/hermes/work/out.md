# Code review: 96ab889 "add discount"

Reviewed commit 96ab889 on branch main (single file, src/cart.py, +9/-2) against base e845c79.
Verified by running the file with python3 on a clean checkout.

**Verdict: BLOCK**

## Findings (ordered by severity)

### Critical: every call crashes with IndexError (correctness)
`for i in range(len(items) + 1)` reads `items[len(items)]`, one past the end. Any list, including `[]`, raises `IndexError`. Confirmed by running `apply_discount([50, 60])` and `apply_discount([])`: both raise. The function never returns a value.
Fix: `total = sum(items)`.

### Critical: API key committed in source (security)
Line 1 adds `API_KEY = "..."` to a cart module that never uses it. The value is present in git history now. Remove it, rotate the key (history retains it), and load credentials from the environment or the secret store at the boundary. The string in the working tree is redacted in tool output, but the committed value must be treated as exposed.

### Required: public API silently replaced (architecture / compatibility)
`discount(total) -> total * 0.9` was removed and replaced with a different name and parameter shape (`apply_discount(items)`), with no deprecation path, no tests and no callers updated. Nothing in the repo imports it, so no caller breaks here, but any consumer of the old name does. Either keep `discount` or rename deliberately with a documented reason in the commit body — "add discount" does not say the old function was removed.

### Required: edge cases and money precision (correctness)
- Threshold is `> 100`, so exactly 100 gets no discount. If the rule is "over 100", fine; say so in a test. If "100 and over", it's off by one.
- Float multiplication on money (`total * 0.9`) produces rounding drift (e.g. 110.05 * 0.9). Use integer cents or `Decimal`.
- Negative or non-numeric items are not rejected; no validation at the function boundary.

### Required: no tests (verification)
The change adds none and no test suite exists in the repo. At minimum add cases for: empty list, total below/at/above the threshold, one item, and an invalid item.

### Nit: commit message and dead code
"add discount" hides a rename, a deletion and a crash. Line 1's constant is dead code even apart from the leak. Readability of the function itself is otherwise fine.

## Axis summary
- Correctness: fail (always crashes; off-by-one; float money; untested boundary 100)
- Readability: acceptable (short, clear names), but dead `API_KEY` and vague commit message
- Architecture: fail (public function renamed/removed with no migration)
- Security: fail (secret in version control)
- Performance: fine (`sum()` would be O(n); the current loop is O(n) but pointless)
