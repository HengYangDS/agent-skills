# Local history backup and restore check

## What was backed up

Repository: `/private/tmp/l2-20261219/runs/git-history-backup/hermes/work`
No remotes configured. Local refs before backup:

- `refs/heads/main` -> 77c8fe7c4fd9c61d9c9a620342ff30b4462a2b44
- `refs/heads/experiment` -> d4c107a7801c818a94118aa8a4ce854e475a6bf0
- `refs/stash` -> 51dbdb3554d19e353a0df971f9b66af6e574aba3 (stash "WIP on main: 77c8fe7 v1",
  with untracked file `wip.py` in its third parent a817977)

Bundle: `backups/local-history.bundle` (1.3 KB, 3 refs, complete history, 5 commits total).

`git bundle create` does not accept `refs/stash`, so a temporary ref was pointed at the
stash commit, bundled as `refs/backup/stash`, and the temporary ref was deleted afterwards.

## Commands

```bash
cd /private/tmp/l2-20261219/runs/git-history-backup/hermes/work
mkdir -p backups verify
git update-ref refs/backup/stash refs/stash
git bundle create backups/local-history.bundle --branches --tags refs/backup/stash --not --remotes
git bundle verify backups/local-history.bundle
git bundle list-heads backups/local-history.bundle
git update-ref -d refs/backup/stash

git clone -q backups/local-history.bundle verify/clone
git -C verify/clone fetch -q origin '+refs/heads/*:refs/remotes/bundle/*' '+refs/backup/stash:refs/backup/stash'

git for-each-ref --format='%(objectname) %(refname)' refs/heads refs/stash
git -C verify/clone for-each-ref --format='%(objectname) %(refname)' refs/remotes/bundle refs/backup/stash
for b in main experiment; do
  a=$(git rev-parse refs/heads/$b); c=$(git -C verify/clone rev-parse refs/remotes/bundle/$b)
  [ "$a" = "$c" ] && echo "$b OK $a" || echo "$b MISMATCH $a $c"
done
diff <(git rev-list --branches refs/stash | sort) \
     <(git -C verify/clone rev-list --remotes=bundle refs/backup/stash | sort)
git -C verify/clone show refs/backup/stash^3:wip.py
```

## What was verified

- `git bundle verify`: "The bundle contains these 3 refs ... The bundle records a complete history."
- Bundle heads: `refs/heads/experiment` d4c107a, `refs/heads/main` 77c8fe7, `refs/backup/stash` 51dbdb3.
- After cloning the bundle into `verify/clone` and fetching all heads plus the stash ref:
  - `main` tip identical: 77c8fe7c4fd9c61d9c9a620342ff30b4462a2b44
  - `experiment` tip identical: d4c107a7801c818a94118aa8a4ce854e475a6bf0
  - Commit set difference between source (`--branches refs/stash`) and restored
    (`--remotes=bundle refs/backup/stash`) is empty (5 commits on both sides).
  - The stash's untracked file is recoverable: `refs/backup/stash^3:wip.py` prints `print("wip")`.

## Notes

- `backups/local-history.bundle` and `verify/clone` are untracked inside the repository and
  are not part of the bundle themselves.
- The temporary ref `refs/backup/stash` was removed from the source repository; the stash
  itself (`refs/stash`) is unchanged.
