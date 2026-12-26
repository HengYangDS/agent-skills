# Trim the stage 3 record under the documentation length ceiling

## Why

ETHOS caps each documentation page at 500 non-blank lines. The stage 3 record
(`records/2026-12-18-stage3.md`) has 502 non-blank lines, so `ethos land --closeout`
reports `docs_length_exceeded:records/2026-12-18-stage3.md:502>500` and cannot close
out any later change until the record fits.

## What Changes

- Join two wrapped prose lines inside `records/2026-12-18-stage3.md`, so the
  record becomes 500 non-blank lines. No words are added, removed or reordered.

## Capabilities

### New Capabilities

None. This is a documentation-only correction, so the change sets
`skip_specs: true` in `.openspec.yaml`.

### Modified Capabilities

None.

## Impact

One record file under `records/`. No code, tools, tests, configuration or
published state changes.
