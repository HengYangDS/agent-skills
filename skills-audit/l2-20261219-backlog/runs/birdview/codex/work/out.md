# Shop architecture and discount change scope

**No code changes are needed to separate discount calculation from `order_total`.** The orders module decides _when_ to apply the discount. The pricing module already owns _how_ to calculate and round it.

## Current call path

```text
shop.api.quote(lines, discount)
└── shop.orders.order_total(lines, discount_pct=0)
    ├── shop.orders.line_total(qty, unit_price)  → sum the results into a subtotal
    └── shop.pricing.apply_discount(subtotal, discount_pct)  → final total
```

| Module                                   | Responsibility and source evidence                                                                                                                     |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [shop/api.py](shop/api.py#L1-L4)         | `quote` passes the lines and percentage to `order_total` and returns `{'total': result}`.                                                              |
| [shop/orders.py](shop/orders.py#L1-L8)   | `line_total` multiplies quantity by unit price. `order_total` sums the line totals, then calls the imported `apply_discount` once for the whole order. |
| [shop/pricing.py](shop/pricing.py#L1-L2) | Its only function, `apply_discount(amount, percent)`, returns `round(amount * (1 - percent / 100), 2)`.                                                |

## Only if the module must be named `shop.discounts`

- **Rename `shop/pricing.py` to `shop/discounts.py`** with `apply_discount` unchanged. The only importer found in this directory is `shop/orders.py`. If external callers rely on `shop.pricing`, keep that import path by re-exporting the function there.
- **Update [shop/orders.py:1](shop/orders.py#L1)** to `from shop.discounts import apply_discount`. Keep both function bodies and the default discount unchanged.
- **Verify [shop/api.py](shop/api.py#L3-L4) without editing it.** `quote` still calls `order_total` with the same arguments and returns the same dictionary.

## Behavior to preserve

These calls were checked against the current code. Repeat them after any rename:

- `order_total([(2, 10), (1, 5)])` returns `25.0` with the default discount.
- `quote([(2, 10), (1, 5)], 10)` returns `{'total': 22.5}`.
- `quote([(1, 0.05), (1, 0.05)], 10)` returns `{'total': 0.09}`. Rounding each discounted line separately would give `0.10` instead.
