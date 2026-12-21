# Upstream check of 2026-12-21 09:54: two packages wait for the release age

The daily audit's rerun of `skills-consistency.py` at 09:54 CST (exit 2,
「新问题 2，已接受 8」) reported `update_available` for `cua-driver` and
`media-use`. The Manager database (read 09:56) and the newest upstream
commit touching each package folder (read with `gh api` at 09:57) show:

| Package      | Installed revision (content hash) | Remote revision | Newest commit touching the folder (CST)                                                                                          | 24h age reached (CST) | Action |
| ------------ | --------------------------------- | --------------- | -------------------------------------------------------------------------------------------------------------------------------- | --------------------- | ------ |
| `cua-driver` | `86595176d1cc` (`87bd85ab7f3b…`)  | `cac33bb5539d`  | 2026-12-21 08:57:28, `cac33bb5539d` "feat(cua-driver)!: remove deprecated tools, Computer History, and obsolete options (#9903)" | 2026-12-22 08:57:28   | waits  |
| `media-use`  | `c28af4456f7b` (`affc8309aa12…`)  | `a6cbef2a173d`  | 2026-12-21 04:14:42, `a784bad052dd` "fix(cli): export a PNG background plate alongside a still cutout (#10560)"                  | 2026-12-22 04:14:42   | waits  |

The host's release age is `mise settings get minimum_release_age` = 24h. Both
packages are younger than that, so under
`decisions/2026-12-19-update-release-age.md` nothing was updated at this
check; the library stays at the installed revisions and the ledger rows are
unchanged (`cua-driver` on the three harnesses passed at `87bd85ab7f3b` on
2026-12-20; `media-use` on the three harnesses passed at `affc8309aa12` on
2026-12-19).

`media-use` moved from tag `v0.10.49`'s sibling `hyperframes` skills only in
not being pinned: `hyperframes` and `hyperframes-cli` were pinned to
`v0.10.49` at 21:30 on 2026-12-20, while `media-use` stays on `main`.
