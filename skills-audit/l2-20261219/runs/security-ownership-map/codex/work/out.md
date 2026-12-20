# Security ownership map

**The bus factor for `src/auth/` is 2 by distinct Git authors, but just 1 departure would leave a file without a recorded author.** Alice and Bob both changed `tokens.py`. Only Alice changed `login.py`. To reduce that dependency, have a second maintainer review the login flow and take the lead on its next change.

## File ownership

Each commit counts once per file it changes, including file creation. The author with the most touches leads for that file. Equal counts indicate shared ownership.

| File                 | Alice | Bob | Historical owner    | Bus factor |
| -------------------- | ----: | --: | ------------------- | ---------: |
| `README.md`          |     1 |   0 | Alice               |          1 |
| `src/auth/login.py`  |     2 |   0 | Alice               |          1 |
| `src/auth/tokens.py` |     1 |   1 | Alice and Bob (tie) |          2 |

Alice accounts for 3 of 4 auth touches (75%) and Bob for 1 of 4 (25%). Alice created both files in `9c115ec` and updated `login.py` in `5789c59`. Bob updated `tokens.py` in `d7fe505`.

## Scope and evidence

The analysis covers all 3 commits reachable from `main` at `d7fe505` on 2026-12-19. Merge and Dependabot filters excluded zero commits. The bus factor counts distinct author emails within each file or directory. This short history establishes authorship only. It cannot confirm review activity, formal responsibility or the ability to take over maintenance.

## Graph exports

The [CSV people](ownership/people.csv) and [CSV files](ownership/files.csv) join through [CSV edges](ownership/edges.csv) on `person_id` and `file_id`. The [JSON graph](ownership/ownership.graph.json) contains the same 2 people, 3 files and 4 distinct person–file pairs. The sum of the edge weights is 5 touches, including the README.

The [security summary](ownership/summary.json) records both auth measures. Only the initial commit changed multiple files. No pair met the two-commit threshold, so the [co-change CSV](ownership/cochange_edges.csv) contains only its header. The [file groups](ownership/communities.json) reflect shared authorship.
