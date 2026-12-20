# Local Git history restore

**Passed on 2026-12-19 at 12:13 UTC+8.** I cloned [history.bundle](backups/history.bundle) into `verify/` and compared both local branches and the single stash with the source. Both checkouts point to `main`. Git verified the bundle as complete, with no prerequisites.

| Source and restored ref | Commit ID in both repositories             |
| ----------------------- | ------------------------------------------ |
| `refs/heads/main`       | `740a3980ff79d8fa29b9cd9a6c08d481f1dffba9` |
| `refs/heads/experiment` | `fe94deb6f57502f3b0538a09ab59adb4fc529e46` |
| `refs/stash`            | `a9c734feb2bc950d95857828a7abde3dc92f605a` |

The two repositories have identical sets of reachable commits and objects. The [manifest](backups/manifest.tsv) counts 2 commits reachable from branches and tags. The stash adds 3 more, for 5 commits in total. With 3 trees and 3 blobs, all 11 objects matched. No refs were excluded.

The bundle is 1,370 bytes. Its SHA-256 is `d7fe82e9864f0a4aa118b87d119d11ba68372a5654e0c70e173cb76d692edaa6`.

## Create the backup

I ran these commands from the repository root in zsh with Git 2.56.1. The examples omit per-command timeouts. The source had one clean worktree, no remotes or tags, and one stash entry. Only the current stash tip is named by `refs/stash`, so this procedure would need extra refs for older entries in a longer stash list.

```sh
set -euo pipefail
umask 077
git worktree list --porcelain
git status --porcelain=v1 --no-renames -uall
git remote
git show-ref --head
git stash list --format='%gd %H %P'
git rev-list --count --branches --tags --not --remotes
git rev-list --count --all

mkdir backups
git -c pack.threads=1 bundle create backups/history.bundle.tmp --all
git bundle verify backups/history.bundle.tmp
diff -u <(git show-ref --head | sort) <(git bundle list-heads backups/history.bundle.tmp | sort)
mv -n backups/history.bundle.tmp backups/history.bundle
root=$(pwd -P)
bundle="$root/backups/history.bundle"
commits=$(git rev-list --count --branches --tags --not --remotes)
bytes=$(wc -c < "$bundle" | tr -d ' ')
digest=$(shasum -a 256 "$bundle" | cut -d' ' -f1)
printf '%s\t%s\t%s\t%s\t%s\n' "${root##*/}" "$commits" "$bytes" "$digest" "$bundle" > backups/manifest.tsv
git bundle verify "$bundle"
```

## Restore from the bundle

Start with an unused `verify/` path. The clone checked out `main` and exposed `experiment` as `origin/experiment`. I created its local branch and fetched the stash explicitly from the bundle. Storing the fetched commit made it available as `stash@{0}`.

```sh
bundle="$(pwd -P)/backups/history.bundle"
git -c pack.threads=1 clone "$bundle" verify
git -C verify remote get-url origin
git -C verify branch --track experiment origin/experiment
git -C verify fetch origin refs/stash
stash_oid=$(git -C verify rev-parse FETCH_HEAD)
git -C verify stash store -m "$(git -C verify log -1 --format=%s FETCH_HEAD)" "$stash_oid"
```

## Compare the restored history and test the stash

All four comparisons produced empty diffs. The integrity check passed. Applying the restored stash created only `wip.py`. Its bytes matched the untracked file in the source stash's third parent. I removed only that test copy, leaving the clone clean and its stash intact.

```sh
set -euo pipefail
test "$(git symbolic-ref HEAD)" = "$(git -C verify symbolic-ref HEAD)"
diff -u <(git for-each-ref --format='%(refname) %(objectname)' refs/heads) \
        <(git -C verify for-each-ref --format='%(refname) %(objectname)' refs/heads)
diff -u <(git stash list --format='%H %gs') <(git -C verify stash list --format='%H %gs')
diff -u <(git rev-list --all | sort) <(git -C verify rev-list --all | sort)
diff -u <(git rev-list --objects --all --no-object-names | sort) \
        <(git -C verify rev-list --objects --all --no-object-names | sort)
git -C verify fsck --full --strict
cmp app.py verify/app.py
test -z "$(git -C verify status --porcelain=v1 -uall)"
test ! -e verify/wip.py
test ! -L verify/wip.py
git -C verify stash apply --index 'stash@{0}'
test "$(git -C verify status --porcelain=v1 -uall)" = '?? wip.py'
test -f verify/wip.py
test ! -L verify/wip.py
cmp <(git show 'refs/stash^3:wip.py') verify/wip.py
unlink verify/wip.py
test -z "$(git -C verify status --porcelain=v1 -uall)"
git -C verify stash list --format='%gd %H'
```

The source branches, index and stash stayed unchanged. The bundle and clone are both inside the source directory. Losing that directory would also lose these copies.
