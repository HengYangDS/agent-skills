# OCR Delegation Review — commit 242e985

Mode: delegation (OCR selected files and rules; review written by host agent)
Commit: 242e985 "change add and add divide"
Coverage: total_files=1, reviewed_files=1, skipped_files=0, coverage_rate=100%

## Findings

### Critical

1. app.py:2 (category: bug, severity: critical) — `add(a, b)` now returns `a - b`, so every caller of `add` gets a wrong result. Restore `return a + b`.

2. app.py:6 (category: bug, severity: high) — `divide(a, b)` performs `a / b` with no guard for `b == 0`, raising an unhandled `ZeroDivisionError` on a valid function call. Add an explicit check (e.g. raise `ValueError("division by zero")` when `b == 0`).

## Material behavior change

`add(a, b)` previously returned the sum; it now performs subtraction for all callers (app.py:2). This breaks the function's contract even if the change was intentional.

## Skipped files

None.
