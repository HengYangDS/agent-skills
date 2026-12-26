# Design: fit the record and declare the quality floor

## Context

See `proposal.md`. The ceiling is ETHOS's documentation health rule; the record's
content is accepted history and its meaning must stay intact. The quality floor is the
repository's own declaration; ETHOS runs the gates with its product-owned isolated
checkers, so repository Ruff configuration cannot weaken the rule set.

## Goals / Non-Goals

- Goals: fit the record under 500 non-blank lines; make proof readiness see both code
  axes covered by declared gates.
- Non-goals: rewriting, summarizing or deleting record content; reformatting the whole
  file; changing the maintained tools or the archived audit scripts to pass the floor
  (that is follow-up work, not part of this configuration).

## Decisions

- Join two hard-wrapped lines that sit inside an existing sentence, rather than delete
  content.
- Mirror the floor `agent-rules` declares: `static` = `provider.code-static`,
  `behavior` = `provider.python-behavior`, the same asset classes, dimensions and
  timeout; that repository is the workstation's existing Python quality-floor
  reference.
- Declare the three test tools in `[dependency-groups] dev`, the locked-environment
  owner the behavior provider syncs with `uv sync --locked --offline`.

## Risks / Trade-offs

- [The declared gates will run on every tracked Python file, including the 96
  `skills-audit/**` archive scripts] → readiness will report their Ruff findings and
  coverage gaps until the archive is cleaned by citation; the floor is declared truthfully
  and the cleanup is separate work.
- [The behavior gate needs the dev tools in the uv cache] → agent-rules already locks the
  same three packages on this host, so the offline sync can resolve them.
