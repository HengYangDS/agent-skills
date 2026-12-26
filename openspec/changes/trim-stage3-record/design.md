# Design: trim the stage 3 record

## Context

See `proposal.md`. The ceiling is ETHOS's documentation health rule; the
record's content is accepted history and its meaning must stay intact.

## Goals / Non-Goals

- Goals: fit the record under 500 non-blank lines without changing its meaning.
- Non-goals: rewriting, summarizing or deleting any record content; reformatting
  the whole file (it predates the current Prettier layout).

## Decisions

- Join two hard-wrapped lines that sit inside an existing sentence, rather than
  delete content. Deleting a sentence would lose accepted history; a full
  Prettier pass rewrites unrelated lines and hides the real change.

## Risks / Trade-offs

- [A later edit grows the record past the ceiling again] → the ceiling applies per
  page; further growth would be trimmed or moved to its own record then.
