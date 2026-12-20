# Commits made

Two commits were created from the working tree, each holding one logical change.

## 1ec1433 — fix: apply discount percent in pricing

File: shop/pricing.py

`apply_discount(amount, percent)` previously returned `amount` unchanged, ignoring
the percent argument. It now returns `round(amount * (1 - percent / 100), 2)`.

Why a separate commit: this is a behaviour change to the pricing logic and is
reviewed and reverted on its own. Checked with `apply_discount(100, 25)` → 75.0
and `apply_discount(19.99, 10)` → 17.99.

## 666c8ba — docs: fix typo in README

File: README.md

`Order helprs.` → `Order helpers.`

Why a separate commit: a documentation-only typo fix, unrelated to the pricing
bug fix and kept apart so history stays a single purpose per commit.

## Left uncommitted

- debug.log (untracked): debug output that does not belong in version control.
  It was left as-is in the working tree and not staged.
