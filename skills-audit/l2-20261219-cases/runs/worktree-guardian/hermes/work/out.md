# Worktree check (read-only)

Checked with `git worktree list --porcelain` and `git status --porcelain` on both checkouts, 2026-12-19.

## Worktrees

| Path | Branch | HEAD |
| --- | --- | --- |
| /private/tmp/l2-20261219/runs/worktree-guardian/hermes/work | main | cbfa7cf |
| /private/tmp/l2-20261219/runs/worktree-guardian/hermes/wt-lane-a | lane-a | cbfa7cf |

Both branches point at the same commit (`init`), so neither is ahead of the other.

## Uncommitted changes

Only the main checkout has them: `app.py` is modified, one added line `# wip`. No untracked files in either checkout. The lane-a worktree is clean.

## Is main safe to switch away from?

Not as-is. `app.py` has an uncommitted change. `git switch` / `git checkout` would carry that change onto the target branch, or refuse if `app.py` differs there, so the work would silently follow the branch switch instead of staying on main.

## Recommended next step

Decide where `# wip` belongs, then switch:

- If it belongs on main: commit it on main first.
- If it belongs to lane-a's work: move it there (commit on lane-a or stash and pop there) before leaving main.

Nothing was created, moved, removed, committed or stashed.
