# shop — architecture map and change scope

Source read: `shop/api.py`, `shop/orders.py`, `shop/pricing.py` (all 14 lines, 2026-12-19).
Birdview artifacts: `.birdview/architecture.json` (mapId `shop-architecture`, revision 1), `.birdview/architecture.html`.

## Architecture map

| Module | Role | Responsibility | Ownership | Evidence |
| --- | --- | --- | --- | --- |
| Quote API | backend | Public entry point: `quote(lines, discount)` returns the order total and passes the discount straight into `order_total`. | `shop/api.py` | `shop/api.py:3` `quote` |
| Order Totals | backend | Sums line totals into a subtotal and, today, applies the discount before returning. | `shop/orders.py` | `shop/orders.py:3` `line_total`, `shop/orders.py:6` `order_total` |
| Pricing Rule | generic (out of taxonomy) | Pure arithmetic: `apply_discount(amount, percent)` rounds after a percentage discount. Only discount calculation in the code. | `shop/pricing.py` | `shop/pricing.py:1` `apply_discount` |
| Discounts (proposed) | generic (out of taxonomy) | Not implemented. Proposed home for the discount calculation, called after `order_total` instead of inside it. Unconfirmed (`status: uncertain`). | `shop/discounts.py` (does not exist yet) | logic to move: `shop/pricing.py:1` |

Relationships (current):

- Quote API → Order Totals: `quote` calls `order_total(lines, discount)` (`shop/api.py:4`).
- Order Totals → Pricing Rule: `order_total` returns `apply_discount(subtotal, discount_pct)` (`shop/orders.py:8`).
- Quote API → Discounts (proposed): uncertain, planned only — the proposed call site after `order_total` (`shop/api.py:4`).

Data path today: `quote(lines, discount)` → `order_total(lines, discount)` → `line_total` per line → `apply_discount(subtotal, discount)`.

## Change scope: move discount calculation out of `order_total`

What "move it out" means here: `order_total` stops owning the discount. It returns the undiscounted subtotal only; whoever sells the order applies the discount through the discount module. Important fact: the discount arithmetic already lives in its own module, `shop/pricing.py` (`apply_discount`). So the change is about who *calls* it, and the only question is whether that module keeps the name `pricing.py` or becomes `shop/discounts.py`.

### Modules to touch

| Module | File | What changes |
| --- | --- | --- |
| Order Totals | `shop/orders.py` | Remove `from shop.pricing import apply_discount` (line 1). Change `order_total(lines, discount_pct=0)` to `order_total(lines)` returning `subtotal` (drop lines 6–8's discount step). `line_total` unchanged. |
| Quote API | `shop/api.py` | Import the discount function and apply it after `order_total`: `{'total': apply_discount(order_total(lines), discount)}` (lines 1–4). This is the module that now decides that a quote is discounted. |
| Pricing Rule → Discounts | `shop/pricing.py` (or new `shop/discounts.py`) | No logic change to `apply_discount`. Only if you want the module name to say "discount": move `apply_discount` to `shop/discounts.py` and delete `shop/pricing.py`, updating both imports above. Otherwise `pricing.py` is untouched. |

Not touched: `line_total`, the rounding formula in `apply_discount`, and the shape of `quote`'s return value.

### Recommended slice

Minimal, behaviour-preserving: edit `shop/orders.py` and `shop/api.py` only; keep `shop/pricing.py` where it is. That satisfies "the discount is calculated outside `order_total`" with two files changed. Renaming `pricing.py` to `discounts.py` is a separate, optional rename — take it only if the module name matters to you; it is not needed for the change to be correct.

### Breaking change to note

`order_total(lines, discount_pct=0)` loses its second parameter. In this project its only caller is `shop/api.py:4` (checked by grep). Any caller outside the tree would break, but no such caller is visible here.

### Verification (defined before editing, not yet run)

Baseline: `quote([(2, 10.0), (1, 5.5)], 10)` returns `{'total': 22.95}` (executed against current code). After the change the same call must still return `{'total': 22.95}`, and `order_total([(2, 10.0), (1, 5.5)])` must return `25.5` with no discount applied. There is no test suite in this project, so this is a direct Python check.

## Open questions to settle before implementing

1. New `shop/discounts.py`, or keep `shop/pricing.py` as the discount module and only change the caller? (Recommended: keep `pricing.py`; rename only if wanted.)
2. Should `quote` keep its signature `quote(lines, discount)`? Assumed yes so the public contract does not change.

## Delivery notes

- Delivered architecture-only: no project instruction files (`AGENTS.md`, `CLAUDE.md`, `docs/`, `.birdview/`) were found in this directory, so no reviewed constraint catalog exists to render. That is a disclosed gap, not a claim of zero constraints.
- HTML preview opened in the browser at 1440×900: four cards and three arrows render, proposed module shows the "unconfirmed" badge, no overlap or cropping. Relationship labels were not visible in overview or on hover; the viewer draws the arrows without label text at this zoom. Hovering Order Totals highlights its two direct edges and dims the unrelated one.
- Visual review was a screenshot inspection; the map is a snapshot, not live state.
