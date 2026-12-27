# Shop work split

Run four read-only assignments in parallel against the same snapshot of `README.md` and `shop/orders.py`. Each agent returns one brief with source locations, proposed changes, checks and unresolved decisions, then stops. The primary agent keeps the briefs, owns all edits and tests, and merges one change at a time.

**Merge order: (c) → (a) → (d) → (b).** The first three are not independent. Both (c) and (a) edit `shop/orders.py`. Fix rounding first so any exported totals use the corrected calculation. Then move the complete module once. The README draft is independent, but its examples depend on the final import path, behavior and export API.

## (c) Discount rounding

- **Inputs** — `line_total`, `order_total(lines, discount_pct=0)`, and the expected result for a discounted amount at a half-cent boundary.
- **Outputs** — A minimal reproducer, observed and expected totals, a proposed fix and a no-discount control.
- **Limits** — Preserve the public signature and line arithmetic. Leave tax, CSV and naming alone.
- **Stop condition** — Return the cases and fix once the rounding rule is established. If the tie rule is unknown, report the competing results and hold the fix.
- **Merge boundary** — The primary agent changes only the calculation in `shop/orders.py` and its regression tests. Show the regression failing before and passing after, with the control unchanged, before starting (a).

## (a) CSV export

- **Inputs** — Existing quantity and unit-price pairs, helper signatures, and any required columns and output destination.
- **Outputs** — Proposed export signature, ordered header, sample rows and checks for empty and multi-line input.
- **Limits** — Reuse the pricing helpers for monetary values. Keep rounding policy, rename and documentation outside this change.
- **Stop condition** — Return one example with expected parsed rows or identify missing schema or destination decisions. Resolve those before implementation.
- **Merge boundary** — After (c), the primary agent adds the exporter to `shop/orders.py` and dedicated CSV tests. Parse the output, compare headers and rows, and verify any discounted total against (c) before handing off to (d).

## (d) Rename the module

- **Inputs** — Current module, destination `shop/sales.py`, and references to `shop.orders` in callers and tests.
- **Outputs** — A map of old and new imports, destination conflicts and any compatibility requirements.
- **Limits** — Inspect paths only. Preserve function names and behavior. Route prose changes to (b).
- **Stop condition** — Return the reference list, even if empty. Flag an occupied destination or unresolved requirement to support old imports before moving anything.
- **Merge boundary** — After (a), the primary agent rescans for newly added imports, moves the module and updates callers and tests together. Verify imports from `shop.sales` and rerun both test groups before (b).

## (b) README for new users

- **Inputs** — Current README and helper signatures for drafting. Use the merged module for final examples.
- **Outputs** — A beginner quickstart explaining line pairs, a discounted order and CSV export, with expected output.
- **Limits** — Draft prose only. Mark unsettled examples and avoid inventing installation steps or APIs.
- **Stop condition** — Return a self-contained draft listing any examples that need final verification. Do not wait for code changes.
- **Merge boundary** — The primary agent updates only `README.md` after (d), runs each example from the project root and checks that its displayed output matches.
