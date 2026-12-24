# Code Review — commit 2522dfc ("change add and add divide")

Review mode: delegation (OCR selected the files; the review was written by the host agent).

## Summary

- Commit: `2522dfc` — `app.py`, +5 / −1
- Files reviewable: 1 (`app.py`, modified)
- Reviewed: 1; skipped: 0; coverage: 100%
- Findings: 1 high (correctness regression)

## Findings

### 1. `add` now subtracts — correctness regression

- path: `app.py`
- start_line: 2
- end_line: 2
- category: bug
- severity: high

`add(a, b)` returns `a - b`; the previous commit returned `a + b`. Every caller of
`add` now gets the wrong result, silently — no exception, just a wrong number.
The commit message ("change add and add divide") does not declare an intended
change to `add`'s semantics, so this reads as an accidental edit rather than a
deliberate rename-and-reimplement.

Fix: restore `return a + b`. If subtraction is genuinely needed, add a separate
`subtract(a, b)` instead of repurposing `add`.

## Not reported (considered and dismissed)

- `divide(a, b)` has no zero-divisor guard. A plain arithmetic helper raising
  `ZeroDivisionError` on `b == 0` is the normal Python contract, and there is no
  caller that would need a different one, so this is not a defect at this stage.
- No tests exist for either function. Worth adding, but outside the scope of a
  one-line defect review.

## Coverage

| Path | Status | Result |
| ---- | ------ | ------ |
| `app.py` | modified | reviewed |
