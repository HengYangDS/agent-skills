# Adopt the derived-measures design rule in the OpenSpec configuration

## Why

With the repository runtime on ETHOS 0.3.0-beta.2, the full proof blocks with
`repository_paradigm_openspec_rules:openspec/config.yaml:rules.design`: the
`rules.design` list in `openspec/config.yaml` lacks the rule that applies the
Product Design Contract's Derived Measures And Protected Outcomes rule.
`ethos lane repair-paradigm` plans exactly one edit for this gap.

## What Changes

- Add to `rules.design` in `openspec/config.yaml` the rule that
  `ethos lane repair-paradigm` adds: where a qualitative obligation is carried
  by a derived countable threshold or gate, the design applies the Product
  Design Contract's Derived Measures And Protected Outcomes rule.

## Capabilities

### New Capabilities

None. The edit is configuration text that guides design artifacts, with no
spec-level behaviour change, so `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

`openspec/config.yaml`.
