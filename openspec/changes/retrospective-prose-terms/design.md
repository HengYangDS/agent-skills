# Design: prose terms fix for the 2026-12-31 retrospective

## Context

`ethos prove --readiness` blocked on `gate_failed:prose` /
`quality_gate_failed:prose-vale`. Running the shipped Vale policy on the
changed Markdown files reported four terms findings in
`records/2026-12-31-retrospective.md`.

## Goals / Non-Goals

**Goals:**

- The Vale terms findings on the record are gone without changing its facts.

**Non-Goals:**

- No change to the record's content beyond the four flagged words.

## Decisions

- Wrap the repository name `ethos-film` in code spans, matching how other
  repository names appear in the record, and write GitHub and GitLab in
  their capitalised form.

## Risks / Trade-offs

- None identified; the four edits are wording only.
