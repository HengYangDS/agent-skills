# Refactor plan: extract pricing, separate CLI from library

Current state (read 2026-12-19, `shop/orders.py` 12 lines, `tests/test_orders.py` 4 lines):

- `shop/orders.py` mixes three concerns: pricing (`TAX_RATE`, `line_total`, `order_total` including the discount formula), the module's public library function, and `main(argv)` which prints a demo result and ignores `argv`.
- No `pyproject.toml`, no `shop/__init__.py`, no `__main__.py`; the only consumer is `tests/test_orders.py` importing `order_total` from `shop.orders`.

## Target layout

- `shop/pricing.py` (new): `TAX_RATE`, `line_total(qty, unit_price)`, `discount_amount(subtotal, discount_pct)`, `order_total(lines, discount_pct=0)`. Pure functions, no I/O.
- `shop/orders.py`: keeps the library surface only. Re-exports `line_total` and `order_total` from `shop.pricing` for one release so existing callers (including the current test import path) do not break. No `main` here.
- `shop/cli.py` (new): `main(argv)` moves here unchanged in behaviour, parses CLI args or keeps the demo call, and is guarded by `if __name__ == "__main__":`.
- `tests/test_pricing.py` (new): discount/tax/rounding cases.
- `tests/test_orders.py`: unchanged import path proves the re-export; add one test that `shop.cli.main` prints the same value.

## Order of steps

1. Add `tests/test_pricing.py` covering the current contract before touching code: `order_total([(2, 500)], 10) == 972.0`, zero discount `order_total([(2, 500)]) == 1080.0`, empty lines `== 0.0`, `line_total(2, 500) == 1000`, and invalid input (negative qty, discount outside 0..100) behaviour fixed by a decision in step 2. Run tests: they fail on import because the module does not exist yet.
2. Create `shop/pricing.py` by moving `TAX_RATE`, `line_total` and the discount + tax body of `order_total` verbatim. Keep `round(..., 2)` at the very end of `order_total` so the existing 972.0 result is bit-identical. Split the discount into `discount_amount(subtotal, discount_pct)` returning `subtotal * discount_pct / 100`; `order_total` becomes `subtotal = sum(...); discounted = subtotal - discount_amount(...)`. Validation boundary: reject `discount_pct < 0` or `> 100` and negative qty/price with `ValueError` — decide at plan review, because it changes current behaviour (today out-of-range discounts silently compute).
3. Point `shop/orders.py` at pricing: `from shop.pricing import line_total, order_total, TAX_RATE`. Leave no discount formula there. Re-run both test files.
4. Move `main` to `shop/cli.py`; import `order_total` from `shop.pricing`. Add `shop/__main__.py` calling `cli.main(sys.argv[1:])` so `python -m shop` works. Remove `main` from `shop/orders.py`. Add the CLI test from the target layout.
5. Run the full test suite and `python -m shop`; confirm printed value still `972.0`.

## Affected files

| File | Change |
| --- | --- |
| `shop/pricing.py` | new: all pricing and discount logic |
| `shop/orders.py` | library surface only, re-export from pricing |
| `shop/cli.py` | new: `main` moved here |
| `shop/__main__.py` | new: `python -m shop` entry |
| `tests/test_pricing.py` | new: pricing contract |
| `tests/test_orders.py` | keep import path; add CLI smoke test |

## Risks

- Rounding drift: moving the discount arithmetic could round earlier than before; keep one `round(..., 2)` at the end and assert `972.0`.
- New `ValueError` validation changes behaviour for out-of-range input; only add it if accepted, otherwise out-of-range stays as today.
- Re-export in `shop/orders.py` is a compatibility shim; a later step can retire it once all callers import `shop.pricing` (no other callers exist in this tree today).
- `main(argv)` ignores `argv`; moving it as-is preserves that. Adding real argument parsing is out of scope.
- No packaging config: `python -m shop` works only from the repository root until a `pyproject.toml` exists.

## Verification

`pytest tests/` passes after each step; `python -m shop` prints `972.0`; `grep -n discount shop/orders.py` returns nothing.
