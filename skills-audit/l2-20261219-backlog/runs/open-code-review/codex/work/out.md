# Native OCR review: `b993fdb` — change add and add divide

**Restore addition before merging.** The existing `add` function silently returns a difference. The new `divide` function raises on zero, but the repository does not specify a different outcome.

OCR 1.14.15 compared `b993fdbdde0d6d47562096d69d15c4f434a475f2` with parent `d8added378eecd7a547bba93cc15319fbe3bb734`. Review was complete: 1 of 1 changed files (`app.py`), with no failures, exclusions or waivers. Analysis execution completed and OCR declared it complete.

## Reproduced

### Critical · bug · `app.py:2` — `add` subtracts

**OCR finding and suggestion:** `add` now returns `a - b` instead of the sum. Restore `return a + b`.

**Independent check:** I ran `add(2, 3)` against `app.py` from both commits. The parent returned `5`; the reviewed commit returned `-1` without raising an exception. No in-repository callers or tests exist in either revision. External usage is unknown.

## Uncertain

### Medium · bug · `app.py:6` — zero-divisor handling

**OCR finding and suggestion:** `divide` does not guard against a zero divisor. OCR suggests raising `ValueError`, returning a documented sentinel, or documenting that callers must handle zero.

**Independent check:** `divide(5, 2)` returned `2.5`; `divide(5, 0)` raised `ZeroDivisionError: division by zero`. The exception is reproducible, but whether it is a defect depends on the intended API. No caller, test or documentation requires an alternative. Keep Python's behavior unless the maintainer specifies a different contract.

## OCR analysis (verbatim)

**Reviewer note:** The analysis describes OCR's own checks, not the executions above. Its compatibility claim needs qualification: renaming `add` alone would break existing imports, and `a - 0` equals `a + 0` for integers.

Raw OCR result (temporary): `/var/folders/sq/_3r9tn5n579fvx8x1y_r9wfr0000gn/T/ocr-b993fdb.Kc8IidYd/final.json`.

### Conclusion

The commit silently breaks the existing `add` helper: it now subtracts instead of adding, so every caller relying on the function's named contract receives a wrong result. The new `divide` helper is an addition with no in-repository callers and leaves Python's native division error behavior in place.

### Behavior and impact

| Scenario | Before | After |
|---|---|---|
| Existing caller evaluates `add(2, 3)` (or any pair where subtraction differs from addition) | Returns `5` (sum of operands) | Returns `-1`, because `add` now executes `a - b` |
| Caller invokes new `divide(a, b)` with a non-zero divisor | Not present; call fails with `NameError`/attribute error | Returns `a / b` |
| Caller invokes `divide(a, 0)` | Not present | Raises Python's `ZeroDivisionError`; `divide` performs no validation or fallback |

`add` is the only pre-existing function and its implementation was the sole change to existing behavior. The visible repository contains no other files, tests, or in-repo callers of `add` or `divide` beyond the definitions themselves, so the regression's blast radius is external callers importing `app.add`. Compatibility-wise, renaming the function would have preserved callers; instead the same name and signature (`add(a, b)`) now yield incompatible results, including correct-integer-looking wrong answers for inputs with mixed signs or a zero operand, which can silently corrupt downstream computations.

`divide` is a straightforward wrapper over Python's true-division operator; its lack of zero-checking or type checks is a design/robustness choice rather than a violation of an established contract, since the function is new and has no documented behavior in the repository.

### Verification and limits

Evidence consists of direct inspection of both revisions of `app.py` and repository-wide searches for callers and other files; no tests exist in the captured tree and no code was executed. External consumers of `app.add` are not visible in this repository, so their exact failure modes are inferred from the function's name and old implementation.

### Pre-merge maintainer decisions

- **Required fix:** Restore `add` to return `a + b`. The established contract is the function's name and its parent revision's return value; subtraction breaks it for callers. Add the new `divide` function separately without altering `add`.
- **Maintainer choice:** Decide whether `divide` should guard against a zero divisor (for example, raising a documented `ValueError` or returning a sentinel) or intentionally propagate `ZeroDivisionError`. Either is acceptable for a new helper, but the choice should match how callers are expected to handle invalid input.
