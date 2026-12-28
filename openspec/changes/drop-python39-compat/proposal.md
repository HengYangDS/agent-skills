## Why

The daily audit's step 9 ran `tools/skills-consistency.py` with `/usr/bin/python3` (3.9), so the
check kept a hand-written line reader for `intent.toml` and `tools/intent.py` kept a `tomllib`
fallback. On 2026-12-28 the audit step moved to `/opt/homebrew/opt/python@3.14/bin/python3.14`,
the Python 3.14 both repositories declare. The 3.9 accommodation now protects nothing and
leaves a second TOML reader beside `tomllib`.

## What Changes

- Read `governance/intent.toml` in `tools/skills-consistency.py` with `tomllib`: the
  `managed.harnesses` list and the `[[pin]]` and `[[exception]]` blocks. Delete the line
  reader and its regular expressions.
- Drop the `tomllib = None` fallback in `tools/intent.py`; the module imports `tomllib`
  directly.
- Update the two passages in `AGENTS.md` that describe the 3.9 run and the line reader.
- Record the change under `Unreleased` in `CHANGELOG.md`.

**BREAKING**: none. The check's output and exit codes are unchanged for a readable
`intent.toml`; a malformed file now fails as `tomllib.TOMLDecodeError`, reported through the
existing `load_config` error path (exit 1, one-line reason).

Out of scope: the upstream skill updates the audit listed; any other tool in `tools/`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The change removes a compatibility shim and changes no requirement; `.openspec.yaml`
sets `skip_specs: true`.

## Impact

`tools/skills-consistency.py`, `tools/intent.py`, `AGENTS.md`, `CHANGELOG.md`.
