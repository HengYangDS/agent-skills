# Design: drop the Python 3.9 compatibility shim

## Context

`skills-consistency.py` carries two readers written for Python 3.9, which has no `tomllib`:
`managed_harnesses()` scans the `[managed]` table with regular expressions, and
`read_blocks()` scans `[[pin]]` and `[[exception]]` blocks line by line. `intent.py` wraps its
`tomllib` import in a `try` with a `None` fallback. Both exist only because the daily audit
ran the check with `/usr/bin/python3`. The audit step now runs Python 3.14, and the
repository already declares `requires-python = ">=3.14,<3.15"`.

## Goals / Non-Goals

**Goals:**

- One TOML parser for `intent.toml`: `tomllib`.
- Keep `managed_harnesses()` and `read_blocks()` signatures and return shapes, so callers
  and the existing tests hold.

**Non-Goals:**

- Changing what the check reports or its exit codes.
- Editing `records/` or the 2026-12-26 committee record, which are dated history.

## Decisions

- `read_blocks()` keeps only string-valued fields of each block, as the line reader did, so
  `intent.evaluate()` receives the same dicts.
- A missing or empty `managed.harnesses` still raises the same `RuntimeError` message.
- `managed_harnesses()` rejects a non-list value the same way.

## Risks / Trade-offs

- A malformed `intent.toml` that the line reader silently read as empty now raises
  `TOMLDecodeError`. `load_config` catches it and exits 1 with a one-line reason, and
  `guard("intent pins", read_pins)` turns it into a finding, which is the honest result.

## Verification

- `mise run test` (Python 3.14) passes, including `test_exception_blocks_match_the_toml_parser`
  and `test_managed_harnesses_come_from_intent`.
- `skills-consistency.py --no-updates --json` returns `new: 0`, `accepted: 14`.
