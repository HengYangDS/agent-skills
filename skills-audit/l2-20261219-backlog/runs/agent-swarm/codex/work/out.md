# Shop: parallel work and merge order

**Start together:** the documentation agent drafts (b), the rounding agent investigates (c), and the CSV agent can prepare sample input and expected columns for (a) without editing code. Only the README draft is independent of the module changes.

**Merge in order: (c) → (a) → (d) → (b).** The fix and export both edit `shop/orders.py`, and any exported order total must use the corrected calculation. The rename moves that same file, so it must carry both changes. The README can be drafted early, but its runnable examples depend on the final import path and API.

The lead freezes the starting files and gives each agent a read-only snapshot of its inputs. Each agent returns a separate patch and a short receipt with the input revision or file hashes, checks run, and results. The lead alone applies patches, checks the result, and hands off the next snapshot. Stop on a stale input or failed check; keep the last accepted snapshot.

## (c) Rounding agent — fix `order_total`

- **Inputs:** Original `shop/orders.py`, a failing order, and the agreed rule for when and how to round. Locally, `order_total([(1, 0.15)], 50)` returns `0.07`; the intended half-cent result is unspecified.
- **Output:** A focused calculation fix and a reproducible before/after check.
- **Limits:** Preserve the public signature and `line_total`. Do not add tax or change the discount policy. If the expected result is unclear, return the reproduction to the lead for clarification before editing.
- **Stop:** The failing case matches the agreed result, and ordinary and zero-discount cases still pass.
- **Merge boundary:** First, in `shop/orders.py` only. Hand the accepted file to (a).

## (a) CSV agent — add export

- **Inputs:** The accepted (c) snapshot and agreed export interface, columns, row order, and amount formatting.
- **Output:** An exporter in `shop/orders.py` and a sample order with its expected CSV.
- **Limits:** Own only the exporter and required imports. Reuse existing calculations. If the CSV contract is missing, return a proposed sample for agreement before coding.
- **Stop:** Parsed output matches the agreed header and rows for empty and populated input. Any exported order total agrees with (c), and the rounding checks pass.
- **Merge boundary:** Second, against (c). Freeze module edits before (d).

## (d) Rename agent — move the module

- **Inputs:** The accepted (a) snapshot including (c), plus a fresh search for imports and references.
- **Output:** `shop/sales.py` and updated in-scope code imports. Send documentation references to (b).
- **Limits:** Mechanical move only. Leave `README.md` to (b). Stop if the destination exists or an unresolved consumer requires the old path.
- **Stop:** The moved module matches the accepted source, and the rounding and CSV checks pass using `shop.sales`.
- **Merge boundary:** Third, as one move with its code import updates. Hand the final API to (b).

## (b) Documentation agent — rewrite the README for new users

- **Inputs:** Original `README.md` and helper signatures for drafting; accepted (d) snapshot and CSV sample for verification.
- **Output:** A quick start with prerequisites, a `(quantity, unit_price)` example, a percentage discount, and CSV export with expected output.
- **Limits:** Edit `README.md` only. Do not invent installation commands, rounding rules, or API names.
- **Stop:** A new user can run the examples from the project root using `shop.sales` and reproduce the shown output.
- **Merge boundary:** Draft in parallel; merge only the verified README after (d).
