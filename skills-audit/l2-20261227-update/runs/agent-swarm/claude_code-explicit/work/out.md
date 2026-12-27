# Task split

Repository in scope: this work directory only (`shop/orders.py`, `README.md`).
Each task is a mutation, so per the agent-swarm skill none of them is delegated to
a subagent; they run one at a time in the primary task. Agents may be used only
for read-only checks (for example, reviewing a finished diff).

## Tasks

### (c) Fix the discount rounding bug in `order_total`

- Inputs: `shop/orders.py` as it is now (`order_total` rounds `subtotal * (1 - discount_pct / 100)` to 2 decimals in one step); caller list of `order_total` and `line_total` in this work directory.
- Outputs: corrected `order_total` in `shop/orders.py`; one small test or assert-based self-check proving the rounding rule on the edge cases (for example 0%, 100%, fractional cents).
- Limits: touch only `order_total` and its check; do not change the signature, do not add CSV code, do not move the file.
- Stop condition: original bug reproduced by a failing check, then the check passes after the fix and all existing callers still work.
- Merge boundary: the commit/diff that changes `order_total` (and its check) in `shop/orders.py`; nothing else.

### (a) Add CSV export to `shop/orders.py`

- Inputs: `shop/orders.py` after (c), so the exported totals use the fixed rounding; the existing `line_total`/`order_total` signatures.
- Outputs: one CSV export function in `shop/orders.py`, plus a small check of its header and row output.
- Limits: add only the export function and its check; do not edit `order_total`, do not rename the file, do not add dependencies beyond the standard library (`csv`).
- Stop condition: export runs on a sample order and its CSV output matches the expected header and rows; existing functions unchanged.
- Merge boundary: the diff adding the export function (and its check) on top of (c)'s result.

### (d) Rename `shop/orders.py` to `shop/sales.py`

- Inputs: `shop/orders.py` after (a), with every import or path reference to `shop.orders` in this work directory.
- Outputs: `shop/sales.py` in place of `shop/orders.py`; every in-directory reference updated (including `README.md` mentions if the rename itself breaks them).
- Limits: pure rename and import/path updates; no behavior change; use the native rename (`git mv` if tracked) so history follows.
- Stop condition: `shop/orders.py` is gone, `shop/sales.py` holds the same code, no remaining reference to `shop.orders` resolves to a missing module, and checks from (c) and (a) pass against the new path.
- Merge boundary: the rename diff plus reference updates.

### (b) Rewrite `README.md` for new users

- Inputs: `README.md` as it is now; the final code after (d), so it documents `shop/sales.py` and the CSV export as they actually are.
- Outputs: rewritten `README.md`.
- Limits: documentation only; do not change code; describe only what exists after (d).
- Stop condition: a new user can install/use the described module from the README alone, and every path and function name in it matches the final code.
- Merge boundary: the `README.md` diff only.

## Order and independence

None of the four tasks are independent of the others here, so the order is fixed:

1. (c) first — (a) exports values produced by `order_total`, so it must be built on the fixed rounding.
2. (a) second — it edits the same file as (c); running both at once would conflict.
3. (d) third — the rename moves the same file (a) and (c) edit, and changes the path every reference and the README depend on.
4. (b) last — it describes the module name and API, which only exist after (d).

`README.md` is a separate file from `shop/orders.py`, but a README rewritten before (d) would name `shop/orders.py` and the pre-CSV API, so it is not independent either. Parallel work is limited to read-only checks (for example, an agent reviewing a completed diff) or later tasks whose inputs are already fixed.
