# agent-skills

This repository owns the workstation's agent-Skills governance: the standard,
the deployment intent, the checks that compare them with the four harnesses,
and dated records. It owns no skill package and no live deployment state.

## What lives here

- `STANDARD.md` — the source-and-sync standard; the only copy. The notes
  repository's `skills.md` is a pointer here.
- `intent.toml` — managed harnesses (the consistency check reads them from
  here), the symmetric default, and recorded exceptions. Tools validate the
  exceptions; they are not evaluated yet.
- `tools/` — `skills-consistency.py` with its config `skills-consistency.json`,
  the opencode allowlist generator `derive-opencode-allowlist.py`, the intent
  validator `intent.py`, the derived roster `roster.py`, and their tests.
- `records/` — dated inventory snapshots and retrospective conclusions.
- `decisions/` — decisions that change the standard or the intent.
- `evals/` — evaluation definitions and results per package, harness and revision.

Not owned here: skill packages live in `personal-agent-skills` (Owned) or with
their upstream publishers through the Skills Manager library; live deployment
state lives in Skills Manager's database; each harness's native configuration
is its own. Do not copy a fact another owner holds.

## Checks

Run with Python 3.11 or later (`python3` on PATH):

    python3 -I -B -m unittest discover -s tools -p 'test_*.py'

The daily audit runs `~/.local/libexec/agent/skills-consistency.py`, a link to
`tools/skills-consistency.py` here, with `/usr/bin/python3` (3.9), so keep that
script compatible with Python 3.9. It reads `skills-consistency.json` from the
directory its resolved path is in and `intent.toml` from the repository root.

`derive-opencode-allowlist.py` prints what it would change in opencode's
`permission.skill` and writes only with `--apply`. Never hand-edit that allowlist.

`roster.py` is read-only: it joins the Skills Manager library, lineage records
and the evidence ledger and prints one row per package, or one package's
details (`roster.py <name>`, `--harness`, `--json`, or `just roster *args`).
The ledger's `revision` is the package's `content_hash`, not `source_revision`;
a Manager check advances `source_revision` without changing content.

`skills-consistency.py` also compares what the Manager deploys to codex and
hermes with those harnesses' own skill lists (`codex debug prompt-input`,
`hermes skills list --enabled-only`) and reports `native_missing`. It reads no
such list from Claude Code, which has none, or from opencode, whose list is
not stable enough to judge by; `records/2026-12-18-stage3.md` has the readings.
