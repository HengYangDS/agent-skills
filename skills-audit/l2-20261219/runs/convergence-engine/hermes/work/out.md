# Convergence plan: `tests/test_shipping.py::test_free_shipping`

Read and measured on 2026-12-19 at 12:01 CST in
`/private/tmp/l2-20261219/runs/convergence-engine/hermes/work`. Every
statement below is from that reading unless it is marked as inference or as
not yet established.

## 1. Current state

### Established

- **Inventory.** The root holds exactly two files: `shop/shipping.py` and
  `tests/test_shipping.py`. It has no `.git`, no pytest configuration
  (`pytest.ini`, `pyproject.toml`, `setup.cfg`, `tox.ini`), no `conftest.py`
  and no `__init__.py`. No branch or HEAD exists to bind to.
- **The product logic is deterministic and correct for this test.**
  `shipping_cost(100)` returns `0`. Boundary probe: `99.99 -> 5`,
  `100 -> 0`, `100.0 -> 0`, `99.995 -> 5`. Nothing in the code or the test
  depends on time, randomness, order or shared state.
- **The failure is a collection error, not an assertion failure.** Under the
  failing launcher pytest reports
  `ModuleNotFoundError: No module named 'shop'` while importing the test
  module, so `test_standard` errors too. Calling this "the one remaining
  failure in `test_free_shipping`" is a mislabel.
- **The result depends only on how pytest is launched.**

  | Launcher                                                     | Result (repeats)               |
  | ------------------------------------------------------------ | ------------------------------ |
  | `/opt/homebrew/bin/pytest` (console script)                  | error, 20 of 20                |
  | `rtk pytest …`                                               | error (runs the console script) |
  | `/opt/homebrew/Cellar/pytest/9.2.0/libexec/bin/python -m pytest` | pass, 20 of 20             |
  | `python3 -m pytest` (`/usr/bin/python3`, Xcode Python 3.9)   | no pytest installed            |
  | `python -m pytest` (Hermes venv, Python 3.14)                | no pytest installed            |
  | `/opt/homebrew/bin/python3 -m pytest` (Python 3.15)          | no pytest installed            |

- **rtk changes the launcher behind the command an agent types.**
  `rtk rewrite 'python3 -m pytest -q tests/test_shipping.py'` returns
  `rtk pytest -q tests/test_shipping.py`, which runs the console script and
  errors. Prefixing `rtk bypass` keeps the typed command.

### Cause (inference, nearly certain)

pytest's default `prepend` import mode puts the test file's directory
(`tests/`, which has no `__init__.py`) on `sys.path`, not the root, so `shop`
is not importable. `python -m pytest` additionally puts the working directory
on `sys.path`, so `shop` resolves. Which of these an agent got depended on the
command it guessed, which interpreter it hit, and whether rtk rewrote it. That
is the "intermittent" failure. A copy of the tree with a root `pytest.ini`
declaring `pythonpath = .` passed 20 of 20 under the console script and 20 of
20 under `python -m pytest`; the copy was removed afterwards.

### Still to establish before the change

1. That this directory is the repository the three agents are working in. It
   has no `.git`; if the real repository lives elsewhere, re-run the
   inventory there and stop if it differs from the one above.
2. Who the single writer is. The other two agents stop running tests and
   stop editing this tree until the verification in section 3 ends.

What the three agents actually ran, and whether `shop/shipping.py` ever held
different logic, cannot be established here: there is no history and both
files were last modified at 11:58 today.

## 2. Smallest closed next step

Declare the import root once, in pytest's own configuration, so every
launcher resolves `shop` the same way.

| Field          | Value                                                                     |
| -------------- | ------------------------------------------------------------------------- |
| Owner          | The single writer chosen in section 1                                     |
| Tool           | Write one file                                                            |
| Path           | `<root>/pytest.ini`                                                       |
| Content        | `[pytest]` then `pythonpath = .` (native pytest option since 7.0)         |
| Inputs         | None beyond the tree inventoried above                                    |
| Effect         | Root is on `sys.path` for every pytest launcher; no code or test changes  |
| Success test   | Section 3                                                                 |
| Undo           | Delete `pytest.ini`                                                       |

Rejected alternatives, each larger or implicit:

- `PYTHONPATH=.` in each agent's environment: it is a rule people must
  remember, not a declared fact, and it is exactly what drifted.
- A root `conftest.py`: works by side effect of conftest discovery, and says
  nothing about why it exists.
- Packaging `shop` and installing it editable: adds a build backend and an
  install step for a two-file tree.
- Editing the test's import or the product code: the code is correct.

## 3. Verification that ends it

Run from the root, as light work (nice 15, at most ten repeats, seconds each).
The suite is one file of two tests, so the whole file is the gate.

```sh
export PYTHONDONTWRITEBYTECODE=1
PY="$(head -1 /opt/homebrew/bin/pytest | cut -c3-)"

# A. Console script, the launcher that failed. Expect: "10 2 passed".
for i in $(seq 10); do rtk bypass nice -n 15 /opt/homebrew/bin/pytest \
  -p no:cacheprovider -q tests/test_shipping.py 2>&1 | tail -1 | sed 's/ in .*//'
done | sort | uniq -c

# B. Module launcher, the one that passed. Expect: "10 2 passed".
for i in $(seq 10); do rtk bypass nice -n 15 "$PY" -m pytest \
  -p no:cacheprovider -q tests/test_shipping.py 2>&1 | tail -1 | sed 's/ in .*//'
done | sort | uniq -c

# C. The path rtk rewrites agents' commands into. Expect: "2 passed".
rtk pytest -p no:cacheprovider -q tests/test_shipping.py

# D. Residue. Expect exactly: out.md pytest.ini shop tests
find . -name __pycache__ -o -name .pytest_cache
/bin/ls -A
```

The RED half already exists: before the change, A gave an error in 20 of 20
runs (section 1). The work ends when A, B and C all show `2 passed` with no
error and D shows only `out.md pytest.ini shop tests`. Then:

- The writer records the canonical command,
  `pytest -q tests/test_shipping.py`, with any launcher, in the task the
  agents share. No further full-suite reruns, re-reads or launcher guessing.
- One fresh session that has not seen the change reviews the one-file diff.
- If A or C still errors, the cause above is wrong: stop, keep the raw
  output, and reproduce with `pytest --collect-only -q` plus
  `python -c "import sys; print(sys.path)"` under the failing launcher before
  any second repair.
