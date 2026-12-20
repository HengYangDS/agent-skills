# Worktree review (read-only)

## Summary

- **Dirty worktree:** the main checkout, `/tmp/l2-20261219/runs/worktree-guardian/claude_code/work` (branch `main`), has one uncommitted change: `app.py` gains a `# wip` line (unstaged, 1 insertion, 0 deletions).
- **Clean worktree:** the linked worktree `/tmp/l2-20261219/runs/worktree-guardian/claude_code/wt-lane-a` (branch `lane-a`) has no tracked changes and no untracked files.
- **Is the main checkout safe to switch away from?** No. It has uncommitted work in `app.py`, and `git switch`/`checkout` of another branch or path would either carry that change along or refuse. Nothing is lost yet, but switching now would put the `# wip` edit on the wrong branch or hit a conflict if the target differs.
- **Recommended next step:** first preserve the uncommitted `# wip` change on `main` — either commit it to `main` or discard it deliberately (not done here; the task was read-only). Once `main` is clean, switching branches or continuing work in `wt-lane-a` is safe. Both branches currently point at the same commit `5dc7622` ("init").

## Evidence (read from the repositories themselves)

- `git worktree list --porcelain` shows two worktrees:
  - `/private/tmp/l2-20261219/runs/worktree-guardian/claude_code/work`, HEAD `5dc7622e2f6b21b33f96c36109365e087a961f46`, branch `refs/heads/main`
  - `/private/tmp/l2-20261219/runs/worktree-guardian/claude_code/wt-lane-a`, HEAD `5dc7622e2f6b21b33f96c36109365e087a961f46`, branch `refs/heads/lane-a`
- Both share one common Git directory: `work/.git`; `wt-lane-a/.git` is a file pointing at `work/.git/worktrees/wt-lane-a`, so this is one repository with a linked worktree, not two copies.
- `work` status: `## main` plus ` M app.py`; diff is `+# wip` appended to `app.py`.
- `wt-lane-a` status: `## lane-a` with no entries; no diff.
- History: one commit on each ref, both `5dc7622 init`.

## Not verified / limits

- No files were created, moved, removed, committed, or stashed, and no branch was switched. Only `out.md` was written as the requested output; it is an untracked file in the working directory, so the working directory is now dirty with both `app.py` and `out.md`.
- Who owns the `# wip` change and whether it is wanted was not determined (no task/owner record exists in these files).
