# AGENTS.md

Python 3.12 service. Code lives in `shop/`. Tests use pytest; lint and format use ruff.

## Commands

- Test: `pytest`
- Lint: `ruff check .`
- Format: `ruff format .`

A change is done when all three pass.

## Rules

Follow these even where nearby code does not.

1. **Money is an integer number of cents.** Store, pass, compute and compare amounts as `int` cents: `1999`, not
   `19.99`. Floats drop cents in rounding. Convert to and from display formats only at the edge (input parsing,
   output rendering).
2. **Every database write goes through `shop/store.py`.** Call its functions. When you need a write it does not
   offer, add the function to `shop/store.py` and call it from there, so that all writes share one code path.

## Before you change code

- Read the file you will change and the test that covers it.
- Before any change that persists data, read `shop/store.py`.
- Match an existing example of what you are doing. If the repository has none, say so and ask before inventing a
  pattern.
- If the task conflicts with a rule above, stop and name the conflict; do not choose silently.
