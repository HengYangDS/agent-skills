# Context setup

## Proposed AGENTS.md

```markdown
# Service — agent notes

Python 3.12, pytest, ruff. Money is always integer cents. Every DB write goes
through `shop/store.py`; never open a connection or issue SQL elsewhere.

Checks before you say a change is done:

    ruff check . && ruff format --check . && pytest -q

Repository layout and the write path: `docs/architecture.md`.
Why money is in cents and how the store API is shaped: `docs/decisions/`.
Read a doc only when the task touches it.
```

## Why this and not more

The conventions already lived in `README.md` as one line. Agents missed them
because nothing loads `README.md` as instructions, nothing points at the files
that would explain *how* to obey them, and nothing fails when the rule is
broken. The fix is three smaller pieces, not a longer file.

### In AGENTS.md (always loaded, ~12 lines)

- The facts every change depends on: runtime, test runner, formatter, money
  unit, the single write entry point.
- One runnable check command. An agent that can run it gets the answer from the
  tool, not from reading prose.
- Pointers to where the detail lives.

Rules that apply to almost every edit stay. Things that apply to one corner of
the code do not: putting a 200-line style guide in the always-loaded file makes
the important five lines invisible.

### Left out of AGENTS.md

- Style guide detail (naming, docstrings, import order): `ruff` config enforces
  it, or it is not enforced and does not belong in prose.
- Schema, migrations, store API shape, money-handling rationale: loaded on
  demand from `docs/architecture.md` and `docs/decisions/` when the task touches
  them.
- Anything that already lives in a tool config (`pyproject.toml`: Python
  version, ruff rules, pytest options). Do not restate it; a second copy drifts.
- History, dates, "do not use X any more". The code and its lint rule show the
  current state.

### Loads on demand

- `docs/architecture.md` — layout, the store write path, data flow.
- `docs/decisions/*.md` — one short record per choice that is not obvious from
  code (why integer cents, why one write entry point).
- `README.md` — human entry point, not agent context.

Each is referenced from AGENTS.md by one line saying when to read it, so the
agent follows the pointer instead of guessing.

### Keeping it small

1. **Cap the file.** Target 25 lines; if a rule needs more, it goes in a linked
   doc or into a tool. Check the line count in CI or a review checklist.
2. **Prefer a failing tool to a sentence.** `ruff`, a pytest test asserting the
   store is the only module that imports the DB driver (a small import-lint or
   AST test), and CI running the check command. A rule that cannot be a tool
   keeps a one-line mention in AGENTS.md; one that can be a tool leaves
   AGENTS.md entirely.
3. **One source per fact.** AGENTS.md cites `pyproject.toml` and `docs/`
   rather than repeating them. Update the owner, not the copy.
4. **Review on change.** When a rule is added, ask which existing line it
   replaces; the file is an allowlist, not an append log.
5. **Same file for every agent.** One AGENTS.md, symlinked or read by other
   harnesses, so there is no second stale copy.
