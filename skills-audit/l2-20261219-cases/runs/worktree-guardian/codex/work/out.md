# Worktree safety check

**Leave `main` on its current branch.** It has uncommitted work. Switching branches in place could carry the edit to another branch or Git could refuse the switch. Changing directories is safe.

`git worktree list --porcelain` and `git status --porcelain=v1 --branch --untracked-files=all` in each checkout showed the following at 00:04 on 2026-12-20 (UTC+8), before this report was written. Both branches pointed to `44bae90`.

| Checkout | Branch | Status |
| --- | --- | --- |
| `work/` (main checkout) | `main` | `app.py` modified, unstaged. `git diff --stat` showed one added line. |
| `../wt-lane-a/` | `lane-a` | Clean, including untracked files. |

**Next step:** To work on `lane-a`, use `cd ../wt-lane-a` from `work/` instead of switching branches. Before switching `main` in place, review `git diff -- app.py` with the change owner and confirm the edit is preserved. This report (`out.md`) is the only new, untracked file from the inspection.
