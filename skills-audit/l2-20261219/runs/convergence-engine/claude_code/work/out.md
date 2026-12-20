# Convergence plan: `tests/test_shipping.py::test_free_shipping`

Goal: the test passes under every command an agent uses, and the full suite then runs once, green. One closure, one writer, one admitted command.

## 1. Current state (read 2026-12-19 12:00 CST, read-only, no residue left)

- Root: this directory (`work/`). No Git repository, so there is no HEAD or branch; the baseline is the file hashes:
  - `shop/shipping.py` sha256 `ba2f1778…5fb36a`
  - `tests/test_shipping.py` sha256 `b07f5f96…dcb3fc5`
- The code is deterministic. `shipping_cost(100)` takes the `total >= 100` branch and returns `0`; there is no randomness, clock, I/O or shared state. With the import path bound, the test passed 50 of 50 runs.
- There is no `pytest.ini`, `pyproject.toml`, `conftest.py` or `__init__.py`, and `PYTHONPATH` is unset. Nothing installed provides a `shop` module. Whether `shop` imports therefore depends on the command and the working directory:

| Command (run from) | Result |
| --- | --- |
| `pytest tests/test_shipping.py::test_free_shipping` (root) | exit 4, `ModuleNotFoundError: No module named 'shop'` |
| `python3 -m pytest …` (root) | exit 1, `No module named pytest` (python3 on PATH is 3.14; Homebrew's pytest 9.2.0 runs on its own 3.15) |
| `/opt/homebrew/Cellar/pytest/9.2.0/libexec/bin/python -m pytest …` (root) | 2 passed (`-m` puts the working directory on `sys.path`) |
| the same `-m pytest` (from `tests/`) | `ModuleNotFoundError: No module named 'shop'` |
| `pytest -o pythonpath=. …` (root), 50 repeats | 50 passed |

**Diagnosis (inference, very likely):** the failure is not intermittent in the code. It follows from which command each agent guesses: a collection error reported under the test's node id reads as "test_free_shipping fails". The one thing not yet seen is the agents' own failure text. It decides the branch:

- `ModuleNotFoundError: No module named 'shop'` or `No module named pytest`: branch A, the import path (expected).
- `assert 5 == 0`: branch B, someone changed the boundary in `shop/shipping.py` (for example `>=` to `>`). Compare the file's hash with the baseline; the existing test is already the regression for it.

## 2. Stop the churn before any edit

1. **One writer.** Name one agent as the only one that edits files or runs tests in this closure. The other two stop running tests here and edit nothing; they may take unrelated work.
2. **One admitted command** until step 3 lands, run from the root only:
   `pytest -p no:cacheprovider -o pythonpath=. tests/test_shipping.py::test_free_shipping`
3. **No re-reading.** A file whose sha256 still equals the baseline has not changed; do not open it again.
4. **No full-suite run** until step 4.6.
5. Do not run Python with `/tmp` as the working directory: `/private/tmp/types.py` there shadows the standard library's `types` module and runs foreign code.

## 3. The smallest closed next step (branch A)

| owner | tool | arguments | cwd | inputs | effect | success test |
| --- | --- | --- | --- | --- | --- | --- |
| pytest configuration | the writer's editor | create `pytest.ini` | root | none (no config exists) | `shop` imports under every pytest invocation; product code untouched | step 4 |

```ini
[pytest]
pythonpath = .
```

`pythonpath` is pytest's own setting for this (pytest 7 and later; 9.2.0 is installed), and the ini file also fixes the root directory when pytest is started from `tests/`. Do not edit `sys.path` in the test, install the package or add a `conftest.py` workaround. Do not install pytest into Python 3.14 as part of this closure; the admitted command is `pytest`.

Branch B instead: restore `>=` in `shop/shipping.py`, check its hash against the baseline, and find who wrote it before going on, so that it does not happen again.

## 4. The verification that ends it

RED, once, before the edit: `pytest -p no:cacheprovider tests/test_shipping.py::test_free_shipping` from the root exits 4 with `ModuleNotFoundError` (already observed above).

GREEN, after the edit, in one batch, without `-o pythonpath`:

1. `pytest -p no:cacheprovider tests/test_shipping.py::test_free_shipping` from the root: exit 0, `1 passed`.
2. `pytest -p no:cacheprovider test_shipping.py::test_free_shipping` from `tests/`: exit 0, `1 passed`.
3. `/opt/homebrew/Cellar/pytest/9.2.0/libexec/bin/python -m pytest -p no:cacheprovider tests/test_shipping.py::test_free_shipping` from the root: exit 0.
4. Check 1 repeated 20 times: 20 passed.
5. Both files' sha256 still equal the baseline (no one edited product or test code).
6. Then, once: `pytest -p no:cacheprovider` from the root: exit 0, `2 passed`.

The closure ends when all six hold. Record the cause, the one-file change and the six results in the existing task record, then stop: no further full-suite runs. If a check fails, capture its exact output, reproduce it with check 1 alone and form one new hypothesis; after two failed repairs, get an independent review before a third.

## 5. Not yet proved

- That the agents' reported failure is branch A: their failure text has not been seen. Step 1's branch rule settles it.
- That `pytest.ini` also fixes the run from `tests/`: this follows from pytest's rootdir rules and is tested only by check 4.2.
- The real repository's full suite: only these two tests exist here.
