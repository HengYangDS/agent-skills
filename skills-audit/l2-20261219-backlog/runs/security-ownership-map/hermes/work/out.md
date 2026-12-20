# Security Ownership Map

Generated from git history (3 commits, 2026-12-19, author identity, merges excluded).

## Ownership by file

| File | Owners (touches) | Bus factor | Sensitivity |
| --- | --- | --- | --- |
| `src/auth/login.py` | Alice 2 (100%) | 1 | auth (1.00) |
| `src/auth/tokens.py` | Alice 1 (50%), Bob 1 (50%) | 2 | auth (1.00) |
| `README.md` | Alice 1 (100%) | 1 | none |

## People

| Person | Commits | Touches | Sensitive touches | Control |
| --- | --- | --- | --- | --- |
| Alice <alice@example.com> | 2 | 4 | 3 | 75% of auth code |
| Bob <bob@example.com> | 1 | 1 | 1 | 25% of auth code (tokens.py only) |

## Bus factor for `src/auth/`

**Bus factor: 1.** Alice is the single point of failure: she alone covers 75% of the
auth code (3 of 4 file touches) and is the sole contributor to `src/auth/login.py`
(per-file bus factor 1). `src/auth/tokens.py` on its own has bus factor 2 (Alice and
Bob each touched it once). Losing Alice leaves login logic with no maintainer and
tokens half-owned. `src/auth/login.py` is the sensitive hotspot in `summary.json`.

## Risk findings

- **Hidden owner**: Alice controls 75% of auth code.
- **Bus-factor hotspot**: `src/auth/login.py` (bus factor 1, last touched 2026-12-19).
- **Orphaned sensitive code**: none (the repository is one day old).
- **Co-change clusters**: no pairs met the minimum of 2 shared commits; the whole repo
  forms one community with Alice and Bob as maintainers.

## Artifacts in `ownership/`

- `people.csv`, `files.csv`, `edges.csv` — ownership bipartite graph (nodes and touches).
- `cochange_edges.csv` — file co-change edges (empty; no pair co-changed twice).
- `ownership.graph.json` — full graph in node-link JSON with communities and maintainers.
- `communities.json`, `summary.json`, `commits.jsonl` — supporting data.
