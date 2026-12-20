# Context setup for this repository

## Proposed AGENTS.md

```markdown
# AGENTS.md

Shop service.

## Conventions (non-negotiable)

- Python 3.12.
- Money is integer cents everywhere: arguments, return values, columns, JSON. Never float, never Decimal, never a formatted amount.
- Every DB write goes through `shop/store.py`. No other module writes to the database.
- Tests use pytest; lint and format use ruff.

## Commands

- `pytest`
- `ruff check .` / `ruff format .`

## Before you change a file

Read that file and the test beside it first. When you write to the database, read `shop/store.py` and call it; do not copy its code.
```

## Explanation

### What goes in, and why

Only rules an agent would otherwise get wrong and cannot infer from the code. Here that is the four
items already in `README.md`: Python 3.12, pytest, ruff, integer-cent money, and
`shop/store.py` as the single write path. They sit in `AGENTS.md` because that is the file every
coding agent loads without being asked; a convention that lives only in a 117-byte `README.md`
is one the agent has to remember to open, which is the failure being fixed.

The two money and write-path rules are written as positive contracts ("integer cents everywhere",
"every write goes through store.py") rather than as bans, so the agent has one thing to do, not a
list to avoid.

Once this file exists, the convention line in `README.md` should become a single pointer to
`AGENTS.md`; leaving both is a second source that will drift.

### What is left out

- **The file tree and module descriptions** — discoverable with `ls`; a copy here goes stale.
- **API docs, ruff settings, CI config** — the tools hold these; duplicating them creates a second
  authority that disagrees with the real one.
- **Generic advice** ("write tests", "keep functions small", "don't commit secrets") — true in every
  repo, so it adds tokens and noise rather than signal.
- **Code examples** — with one 9-line file there is no house pattern yet. The pattern is
  `shop/store.py`; point at it instead of pasting it.
- **History, decisions, style essays** — belong in the repo's docs or decision records, read when
  relevant.
- **Anything a check can enforce.** A rule ruff or pytest already fails on should be enforced
  there, not written here where the model can ignore it. Keep `AGENTS.md` for what no tool checks:
  "cents not floats" and "write only through store.py" can stay until a test asserts them.

### What loads on demand

| When the task is… | Read |
| --- | --- |
| Editing any file | that file and its test |
| Touching storage or a write path | `shop/store.py` |
| Touching money | the call site and its test; confirm cents at the boundary |
| Lint/format questions | `pyproject.toml` / ruff config when one exists, not prose |
| Something unclear in the rules | `README.md`, then ask |

The agent pulls these per task, so they cost nothing until relevant. `AGENTS.md` stays the only
always-loaded text.

### Keeping it small

- One screen, roughly under 30 lines. If it no longer fits, something belongs on demand or in a
  tool.
- Every line has to be a rule the agent has been seen to break. Delete a line when the code or a
  check starts enforcing it, or when it stops being violated.
- No fact gets a second home: `AGENTS.md` states the contract, `README.md` points to it, tools
  hold configuration.
- Review it whenever a convention changes — the same change touches the rule once, in one place.
- Verify by watching a fresh session: does it use integer cents, call `shop/store.py`, and run
  pytest/ruff without being told? If yes, the file is done; if not, fix the missing rule, don't add
  more prose.
