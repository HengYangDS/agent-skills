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

- [ ] 3.1 `ethos prove --readiness --execute` for the lane head names the gates and
  reports which quality obligations, if any, their evidence leaves unproven.
- [ ] 3.2 `mise run test` passes.
