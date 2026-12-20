# Context setup for this repository

## Why the agent ignores the conventions

What the repository holds today (read on 2026-12-19): `README.md` and `shop/store.py`, nothing else. Three causes
follow from that.

1. **The conventions are in a file agents do not load by default.** They sit on one line of `README.md`, with no
   reasons. Agents load their rules file (`AGENTS.md`, or `CLAUDE.md` for Claude Code) at session start; a README
   is read only if the agent happens to open it.
2. **The pattern the agent is told to follow does not exist in code.** "Every DB write through shop/store.py", but
   `shop/store.py` is `def save(x): return x`. It writes nothing. An agent asked to persist data finds no write
   path to imitate, so it writes its own database code, which is the wrong pattern you are seeing.
3. **Nothing fails when a rule is broken.** There is no `pyproject.toml`, ruff configuration or test. Prose is the
   only enforcement, and prose loses to the agent's general habits.

The proposed `AGENTS.md` fixes the first cause. The second and third need code changes, listed under "Next steps";
without them the rules file is a request, not a guarantee.

## What goes in AGENTS.md

A line goes in only if it passes all three tests:

- **The agent would get it wrong without it.** Generic Python advice fails this test; the agent already knows it.
- **It applies to almost every task.** Rules for one area load with that area instead (see "On demand").
- **No tool enforces it yet.** Once a check enforces a rule, the line shrinks to the command that runs the check.

That leaves four things:

| Section                | Why it is there                                                                                                                                                                                                                  |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Stack, one line        | Python 3.12, pytest, ruff: stops the agent picking unittest, black or newer syntax.                                                                                                                                              |
| Commands               | Gives the agent a definition of done it can run.                                                                                                                                                                                 |
| Two rules              | The only project-specific conventions in the repository: integer cents, writes through `shop/store.py`. Each carries a reason, because an agent follows a rule it understands more reliably at the edges the rule does not name. |
| Before you change code | Points the agent at the files to read, and tells it to ask instead of inventing a pattern when no example exists. This is the instruction that addresses cause 2 until `store.py` has real code.                                 |

The file is 29 lines. It names no file the agent can find by listing the directory, except `shop/store.py`, which
it must read at a specific moment.

## What is left out, and where it lives instead

| Left out                                                     | Where it lives                                                           |
| ------------------------------------------------------------ | ------------------------------------------------------------------------ |
| Formatting and lint style (line length, imports, quotes)     | ruff configuration; the agent runs `ruff format` and `ruff check`.       |
| General Python practice (typing, naming, error handling)     | Nowhere; the model already has it. Add a line only for a repeated error. |
| A tour of the directory tree                                 | The tree itself; the agent can list it.                                  |
| Area-specific rules, specs, design notes                     | Next to the code they govern, loaded on demand (below).                  |
| History, past mistakes, the reasons behind past decisions    | Git history and decision records, not the always-loaded file.            |
| Boundaries no one has stated (dependencies, schema, secrets) | Added when you name them; I did not invent any.                          |

## What loads on demand

The always-loaded file holds pointers; the content loads when a task needs it. Pointers work in every agent,
because they are instructions to read a file, not a feature of one tool.

| When                                 | The agent loads                                                                                                                                                                                                                                     |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Any change                           | The file it will change and its test (from "Before you change code").                                                                                                                                                                               |
| Any change that persists data        | `shop/store.py`.                                                                                                                                                                                                                                    |
| Work on a feature with a spec        | Only that spec's section, given in the task prompt.                                                                                                                                                                                                 |
| A failing test or lint run           | The failing test's output, not the whole run.                                                                                                                                                                                                       |
| Work inside a future area of `shop/` | That area's own `AGENTS.md`, once one exists. Create it only when the area has a rule the root file does not need. Codex reads `AGENTS.md` files from the repository root down to its working directory; check how your agent handles nested files. |

Nothing beyond that is needed today: the repository has one module.

## How to keep it small

- **Budget: one screen, about 40 lines.** Past that, the agent starts weighing rules against each other and drops
  some. A rule that does not fit replaces a weaker one or moves on demand.
- **Add a line only for a repeated mistake.** One wrong output is a task-prompt correction. The second time the
  same mistake appears, add the rule with its reason.
- **Prefer a check to a line.** When a rule can be enforced by ruff, a type check or a test, add the check and cut
  the prose to the command. A failing check is context the agent cannot skip.
- **One source per fact.** `README.md` and `AGENTS.md` now both state the conventions, and they will drift apart.
  Proposed (not done): replace the README's conventions line with "Conventions: see AGENTS.md."
- **Review when the code changes shape.** When `shop/store.py` gains its real API, check that rule 2 and the
  pointers still describe it.

## Next steps (not done)

These address causes 2 and 3. Each needs a decision from you, so I did not make them.

1. **Give `shop/store.py` its real write path**, or at least one real write function with a docstring. Until it
   exists, rule 2 points the agent at an empty example.
2. **Add `pyproject.toml`** with the Python 3.12 requirement and `[tool.ruff] target-version = "py312"`, so the
   stack line is enforced rather than stated.
3. **Add one test per rule.** For writes: a test that fails if any module other than `shop/store.py` imports the
   database client. For money: a `Cents = NewType("Cents", int)` type on money fields, checked by a type checker.
   Both depend on choices the repository has not made yet (the database client, whether to adopt a type checker).
4. **If your agent is Claude Code**, it reads `CLAUDE.md`, not `AGENTS.md`. A one-line `CLAUDE.md` containing
   `@AGENTS.md` makes it read the same file. Not written here; the task named only `AGENTS.md`.

## Not verified

- The three commands are tool defaults. With no configuration file present, I could not confirm that the repository
  runs them this way or that the tools are installed.
- The reason given for rule 2 ("one code path") restates what the rule achieves. The README gives no reason; if the
  real one is different (transactions, auditing, caching), put it in the rule, because the reason is what lets the
  agent apply the rule correctly.
- Whether your agent is Codex, Claude Code or another tool, and so which file name and nesting behaviour apply.
