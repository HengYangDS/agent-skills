# Design: adopt the derived-measures design rule

## Context

Under the ETHOS 0.3.0-beta.2 runtime, the repository's full proof blocks with
`repository_paradigm_openspec_rules:openspec/config.yaml:rules.design`.
`ethos lane repair-paradigm --json` previews one edit that clears the gap and
lists eight further obligations as report-only.

## Goals / Non-Goals

**Goals:**

- Clear `repository_paradigm_openspec_rules:openspec/config.yaml:rules.design`
  with the rule text ETHOS plans for it.

**Non-Goals:**

- The eight report-only obligations (`screen-output`, `structured-logging`
  and others) that the repair preview lists for `tools/intent.py` and
  `tools/roster.py`.
- Moving the ETHOS pin in `.config/mise/config.toml`; it stays at 0.2.0 in
  this change.

## Decisions

- Use the exact text `ethos lane repair-paradigm` plans for `rules.design`,
  because it is the paradigm's own wording and a hand-written variant would
  drift from it.
- Make the edit in the lane that needs the proof, because the read-only split
  batch cannot be proved under the switched runtime until the gap is closed.

## Risks / Trade-offs

- Another lane moving the same repository to 0.3.0-beta.2 may add the same
  line; whichever lands second rebases and drops the duplicate.
- Designs in this repository are now judged against the Product Design
  Contract's Derived Measures And Protected Outcomes rule.

## Verification

- `ethos prove --readiness --execute` passes on the lane head.
- `ethos prove --full --execute` on the lane head proves the change.
