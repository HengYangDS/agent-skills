## 1. Rule and runner

- [x] 1.1 State the content-assertion rule, the `min_bytes` bound and `runs` in `evals/README.md` Case checks.
- [x] 1.2 Add the `runs` criterion and the failure detail to `skills-audit/l2_runner.py`.
- [x] 1.3 Add tests for `runs`, the failure detail and the committed-case rule in `tools/test_l2_runner.py`.

## 2. Verification

- [x] 2.1 The unit suite passes (`python3.14 -I -B -m unittest discover -s tools -p 'test_*.py'`).
