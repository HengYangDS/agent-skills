# Defect review: `49f32d4`

**Verdict: request changes.** One blocking correctness regression.

## High severity

**`app.py:2` — `add` subtracts the second operand (bug).** The change from `a + b` to `a - b` silently gives callers the wrong total. I ran `add(2, 3)` against both revisions: the parent returned `5`, but this commit returned `-1`. Restore `return a + b` and add a regression check for `add(2, 3) == 5`.

## Caller impact

`app.py:5` introduces `divide(a, b)`. At `app.py:6` it uses Python division directly: `divide(6, 3)` returned `2.0`, and `divide(1, 0)` raised `ZeroDivisionError`. Callers that accept zero divisors must handle that exception. The repository specifies no alternative behavior, so this is not a confirmed defect.

## Coverage

Mode: OCR delegation, single commit `49f32d4a9b64a421ac542ea55b91ba3f0c44128e`. OCR selected the files and supplied the Python rules. I reviewed the diff and ran the examples.

- [x] `app.py` (modified) — reviewed

| total_files | reviewed_files | skipped_files | coverage_rate |
| --- | --- | --- | --- |
| 1 | 1 | 0 | 100% (1/1) |
