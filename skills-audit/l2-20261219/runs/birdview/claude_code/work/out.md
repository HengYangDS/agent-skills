# Architecture map and change scope: `shop`

Task: move discount calculation out of `order_total` into its own module. This document is a plan only; no code
has been changed.

Snapshot: 2026-12-19, project root `work/` (this directory). The directory is not a Git repository, so there is no
commit to bind the map to.

## Coverage

- Inspected: every file in scope, `shop/api.py`, `shop/orders.py` and `shop/pricing.py`, read in full.
- Applications: one Python package, `shop`. It has no `__init__.py`, so it is an implicit namespace package.
  Imports resolve when `work/` is on `sys.path` (checked by running the code, see Evidence of current behavior).
- Not present: tests, build or package manifest, README, and instruction files (`AGENTS.md`, `CLAUDE.md`,
  `.claude/rules`, `.birdview/`). None were found in `work/` or its parent directories up to `/tmp`. No
  project rules apply, and no constraint graph can be built.
- Outside coverage: any code outside this directory that imports `shop`. Nothing here calls `quote`.

## Architecture

| Module ID       | Responsibility                                                                     | Ownership         | Evidence                                                                           | Uncertainty                                              |
| --------------- | ---------------------------------------------------------------------------------- | ----------------- | ---------------------------------------------------------------------------------- | -------------------------------------------------------- |
| `quote-api`     | Entry point: takes order lines and a discount and returns a quote `{'total': ...}` | `shop/api.py`     | `api.py:1` imports `order_total`; `api.py:3-4` `quote(lines, discount)`            | Its callers are outside this directory and unknown       |
| `order-totals`  | Computes line totals and the order total; also applies the discount today          | `shop/orders.py`  | `orders.py:3-4` `line_total`; `orders.py:6-8` `order_total(lines, discount_pct=0)` | Whether `order_total`'s signature is used outside `shop` |
| `discount-rule` | The discount arithmetic: percentage off, then round to 2 decimals                  | `shop/pricing.py` | `pricing.py:1-2` `apply_discount(amount, percent)`                                 | None; it is the only symbol in the file                  |

Relationships (all are direct function calls):

1. `quote-api` → `order-totals`: `order_total(lines, discount)` (`api.py:4`), returns the discounted total.
2. `order-totals` → `discount-rule`: `apply_discount(subtotal, discount_pct)` (`orders.py:8`), returns the rounded
   amount.

```text
(unknown caller) ──quote(lines, discount)──▶ quote-api      shop/api.py
quote-api        ──order_total(lines, d)───▶ order-totals   shop/orders.py
order-totals     ──apply_discount(sub, d)──▶ discount-rule  shop/pricing.py
```

## What "discount calculation in `order_total`" means here

The discount arithmetic already lives in its own function, `pricing.apply_discount`. What `order_total` owns is the
discount step: the `discount_pct` parameter (`orders.py:6`), the call to `apply_discount` (`orders.py:8`), and the
import (`orders.py:1`). Moving the discount out therefore means taking that step out of `order_total`, so that it
returns the subtotal, and having the caller apply the discount from the discount module.

## Change scope

| Module          | File                                       | Change                                                                                                                                                                        | Status  |
| --------------- | ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| `discount-rule` | new `shop/discounts.py`; `shop/pricing.py` | Move `apply_discount` unchanged into `shop/discounts.py` and delete `shop/pricing.py`. Inside this directory, `orders.py:1` is its only importer.                             | Planned |
| `order-totals`  | `shop/orders.py`                           | Remove the `apply_discount` import and the `discount_pct` parameter; `order_total(lines)` returns `sum(line_total(q, p) for q, p in lines)`. `line_total` stays.              | Planned |
| `quote-api`     | `shop/api.py`                              | `quote` imports `apply_discount` from `shop.discounts` and returns `{'total': apply_discount(order_total(lines), discount)}`. Its signature and response shape stay the same. | Planned |

After the change:

```text
quote-api ──order_total(lines)──────────────▶ order-totals  shop/orders.py
quote-api ──apply_discount(subtotal, d)─────▶ discounts     shop/discounts.py
```

`order-totals` no longer depends on the discount module. All three modules are touched; `line_total` and the
`quote` interface are not.

Smaller alternative: `shop/pricing.py` holds nothing but the discount rule, so it can stay as the discount module.
Then only `orders.py` and `api.py` change, and `api.py` imports from `shop.pricing`. Take this if the name
`pricing` is acceptable.

## Risks to behavior

1. **Rounding moves with the discount.** `apply_discount` always rounds to 2 decimals, even at 0%, so today
   `order_total` always returns a rounded value. After the change `order_total` returns the raw float sum.
   `quote` keeps today's results because it still rounds through `apply_discount`. A direct caller of
   `order_total` would see e.g. `0.30000000000000004` where it saw `0.3`. If that matters, the subtotal can be
   rounded in `order_total`, at the cost of rounding twice on the `quote` path.
2. **`order_total` loses its `discount_pct` parameter.** This breaks any caller outside this directory that
   passes a discount. Inside the directory the only caller is `api.py:4`.
3. **Deleting `shop/pricing.py`** breaks any outside importer of `shop.pricing`. The smaller alternative avoids
   this risk.

Out of scope, noted only: amounts are binary floats, not `Decimal`.

## Evidence of current behavior

The following ran on 2026-12-19 with `PYTHONPATH=work python3 -B` (exit code 0, no `__pycache__` written):

| Call                               | Result                |
| ---------------------------------- | --------------------- |
| `quote([(2, 10.0), (1, 5.5)], 10)` | `{'total': 22.95}`    |
| `quote([(1, 0.1), (1, 0.2)], 0)`   | `{'total': 0.3}`      |
| raw sum of the same lines          | `0.30000000000000004` |
| `order_total([(3, 1.25)])`         | `3.75`                |

## Verification plan

The project has no tests. Before and after the edit, run the four calls above. All `quote` results must be
unchanged. `order_total` is expected to change only as described in risk 1. Add a small test with these
cases if the change should leave a lasting check.

## Open questions

1. Is `order_total(lines, discount_pct)` called outside this directory? If it is, its signature is an external
   contract and the change needs a migration path.
2. New `shop/discounts.py`, or keep `shop/pricing.py` as the discount module?
3. Should `order_total` keep rounding to 2 decimals once the discount is gone?

## Limits of this map

- This is a Markdown map only. No Birdview JSON or HTML was rendered, and no visual review was done.
- No project constraints exist to review (see Coverage).
- Implementation waits for confirmation of this scope.
