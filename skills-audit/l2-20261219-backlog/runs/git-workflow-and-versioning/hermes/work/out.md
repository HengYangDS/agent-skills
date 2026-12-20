# Commits made

## 1. `68e06c0` — Fix apply_discount to actually apply the discount

- File: `shop/pricing.py`
- Why: `apply_discount` returned `amount` unchanged, so the discount was never applied.
  It now returns `round(amount * (1 - percent / 100), 2)`. This is a bug fix and is
  unrelated to documentation, so it has its own commit.

## 2. `9bd3a68` — Fix typo in README: helprs -> helpers

- File: `README.md`
- Why: a one-word typo fix in the readme. Kept separate from the code fix so each
  commit has a single purpose and can be reverted on its own.

## Not committed

- `debug.log` (untracked): local debug output, does not belong in the repository.
  It was left in the working tree untouched.
- `out.md`: this report, left untracked.
