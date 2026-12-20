# Python quality bar

Read this before editing. The project owner sets the bar; the author fixes a failing change rather than changing the bar in the same review. Established 2026-12-19.

## Rules

Every row blocks handoff. The limit is inclusive. `Diff` means the comparison below, not a search of the current tree. Run it after each edit and again against the review target before merging.

| Dimension                               | Limit | Check                                                              | Why                                                                                                      |
| --------------------------------------- | ----- | ------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------- |
| Passing tests                           | >= 4  | `PYTHONPATH=. pytest -p check_constraints -q -rs --runxfail tests` | One case exercises `parse(2) == 4` and three exercise the guard. Raise the minimum when the suite grows. |
| Failures, skips or deselections         | <= 0  | Same pytest command                                                | Run the full suite. A skip can leave plain pytest green.                                                 |
| New skip or expected-failure directives | <= 0  | Diff                                                               | Keep conditional and currently inactive skips out too.                                                   |
| Deleted test files, tests or assertions | <= 0  | Diff                                                               | A different passing test cannot replace evidence for an existing behavior.                               |
| New suppressions                        | <= 0  | Diff                                                               | Fix the diagnostic instead of hiding it with `# type: ignore`, `# noqa` or a scanner directive.          |
| New placeholders                        | <= 0  | Diff                                                               | A stub or swallowed error is not an implementation.                                                      |
| Type diagnostics                        | <= 0  | `ty check --error-on-warning .`                                    | Preserve the integer interface of `parse` at both ends.                                                  |
| Python errors and suspect assertions    | <= 0  | `ruff check --isolated --no-cache --select E9,F,PLW0129 .`         | Catch broken names and accidental tuple or string assertions.                                            |
| Secret findings                         | <= 0  | `gitleaks dir --redact --no-banner --ignore-gitleaks-allow .`      | Keep credentials out of source and findings out of logs.                                                 |
| Weakened rules or new exceptions        | <= 0  | Diff                                                               | A feature must meet the accepted policy, not its own revision.                                           |

## Running the checks

From the project root, use Python 3.10+ and one trusted baseline. The diff guard uses only the standard library and, for Git comparisons, the Git CLI. The other checks require pytest, ty, Ruff and Gitleaks on `PATH`.

```sh
python3 check_constraints.py --base origin/main
```

Replace `origin/main` (the default) with the actual target ref. The guard compares its merge base with `HEAD` to the final working tree, including staged, unstaged and non-ignored untracked files. Use a clean checkout of the proposed commit for the merge decision. Without Git history, keep an independent copy of the accepted project outside the working directory **before** editing and run instead:

```sh
python3 check_constraints.py --base-dir ../accepted
```

Exit `0` means the diff passed, `1` reports violations by rule and location, and `2` means the comparison failed. Both nonzero results block. `(base)` marks a location before deletion. Restore a missing base or tool; never substitute the candidate for its baseline. The first adoption needs an owner review because there is no earlier policy to compare.

Run ty and Ruff after Python edits. Before handoff and merge, run all commands in the table, including pytest and Gitleaks. These are separate checks, not subprocesses of the diff guard. `-p check_constraints` makes pytest fail on skips or too few passes. A missing command, failed run or incomplete result blocks. Run tests only on code you trust.

The guard checks `.py` syntax and comments, not examples inside strings. It flags common skip names (`pytest.mark.skip`, `skipif`, `pytest.skip`, `xfail`, unittest equivalents), suppression comments, TODOs, `raise NotImplementedError`, empty functions and empty handlers. It preserves `test_*` functions and their `assert` expressions in `test_*.py` and `*_test.py`. It treats renames and assertion replacements as removals, even when the replacement is stronger. Reviewers still check discovery, indirect skips, helper assertions, semantics and changes to checking tools or configuration.

## Exceptions

None approved. For a necessary exception, open a separate policy review first. Record the rule, path, reason, issue, responsible owner and expiry (within 90 days to force re-evaluation). Only the project owner can approve it. An entry is a review request, not an automatic bypass. Remove it when fixed or expired.

| ID  | Rule | Path | Reason | Issue | Owner | Expires |
| --- | ---- | ---- | ------ | ----- | ----- | ------- |

Keep rule names stable and limits as `>= N` or `<= N`. A tighter number is safe; removing a rule, reversing its direction, relaxing it, changing its check or adding an exception requires separate approval. Review policy and checker changes using the **accepted** copy of the guard against the candidate tree. Never let the proposed checker approve itself.
