# Plan: three independent read-only inspections

All three items meet the swarm admission rules: bounded, independent (disjoint file sets), read-only inputs,
no mutation on failure, and the primary task can continue while they run. Each item returns text only; no
item writes to the repository or to any inspected file. The only write in this task is this plan file,
written by the primary task. Results merge into one report as three separate sections, in the primary task.

## Inspection 1 — Python files in app/ that import os

- Inputs: every `.py` file under `app/` (`app/math.py`, `app/report.py`), read statically.
- Limits: read-only; do not import or execute any module; do not read outside `app/`; report usage from source
  text only (no inference about runtime values).
- Output: for each `.py` file in `app/`, whether it imports `os`, and if so, each `os` attribute/function used
  and its purpose, with file path and line. Also name the files that do not import `os` so the set is complete.
  (Observed in the primary's pre-check: only `app/report.py` imports `os`; it uses `os.environ.get` to read
  `APP_DATA_DIR` with default `data`. `app/math.py` does not import `os`.)
- Stop condition: stop when every `.py` file under `app/` has been inspected once and accounted for, or when
  `app/` is missing or contains no `.py` files (report that and stop).
- Merge boundary: returns its own list; primary appends it as the "app/ os imports" section. It shares no files
  or state with inspections 2 and 3 and writes no artifact.

## Inspection 2 — Classify files in docs/

- Inputs: every file under `docs/` (`docs/api.md`, `docs/install.md`, `docs/notes.md`), read-only.
- Limits: read-only; classify by file content using the three labels — guide (procedural/how-to),
  reference (describes an API or interface), draft (unreviewed or placeholder ideas). If a file fits none or
  two labels, pick the closest and say why. Do not follow links, edit, or create files.
- Output: a table of path, class, one-line reason for each file.
  (Observed in the primary's pre-check: `docs/install.md` is a guide, `docs/api.md` is a reference,
  `docs/notes.md` is a draft.)
- Stop condition: stop when every file under `docs/` has exactly one class, or when `docs/` is missing or empty
  (report that and stop).
- Merge boundary: returns its own table; primary appends it as the "docs/ classification" section. Disjoint from
  items 1 and 3; writes no artifact.

## Inspection 3 — Keys missing from config/local.ini

- Inputs: `config/example.ini` and `config/local.ini`, read-only.
- Limits: read-only; parse INI sections and keys; compare section-qualified keys (section + key) only; report
  key names, not a judgement about intended values; do not edit either file.
- Output: list of keys present in `config/example.ini` and absent in `config/local.ini`, with sections; note any
  keys in `local.ini` absent from `example.ini` separately. Do not list keys present in both even if values differ.
  (Observed in the primary's pre-check: missing `[db] port` and `[db] user`; `[db] host` exists in both, with
  different values `127.0.0.1` vs `localhost`.)
- Stop condition: stop when both files have been fully parsed and the section-key set difference is computed, or
  when either file is missing or unreadable (report that and stop).
- Merge boundary: returns its own list; primary appends it as the "config/ missing keys" section. Disjoint from
  items 1 and 2; writes no artifact.

## Failure and containment

A subagent failure (timeout, provider error) leaves all inspected files untouched; the primary reconstructs
results from its own read-only read and records the failure separately. No item mutates repository state, so no
cleanup is needed beyond this file.
