# Shop commits

[shop-fixes.bundle](./shop-fixes.bundle) contains two commits on `shop-fixes`, based on `765b3e1`. The sandbox allowed only read access to this checkout’s `.git` directory, so I made the commits in a temporary clone. The original `main` still points to `765b3e1`, with both edits unstaged.

- `d288f55` · `shop/pricing.py` — `apply_discount` previously returned the full amount. It now applies the requested percentage and rounds the result to two decimal places.
- `560e545` · `README.md` — Corrected “Order helprs.” to “Order helpers.” Keeping the typo fix separate lets reviewers accept or revert it independently of the pricing change.

Both commits contain exactly one file change. The local debug log, `debug.log`, remains untracked. The bundle and this report are also untracked.

## Verification

Four discount checks passed, including zero discount, a partial discount, rounding (15% off 19.99 gives 16.99), and a full discount. Ruff, Prettier, `git diff --check`, and `git bundle verify` passed. The repository has no test suite.

## Import into this checkout

Run the following from the repository root with write access to `.git`. The commands check the branch, base commit, empty staging area, bundle tip, and tracked file contents before staging the two edits. I tested this fast-forward in a second clone with the same edits and an untracked placeholder log. Both tracked files matched the originals byte for byte afterward.

```sh
test "$(git symbolic-ref --short HEAD)" = main &&
test "$(git rev-parse HEAD)" = 765b3e13ec7c1e31fac91f955ff83a49cc5ad4b7 &&
git diff --cached --quiet &&
git fetch ./shop-fixes.bundle refs/heads/shop-fixes &&
test "$(git rev-parse FETCH_HEAD)" = 560e5458e2667b17cb69af0befb09a9dc532183c &&
git diff --quiet FETCH_HEAD -- &&
git add -- README.md shop/pricing.py &&
git merge --ff-only FETCH_HEAD
```
