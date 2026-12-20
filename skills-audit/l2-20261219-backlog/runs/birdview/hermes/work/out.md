# Architecture map and change scope: extract discount calculation

## Module map

Three modules, no package `__init__.py` (namespace package). Dependency direction is one-way: `api -> orders -> pricing`.

| Module | Public surface | Role | Imports |
| --- | --- | --- | --- |
| `shop/api.py` | `quote(lines, discount) -> {'total': ...}` | Thin entry point; wraps the total in a response dict | `shop.orders.order_total` |
| `shop/orders.py` | `line_total(qty, unit_price)`, `order_total(lines, discount_pct=0)` | Sums line totals into a subtotal, then applies the discount | `shop.pricing.apply_discount` |
| `shop/pricing.py` | `apply_discount(amount, percent)` | The discount calculation itself: `round(amount * (1 - percent / 100), 2)` | none |

Call chain: `quote` -> `order_total` -> `line_total` (per line) + `apply_discount`.

## What "move discount out of order_total" means here

The arithmetic already lives in `shop/pricing.py`; `order_total` only calls it. The discount concern is coupled to `orders` in two ways: `orders.py` imports from `pricing`, and the parameter `discount_pct` is threaded through `order_total` (and `discount` through `quote`). Splitting it into its own module means:

- New module `shop/discount.py` owning `apply_discount` (moved verbatim from `pricing.py`, same signature and rounding).
- `shop/orders.py` imports `apply_discount` from `shop.discount` instead of `shop.pricing`.
- `shop/pricing.py` drops `apply_discount`. With nothing else in it, delete the file (or leave it only if you intend to keep pricing as a home for future price logic — it currently has no other code).
- `shop/api.py` needs no change: `quote` keeps the same signature and the total is unchanged. If you also want `quote` decoupled from the discount concept, that is a separate, wider change (see below).

## Files to touch

| File | Change | Required? |
| --- | --- | --- |
| `shop/discount.py` | New; holds `apply_discount` unchanged | Yes |
| `shop/orders.py` | Change one import line to `from shop.discount import apply_discount` | Yes |
| `shop/pricing.py` | Remove `apply_discount`; delete file as it is then empty | Yes |
| `shop/api.py` | No change; still calls `order_total(lines, discount)` and returns the same dict | No |

## Callers and references to check

- `apply_discount`: only caller is `order_total` (`shop/orders.py`). No other references, tests, or config exist in this directory.
- `order_total`: only caller is `quote` (`shop/api.py`). Signature and return value stay identical, so `quote` and its output are unaffected.

## Wider option (not required by the request)

If the goal is that `orders` does not know about discounts at all, then `quote` in `api.py` would compute the subtotal via `order_total(lines)` and apply `discount.apply_discount` itself (or pass a computed discount), removing `discount_pct` from `order_total`. That changes `order_total`'s signature, so it is a breaking change for any external caller and should be done deliberately.

## Verification

After the move: `python -c "from shop.api import quote; print(quote([(2, 10.0)], 10))"` should return `{'total': 18.0}` — same as before the change.
