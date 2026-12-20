# Security ownership map

Built from this repository's full git history (3 commits, 2 authors, 3 files) with the
`security-ownership-map` skill's `run_ownership_map.py`, using its defaults: author identity,
author date, merges excluded, default sensitivity rules (`**/auth/**` tagged `auth`). All three
commits carry the same author date, 2026-12-19 11:55:36 +08:00.

## Who owns which files

Touches count one per file per commit.

| File                 | Alice | Bob | Bus factor | Tag  |
| -------------------- | ----- | --- | ---------- | ---- |
| `src/auth/login.py`  | 2     | 0   | 1          | auth |
| `src/auth/tokens.py` | 1     | 1   | 2          | auth |
| `README.md`          | 1     | 0   | 1          | none |

- Alice (`alice@example.com`): 2 commits, 4 touches, 3 of them on auth code. She created all three
  files and is the only author of `src/auth/login.py`.
- Bob (`bob@example.com`): 1 commit, 1 touch, on `src/auth/tokens.py`.

## Bus factor for `src/auth/`

- Per file, as the skill defines it (distinct authors): `login.py` is 1, `tokens.py` is 2.
- For the directory as a whole there are 2 distinct authors, so by the same definition its bus factor
  is 2. That figure hides the risk: Alice holds 3 of the 4 auth touches (75%), so one person covers
  more than half of the directory, and `login.py` has no second author at all.
- Findings in `ownership/summary.json`:
  - `bus_factor_hotspots`: `src/auth/login.py` (bus factor 1, top owner Alice).
  - `hidden_owners`: Alice controls 75% of auth code (threshold 50%).
  - `orphaned_sensitive_code`: empty. Nothing is older than the 365-day stale window.

## Exported graph (`ownership/`)

| File                   | Contents                                                                  |
| ---------------------- | ------------------------------------------------------------------------- |
| `people.csv`           | Person nodes, with commit and touch counts and timezone (+08:00 for both) |
| `files.csv`            | File nodes, with bus factor and sensitivity tags                          |
| `edges.csv`            | Person-to-file edges (4 pairs), with touches and recency weight           |
| `cochange_edges.csv`   | File-to-file co-change edges: header only (see below)                     |
| `ownership.graph.json` | NetworkX node-link JSON of the person-file graph, with community data     |
| `communities.json`     | One community of all 3 files; maintainers Alice 80%, Bob 20% of touches   |
| `summary.json`         | Security findings and run parameters                                      |
| `commits.jsonl`        | The 3 commits with their files                                            |

## Limits of this result

- Three commits is too little history for ownership to mean much; the numbers describe this history
  only and say nothing about who reviews the code or holds context outside git.
- No co-change edges: only the first commit touched more than one file, and the skill keeps a pair
  only after 2 shared commits. Because the co-change graph is empty, the skill wrote
  `ownership.graph.json` instead of `cochange.graph.json`.
- `stats.edges` in `summary.json` is 5 while `edges.csv` has 4 rows: the statistic counts
  per-commit file touches, the CSV counts distinct person-file pairs.
- GraphML export was not produced: with `--graphml` the skill's NetworkX GraphML writer fails on a
  list-valued graph attribute, and GraphML was not requested.
- No CODEOWNERS file exists to compare against.

## Reproduce

`networkx` is required. It was installed into a temporary `.deps/` folder for this run and removed
afterwards.

```bash
PYTHONPATH=.deps python3 <skill>/scripts/run_ownership_map.py --repo . --out ownership --emit-commits
```
