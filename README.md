# agent-skills

This repository owns the workstation's agent-Skills governance: the source-and-sync standard, the
deployment intent, and the read-only checks that compare them with the live Skills Manager library
and the managed harnesses. It owns no skill package and no live deployment state.

## What lives here

- [governance/standard.md](governance/standard.md): the source-and-sync standard. The notes repository's `skills.md`
  points here.
- `governance/intent.toml`: the managed harnesses, the symmetric default, the pins and the exceptions.
- `tools/`: `skills-consistency.py` and its config, `intent.py`, the derived `roster.py`, and their
  tests.
- `records/` and `decisions/`: dated records and the decisions that change the standard or intent.
- `evals/`: the acceptance ledger `evidence.json` and the evaluation definitions.
- `skills-audit/`: raw L2 run records and logs cited by the ledger and records.

## Running

Use `mise install --locked`, then `mise run test` for the unit suite. `python3 -I -B tools/intent.py
--evaluate --check` and `python3 -I tools/skills-consistency.py` are the two read-only checks;
[AGENTS.md](AGENTS.md) describes every command.

## License

MIT. See [LICENSE](LICENSE).
