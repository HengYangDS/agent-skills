# Local history backup and restore check

Repository: `/tmp/l2-20261219/runs/git-history-backup/claude_code/work` (git 2.56.1, run 2026-12-19).

## What needed backing up

Survey, read-only:

```sh
git status --porcelain --ignored --untracked-files=all   # empty: working tree clean
git remote -v                                            # empty: no remote at all
git config --get-regexp '^remote\..*\.promisor$'         # empty: not a partial clone
git worktree list --porcelain                            # one worktree, branch main
git for-each-ref
git log -g --format='%gd %H %gs' refs/stash
git rev-list --count --branches --tags --not --remotes   # 2
git rev-list --branches --tags refs/stash --not --remotes
```

| Ref                  | Tip                                        |
| -------------------- | ------------------------------------------ |
| `refs/heads/main`    | `25cb66072363490176111e6eb38dab6b6b0cee3f` |
| `refs/heads/experiment` | `d1a985b1088b52bdc23d02825f9d7877c72d9c08` |
| `refs/stash` (`stash@{0}`, "WIP on main: 25cb660 v1") | `c99056bf9cea89748f21595e4f935d5540fd1d27` |

No tags. No remote, so all of this history exists only here. The branches reach 2 commits.
The stash adds 3 more: the stash commit, its index commit `502842c` and its
untracked-files commit `3f1e576`, which holds the stashed new file `wip.py`. Total: 5 commits.
`--branches` does not cover the stash, so `refs/stash` is named explicitly. There is only one
stash entry; older entries would exist only in the reflog and would each need their own ref.

## Backup

```sh
mkdir -p backups
git bundle create backups/work.bundle.tmp --branches --tags refs/stash --not --remotes
git bundle verify backups/work.bundle.tmp      # "is okay", "records a complete history"
mv backups/work.bundle.tmp backups/work.bundle
git bundle list-heads backups/work.bundle      # experiment, main, refs/stash
```

`--not --remotes` excludes nothing here (there are no remote refs), so the bundle is
self-contained and has no prerequisites. Manifest `backups/manifest.tsv`:

| commits | bytes | sha256 |
| ------- | ----- | ------ |
| 5 | 1312 | `0eccb319dadf6449cd7f64fe6f88227fa6bad6ff70db03a2183bf7f354112c88` |

## Restore into `verify/`

```sh
git clone backups/work.bundle verify
# a clone fetches only refs/heads/*, so fetch the stash and store it as a real stash entry
git -C verify fetch ../backups/work.bundle 'refs/stash:refs/rec/stash'
git -C verify stash store -m 'WIP on main: 25cb660 v1' refs/rec/stash
git -C verify update-ref -d refs/rec/stash
```

(`fetch` was run with the bundle's absolute path.)

## Verified

| Check | Command | Result |
| ----- | ------- | ------ |
| `main` tip | `rev-parse refs/heads/main` vs `verify: refs/remotes/origin/main` | identical, `25cb660…` |
| `experiment` tip | `rev-parse refs/heads/experiment` vs `verify: refs/remotes/origin/experiment` | identical, `d1a985b…` |
| stash tip | `rev-parse refs/stash` on both sides | identical, `c99056b…` |
| stash entry | `git -C verify stash list` | `stash@{0}: WIP on main: 25cb660 v1` |
| stash content | `diff` of `stash show --include-untracked -p stash@{0}` on both sides | identical (adds `wip.py`) |
| every commit came back | `comm` of sorted `rev-list` sets: source `--branches --tags refs/stash`, verify `--remotes --branches --tags refs/stash` | 5 source, 5 restored, 0 missing, 0 extra |
| objects intact | `git -C verify fsck --full --no-dangling` | no errors |
| source untouched | `for-each-ref`, `stash list` in the source after the run | same 3 refs and tips, stash still present |

Matching commit SHAs mean matching trees and file content, since a SHA covers the whole history
below it.

## Limits

- `verify/` is kept because the task asks for it; it is a scratch clone, and the bundle is the
  backup. `backups/`, `verify/` and `out.md` sit untracked in the repository's working tree.
- Only committed history and the one stash entry are covered. The working tree was clean, so
  there was no uncommitted work to archive.
- The bundle is inside the repository it backs up, so it only becomes a real second copy once it
  is copied off this disk.
