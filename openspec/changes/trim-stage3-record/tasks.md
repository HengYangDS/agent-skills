# Tasks

## 1. Trim the record

- [x] 1.1 Join the two wrapped lines in `records/2026-12-18-stage3.md` so its
      non-blank line count is at most 500 while every sentence keeps its words.

## 2. Declare the quality floor

- [x] 2.1 Add the `[proof]` block with `static` (`provider.code-static`) and `behavior`
      (`provider.python-behavior`) gates to `.ethos/profile.toml`.
- [x] 2.2 Add pytest, pytest-cov and pytest-reportlog to the `dev` dependency group in
      `pyproject.toml` and relock `uv.lock`.

## 3. Verify

- [x] 3.1 `ethos prove --readiness --execute --expect-head 1dfa4d8` ran 9 gates:
      behavior not run; static, config-quality, markdown-lint, prose and source-format
      failed with pre-existing repository findings (see design Risks).
- [x] 3.2 The unit suite passes: 115 tests, `python3.14 -I -B -m unittest discover
-s tools -p 'test_*.py'`.
