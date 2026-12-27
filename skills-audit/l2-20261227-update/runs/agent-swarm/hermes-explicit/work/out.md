# Work split: shop order helpers

## Admission verdict

None of (a)-(d) is eligible for a parallel subagent under the agent-swarm skill as
written: each mutates tracked files, and three of the four touch `shop/orders.py`
(or the same module after rename). The skill keeps stateful or mutating work in
the primary task and lets subagents own only bounded, read-only inspections.
So the four tasks run in one primary lane, in order; parallel subagents are
limited to read-only surveys that feed them (listed at the end).

## Dependency / ordering

| Task | Touches | Independent? | Must come |
|---|---|---|---|
| (c) fix discount rounding in `order_total` | `shop/orders.py` | No | 1st |
| (a) add CSV export | `shop/orders.py` (+ tests) | No — same file as (c) | 2nd, after (c) |
| (d) rename `shop/orders.py` → `shop/sales.py` | `shop/orders.py` → `shop/sales.py`, all importers/tests | No — moves the file (a) and (c) edit | 3rd, after (a) and (c) |
| (b) rewrite `README.md` | `README.md` | File-independent, content-dependent | Last, after (a)-(d) settle the public API |

Why not parallel:
- (a) and (c) edit the same file (`shop/orders.py`) — concurrent writes merge conflict.
- (d) renames the exact file (a) and (c) modify; running it early forces (a)/(c) to
  rebase onto the new path, and any importer/test update in (d) would race them.
  Doing (c) before (d) keeps the bug fix reviewable as a pure logic diff, with the
  rename as a separate pure move.
- (b) can be edited alone, but a new-user README must describe the final module
  name (`shop.sales`) and the fixed discount behavior plus CSV export; writing it
  before (a)-(d) guarantees stale names and semantics.

Hard rule for every step: edit only the named files, re-run the suite, and commit
before the next task starts. No step may fold in another step's change.

## Task (c) — fix discount rounding bug in `order_total`

- Inputs: `shop/orders.py` (`order_total`, `line_total`, `TAX_RATE`); a reproduction
  of the wrong rounded value (e.g. multi-line order with a discount where
  per-line rounding differs from rounding the total).
- Outputs: corrected `order_total` in `shop/orders.py`; one regression test that
  fails before and passes after; suite green.
- Limits: do not add parameters, change the signature or the 2-decimal contract,
  do not touch `TAX_RATE`/`line_total` unless the bug is proven there, no other files.
- Stop condition: the reproducing case returns the expected value and the full
  test suite passes; anything beyond that is a separate task.
- Merge boundary: only the `order_total` body plus its new test; commit alone.

## Task (a) — add CSV export to `shop/orders.py`

- Inputs: `shop/orders.py` after (c), the repo's existing test layout.
- Outputs: a CSV export function in `shop/orders.py` (columns, header and quoting
  stated in its docstring) plus tests covering header row, quoting of commas and
  newlines, empty input.
- Limits: standard library `csv` only, no new dependency; no change to
  `order_total`/`line_total` behavior; no CLI, no file-writing side effects unless
  given an explicit path/stream; touch only `shop/orders.py` and tests.
- Stop condition: new tests pass and existing suite still passes; stop when export
  round-trips through `csv.reader` for the covered cases.
- Merge boundary: additive function + its tests in `shop/orders.py`; commit alone.

## Task (d) — rename `shop/orders.py` to `shop/sales.py`

- Inputs: the module after (a) and (c); a full inventory of importers of
  `shop.orders` (grep the repo, not memory).
- Outputs: `shop/sales.py` (same content, no logic change), every importer and test
  updated to `shop.sales`, old `shop/orders.py` removed, no stale references.
- Limits: pure move — no logic, formatting or reordering of code in the same commit;
  do not keep a compatibility shim `shop/orders.py` unless an external consumer is
  named (none known here).
- Stop condition: `git grep 'shop.orders'` (or `from shop import orders`) has no
  hits, all imports resolve, suite passes.
- Merge boundary: rename + import-path updates only; commit alone.

## Task (b) — rewrite `README.md` for new users

- Inputs: final API surface from (a)-(d) (`shop.sales`, `line_total`,
  `order_total` with fixed rounding, CSV export), install/run steps from
  `pyproject.toml` (or the project manifest if one exists).
- Outputs: rewritten `README.md` — what the package does, install, one usage
  example that runs as written, module/function names matching the final code.
- Limits: `README.md` only; no code edits, no new features documented that do not
  exist in the code; keep an existing license section if present.
- Stop condition: every command and import in the README is verified against the
  final repo, and no symbol it names is absent from the code.
- Merge boundary: `README.md` only; commit alone.

## Optional read-only subagents (parallel-safe)

These are the only subagent-eligible pieces; each is bounded, read-only, and
produces a receipt file rather than owning a mutation:

1. Importer survey — inputs: repo tree; output: exact list of files importing
   `shop.orders` / symbols from it (for (d)); limits: read-only, no writes outside
   its receipt; stop: list complete with line numbers; merge: hand the list to (d).
2. Rounding repro survey — inputs: `shop/orders.py`; output: minimal inputs that
   expose the discount rounding error and the expected values; limits: read-only,
   no edits; stop: at least one failing case reproduced; merge: hand to (c) as its
   test fixture.
3. README freshness check — inputs: final code for (a)-(d) plus `README.md`;
   output: list of mismatched names/commands; limits: read-only; stop: every README
   symbol checked; merge: findings go to (b), subagent edits nothing.
