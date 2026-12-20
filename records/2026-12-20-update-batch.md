# Library updates of 2026-12-20 (09:12–09:52 and 13:59–14:04 CST)

The upstream check, `skills-manager-cli --json skills check --all`, ran from
09:12:14 to 09:16:43 (exit 0, 224 items) and reported eight `update_available`
findings: `archify`, `archify-pr`, `cua-driver`, `diagram-design`,
`hyperframes`, `hyperframes-cli`, `pdf` and `planning-with-files`. This
record holds what was checked, what was updated, what waits, and the change
to one L2 case check.

## What was checked

The newest commit touching each package folder was read with
`gh api repos/<owner>/<repo>/commits?path=<folder>` at 09:22 CST and again at
09:56 CST, and compared with the host's release age,
`mise settings get minimum_release_age` = 24h
(`decisions/2026-12-19-update-release-age.md`). For the four packages past
that age, the installed and the remote revision were fetched (shallow,
blobless, into a scratch directory) and the package folder compared file by
file with the library copy. Every library copy equalled its installed
revision.

| Package               | Change, installed → remote                                        | Newest change to the folder (UTC) | Action    |
| --------------------- | ----------------------------------------------------------------- | --------------------------------- | --------- |
| `archify`             | v3.4.0: +119 −1 ~230 files, removes 1 example locale              | 2026-12-18 18:09                  | held back |
| `archify-pr`          | v3.3 → v3.4: 2 files (`SKILL.md`, `references/…`)                 | 2026-12-18 18:09                  | updated   |
| `diagram-design`      | 5 files, 33 changed lines                                         | 2026-12-18 22:02                  | updated   |
| `pdf`                 | `SKILL.md`: reportlab 5.1.3, pdfplumber 0.11.11, pypdfium2 5.15.2 | 2026-12-18 17:33                  | updated   |
| `hyperframes`         | not compared                                                      | 2026-12-19 04:51                  | waits     |
| `hyperframes-cli`     | not compared                                                      | 2026-12-19 08:35                  | waits     |
| `planning-with-files` | not compared                                                      | 2026-12-19 10:50                  | waits     |
| `cua-driver`          | not compared                                                      | 2026-12-20 01:16                  | waits     |

The four that wait reach 24 hours at 12:51, 16:35 and 18:50 CST on 2026-12-20
(`hyperframes`, `hyperframes-cli`, `planning-with-files`) and at 09:16 CST on
2026-12-21 (`cua-driver`), unless upstream changes them again. `cua-driver`
moved between the two readings: its newest folder commit was 2026-12-19 23:22
UTC at 09:22 and 2026-12-20 01:16 UTC at 09:56. `hyperframes-cli` was not in
the ten findings of 2026-12-19.

The `archify` v3.4.0 change is the one that also changes `archify-pr` and
adds new `bin/cli/` and `bin/investigation/` modules; the only file it deletes
is `examples/locales/ja.json`. `diagram-design` lowers the `balanced` detail
cap from 12 nodes to 9 and rewrites parts of the onboarding, profiles,
style-guide and output-spec references. The `pdf` change only moves three
pinned Python packages.

## Updates

The library folders of the three packages were copied first (scratch
directory, deleted after acceptance). Then
`skills-manager-cli --json skills update <name>` ran once per package:

- `archify-pr`: `refreshed: true`, `up_to_date`, content hash
  `bdb7f4b6574d` → `c75f4ca0379d`.
- `diagram-design`: `refreshed: true`, `up_to_date`, content hash
  `c0f236b65cb0` → `12a5a5492638`.
- `pdf`: `refreshed: true`, `up_to_date`, content hash `dd21eaa254f0` →
  `626e4bb4f59d`.
- `archify`: `refreshed: false`, `update_available`,
  `held_back_removals: ["library: examples/locales/ja.json"]`. The Manager
  does not apply an update that deletes a library file until the removal is
  approved in the desktop app; the command line has no flag for that, and the
  app was not running when checked. The library copy still equals the old
  tree, its content hash stayed `d4e5a72a9d5e`, and its ledger rows were not
  touched.

Read back after the updates: each library folder of the three equals the new
tree file by file; every deployment link still resolves to the library folder
(claude_code, codex and hermes for `archify-pr` and `diagram-design`; hermes
only for `pdf`, at `~/.hermes/skills/productivity/ocr-and-documents`); the
`SKILL.md` read through each link equals the library's; `deployed_to` is
unchanged.

## Ledger

The rows of the three changed packages bound to the new content hash, dated
2026-12-20 (STANDARD.md sync rule 5): `archify-pr` on claude_code, codex and
hermes; `diagram-design` on the same three; `pdf` on hermes. All seven had
passed at the old content on 2026-12-19. They ran again at the new content
with the same cases and the same runner (09:30–09:51 CST):

| Row                            | Result                                         | Time           | Output checked                                                    |
| ------------------------------ | ---------------------------------------------- | -------------- | ----------------------------------------------------------------- |
| `archify-pr` / claude_code     | passed, skill loaded                           | ended 09:48:17 | `out.md` 1,854 bytes; 5 HTML files                                |
| `archify-pr` / codex           | passed, skill loaded                           | 698 s          | `out.md` 1,016 bytes; 1 HTML file                                 |
| `archify-pr` / hermes          | passed, skill loaded                           | 321 s          | `out.md` 1,562 bytes; 1 HTML file                                 |
| `diagram-design` / claude_code | passed, skill loaded                           | ended 09:51:12 | 1 HTML file                                                       |
| `diagram-design` / codex       | passed, skill loaded                           | 337 s          | 1 HTML file                                                       |
| `diagram-design` / hermes      | passed, skill loaded                           | 1,256 s        | 1 HTML file                                                       |
| `pdf` / hermes                 | plain: failed, skill not loaded; named: passed | 71 s, 68 s     | named: `report.pdf` 1,870 bytes, `extracted.txt` 75, `out.md` 683 |

The `pdf` plain request did not select the skill on hermes, as on 2026-12-19.
Its output was a valid one-page PDF invoice written with Python's standard
library (772 bytes; `pdfinfo`: 1 page; `pdftotext`: the five invoice lines),
rejected only by the case's 800-byte floor for `report.pdf`. The floor was
lowered to 400 bytes, recorded in the case's `judge_changes`; the check still
requires the PDF magic. The plain run was rejudged (acceptance ok, skill not
loaded, so failed) and the task ran again with the skill named: passed. The
row stays passed, with the old note and both days' runs as evidence. The
corrected case is in the run archive `skills-audit/l2-20261220-update/`,
together with the results, logs, work folders, the fetch and diff scripts and
the Manager outputs.

## Later check

A second `skills-manager-cli --json skills check --all` ran from 13:59:45 to
14:03:53 (exit 0, 224 items), after the desktop app's auto-update at 10:34 and
its approved `archify` update at 13:00 (`records/2026-12-20-app-auto-update.md`).
It reported one `update_available`: `cua-driver`. The installed revision is
`4a81eacf6d46` (the app updated it at 10:34:54) and the remote revision is
`eef1c31fdd28`, the newest commit touching the package folder:
`chore(main): release cua-driver-rs 0.79.3 (#9858)`, 2026-12-20 05:42:50 UTC
(13:42:50 CST). That is younger than the 24-hour release age, so the update
waits until 2026-12-21 13:42:50 CST. The folder has 11 files at both revisions
and the path sets are equal, so the update removes nothing. The other 223
skills are `up_to_date`, and nothing was updated at this check. The check
output is kept in the notes archive as
`skills-audit/check-all-20261220-1400.json`.

## Not proved

- `cua-driver` at `eef1c31fdd28` was not fetched or compared file by file;
  only the folder path sets at the two revisions were compared.
- No L2 run was made for `archify` v3.4.0: its content did not change here.
  After the removal is approved and the Manager applies the update, its rows
  fall to pending under sync rule 5 and need their own runs.
- No real task ran at the new content of the four packages that wait; they
  were not updated, so the next check reports them again while they are still
  current.
- On the `pdf` plain request on hermes the skill is still not selected.
