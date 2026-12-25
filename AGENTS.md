# agent-skills

Use the installed ETHOS product. Run `ethos status --json` in the target worktree and follow its current result; the version-matched guidance it reports under `governance_context.agent_guidance.path` is the operating contract. OpenSpec owns accepted Change intent and its task progress. Before changing tracked files, obtain a passing current `ethos lane prewrite` decision for the exact root and paths. This file grants no mutation authority, and no host state, projection or visible Work Lane does.

This repository owns the workstation's agent-Skills governance: the standard,
the deployment intent, the checks that compare them with the managed harnesses,
and dated records. It owns no skill package and no live deployment state.

## What lives here

- `governance/standard.md` — the source-and-sync standard; the only copy. The notes
  repository's `skills.md` is a pointer here.
- `governance/intent.toml` — managed harnesses (the consistency check reads them from
  here), the symmetric default, and recorded exceptions. `tools/intent.py
--evaluate` compares them with the live library and lineage scope.
- `tools/` — `skills-consistency.py` with its config `skills-consistency.json`,
  `intent.py` (validator and intent evaluator), the derived roster `roster.py`,
  and their tests.
- `records/` — dated inventory snapshots and retrospective conclusions.
- `decisions/` — decisions that change the standard or the intent.
- `evals/` — evaluation definitions and results per package, harness and revision.
- `skills-audit/` — L2 run records, logs and outputs cited by the evidence ledger and records.

Not owned here: skill packages live in `personal-agent-skills` (Owned) or with
their upstream publishers through the Skills Manager library; live deployment
state lives in Skills Manager's database; each harness's native configuration
is its own. Do not copy a fact another owner holds.

## Checks

Python 3.14 is the declared runtime (`requires-python = ">=3.14,<3.15"` in
`pyproject.toml`). Run the unit suite with `mise run test`:

    python3.14 -I -B -m unittest discover -s tools -p 'test_*.py'

The daily audit runs `~/.local/libexec/agent/skills-consistency.py`, a link to
`tools/skills-consistency.py` here, with `/usr/bin/python3` (3.9) until that
scheduled step is updated to 3.14, so `skills-consistency.py` keeps its line
reader for the `[[exception]]` blocks. It reads `skills-consistency.json` from
the directory its resolved path is in and `governance/intent.toml` from the repository root.

`roster.py` is read-only: it joins the Skills Manager library, lineage records
and the evidence ledger and prints one row per package, or one package's
details (`roster.py <name>`, `--harness`, `--search TERM...` over name,
description and tags, `--json`, or `mise run roster -- *args`; `python3 -I -B tools/roster.py <args>` works too.
The ledger's `revision` is the package's `content_hash`, not `source_revision`;
a Manager check advances `source_revision` without changing content.

`intent.py --evaluate` is read-only (`mise run intent -- --evaluate`, `--json`,
`--provenance DIR`). It expects each library package with a lineage scope on
every managed harness, or only on its `scope_harness` when the scope is bound,
less each recorded exception, and reports missing deployments, deployments the
intent does not expect, unmanaged harnesses, and exceptions that remove
nothing. Open candidates in the evidence ledger, packages without a scope and
bound packages whose `scope_harness` is not managed are counted as not
evaluated. It exits 0 when the report ran, whatever it found; `--json`
requires `--evaluate`. `--check` with `--evaluate` exits 1 while any missing,
unexpected, unmanaged or unused exception remains, so a gate can call it.

`skills-consistency.py` also compares what the Manager deploys to codex and
hermes with those harnesses' own skill lists (`codex debug prompt-input`,
`hermes skills list --enabled-only`) and reports `native_missing`. It reads no
such list from Claude Code, which has none. opencode was withdrawn from the
managed set on 2026-12-18 (`decisions/2026-12-18-withdraw-opencode.md`).
It also reports `intent` findings: it loads `intent.py` and `roster.py` and
calls `intent.evaluate()` on what it already read, so the daily audit carries
the intent check without a second evaluator; on Python 3.9 it reads the
`[[exception]]` blocks with the same line reader it uses for `[[pin]]`, and a
test checks that reader against `tomllib`.
