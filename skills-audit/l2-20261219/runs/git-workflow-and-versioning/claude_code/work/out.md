# What was committed and why

The working tree held two unrelated changes and one stray file. Each change got its own commit, on a new branch
`fix/apply-discount-and-readme-typo` cut from `main` (`6bc15f8 base`), so either can be reviewed or reverted alone.

| Commit    | Message                                       | Files             | Why it stands alone                                                                                                       |
| --------- | --------------------------------------------- | ----------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `973b254` | `fix: apply the percentage in apply_discount` | `shop/pricing.py` | Behavior change: `apply_discount` returned `amount` unchanged; it now returns `round(amount * (1 - percent / 100), 2)`. |
| `0de10e5` | `docs: fix 'helprs' typo in README`           | `README.md`       | Documentation only ("helprs" to "helpers"); no effect on behavior.                                                       |

## Not committed

- `debug.log`: debug output, not source. It stays untracked in the working tree. No `.gitignore` entry was added,
  because none was asked for.
- `out.md`: this report, left untracked.

## Checks

- Before committing, `apply_discount` was called directly: `(100, 10)` gave `90.0`, `(19.99, 0)` gave `19.99`,
  `(50, 100)` gave `0.0`. The repository has no test suite to run.
- Each commit was staged by file name, and `git diff --staged --name-only` showed only that file before it was committed.
- After both commits, `git status` showed only `debug.log` as untracked.
- The repository has no committer identity configured, so the commits use `Claude Code <noreply@anthropic.com>` passed
  on the command line, unsigned; no git configuration was changed.
