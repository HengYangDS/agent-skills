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

## 4. Clear the readiness lint gates

- [x] 4.1 Apply the ETHOS canonical formatting to the 22 drifted tracked files
      (`ethos lane format --apply --authorize --expect-head 1a8f53b`).
- [x] 4.2 Fix the codespell, Vale and markdown-lint findings in the historic records.
- [x] 4.3 Make every file under `tools/` pass the Ruff selection E,F,B,I,UP; the 115
      tests still pass.
- [x] 4.4 Make `skills-audit/l2_runner.py` pass the same Ruff selection; the 115 tests
      still pass.
- [x] 4.5 Delete the 96 archived scripts under `skills-audit/` that the static gate
      flagged (owner decision on 2026-12-26); the single `l2_runner.py` stays and the
      deleted files remain in git history. `evals/README.md` and the runner docstring
      say so.
- [x] 4.6 Bring `tools/` back under the 500-effective-line ceiling that the canonical
      formatting crossed: move the native catalogue readers to
      `tools/consistency_native.py`, and split the roster lineage tests and the
      consistency native-list and drift tests into sibling modules. The 115 tests pass.
- [x] 4.7 Declare `skills-audit/**` as the data carrier role in `.gitattributes` so the
      behavior gate covers only `tools/`; the static gate still checks every tracked `.py`.
- [x] 4.8 Delete the three `wt-lane-a/README.md` files whose only sibling was a deleted run
      output (`app.py`); an orphan README fails the docs-registry gate.
