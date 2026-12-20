# Skills Manager app auto-update of 2026-12-20 (10:34–10:35 CST)

The Skills Manager desktop app was opened at 10:34:33 so the owner could
approve the removal in `archify` v3.4.0. Opening it spawned its skill
auto-updater (app log: `skill auto-updater spawned`), and in that round it
updated four of the five waiting packages and held `archify` back twice;
after the owner approved the removal in the app it applied `archify` at
13:00:05. `decisions/2026-12-19-update-release-age.md` records that the app
still applies updates by itself; the 24-hour age binds this session's updates
only. This record covers the app's round, the ledger rows it invalidated, and
their new L2 runs.

## What the app did

The app's audit log (`audit_log` rows 6407–6412) and the library database
show this, all on 2026-12-20 CST:

| Package               | Revision before → after         | Content hash after | Update recorded | 24h age reached (CST) |
| --------------------- | ------------------------------- | ------------------ | --------------- | --------------------- |
| `archify`             | `9b6e48080b06` → `7b8bf79125ce` | `a6db1719932f`     | 13:00:05        | passed                |
| `cua-driver`          | `ff0f491ec7f3` → `4a81eacf6d46` | `8fc2326670ac`     | 10:34:56        | 2026-12-21 09:16      |
| `hyperframes`         | `411984edfa25` → `d48f4622f225` | `2ec649e20cfc`     | 10:35:02        | 2026-12-20 12:51      |
| `hyperframes-cli`     | `8d24abc28739` → `d48f4622f225` | `05113ef90b22`     | 10:35:10        | 2026-12-20 16:35      |
| `planning-with-files` | `fb3ac8023db1` → `3cc19dff5008` | `d01fbb850e38`     | 10:35:15        | 2026-12-20 18:50      |

The 24-hour times are the ones in `records/2026-12-20-update-batch.md`, from
each folder's newest upstream commit (UTC) read at 09:56. After the update
each package's `update_status` reads `up_to_date` and `source_revision` equals
`remote_revision`. The library's own repository committed and pushed the
change as `2624813` ("auto backup", 42 files changed, 10:36:09–10:36:16).

`archify` stayed at its old content hash `d4e5a72a9d5e`, `update_available`,
with `held_back_removals: ["library: examples/locales/ja.json"]`. It was held
back at 10:34:51 (row 6407) and 10:35:39 (row 6412). The command line
returned the same hold at 10:25:53, 10:27, 10:39:58, 10:41 and 10:44:56. The
owner reported approving the removal at about 10:05 and 10:39, but nothing
reached the app: no audit row after 6412, no log line after 10:36:16, and no
approval entry in its WebView storage; at 12:41 there was still no record.
At 12:59:26 and 12:59:56 the app held it back twice more (rows 6413 and
6414), then applied it at 13:00:05 (row 6415): revision `9b6e48080b06` →
`7b8bf79125ce`, content hash `d4e5a72a9d5e` → `a6db1719932f`, `up_to_date`.
The app synced its backup at 13:00:34 (row 6416, snapshot tag
`sm-v-20261220-050023-6ce2801`). The library folder now holds 789 files; their
relative paths equal the upstream tree at `7b8bf79125ce` under `archify/`,
`examples/locales/ja.json` is gone, `SKILL.md` reads version 3.4, and the
claude_code, codex and hermes links each resolve to it with the same
`SKILL.md` bytes.

## Ledger

Under STANDARD.md sync rule 5 the twelve rows of the four updated packages
(claude_code, codex and hermes each) fell from passed to pending at the new
content hash, dated 2026-12-20, keeping their 2026-12-19 evidence. They ran
again at the new content with the same cases and the same runner
(12:19–12:40 CST):

| Row                                 | Result                                         | Time           | Output checked                                                                       |
| ----------------------------------- | ---------------------------------------------- | -------------- | ------------------------------------------------------------------------------------ |
| `cua-driver` / claude_code          | passed, skill loaded                           | ended 12:26:26 | `out.md` 7,953 bytes                                                                 |
| `cua-driver` / codex                | passed, skill loaded                           | 101 s          | `out.md` 400 bytes                                                                   |
| `cua-driver` / hermes               | passed, skill loaded                           | 231 s          | `out.md` 2,060 bytes                                                                 |
| `hyperframes` / claude_code         | passed, skill loaded                           | ended 12:25:00 | `out.md` 2,858 bytes; 1 HTML file                                                    |
| `hyperframes` / codex               | passed, skill loaded                           | 391 s          | `out.md` 642 bytes; 2 HTML files                                                     |
| `hyperframes` / hermes              | plain: failed, skill not loaded; named: passed | 86 s, 450 s    | plain: `out.md` 1,060 bytes; named: `out.md` 3,086 bytes; 1 HTML file                |
| `hyperframes-cli` / claude_code     | passed, skill loaded                           | ended 12:24:42 | `out.md` 4,362 bytes; 7 files under `q4-card/`                                       |
| `hyperframes-cli` / codex           | passed, skill loaded                           | 399 s          | `out.md` 2,765 bytes; 7 files under `q4-card/`                                       |
| `hyperframes-cli` / hermes          | passed, skill loaded                           | 90 s           | `out.md` 1,953 bytes; 7 files under `q4-card/`                                       |
| `planning-with-files` / claude_code | passed, skill loaded                           | ended 12:22:58 | `task_plan.md` 1,923, `findings.md` 1,492, `progress.md` 2,938, `out.md` 1,167 bytes |
| `planning-with-files` / codex       | passed, skill loaded                           | 341 s          | `task_plan.md` 1,375, `findings.md` 1,336, `progress.md` 1,493, `out.md` 842 bytes   |
| `planning-with-files` / hermes      | passed, skill loaded                           | 121 s          | `task_plan.md` 1,098, `findings.md` 853, `progress.md` 1,315, `out.md` 498 bytes     |

The `hyperframes` plain request on hermes did not select the skill, as on
2026-12-19; the run with the skill named passed. The row is passed, with both
days' plain and named results as evidence. The claude_code runs were fresh
subagents given the case prompt; each transcript was judged with the same
`judge-claude` command as before. All twelve rows are passed with the note
"passed at the earlier content on 2026-12-19 and again after the update on
2026-12-20". The results, logs, work folders, runner and Claude Code transcript
map are in `skills-audit/l2-20261220-app-update/`, with the consistency check
output in `check.json`.

The three `archify` rows fell to pending at content hash `a6db1719932f` at
13:39, dated 2026-12-20, keeping their 2026-12-19 evidence, and ran again
from 13:39 to 13:45 CST:

| Row                     | Result               | Time           | Output checked                              |
| ----------------------- | -------------------- | -------------- | ------------------------------------------- |
| `archify` / claude_code | passed, skill loaded | ended 13:41:06 | `web-app.html` 1,205,388 bytes              |
| `archify` / codex       | passed, skill loaded | 322 s          | `architecture.html` 1,206,300 bytes         |
| `archify` / hermes      | passed, skill loaded | 68 s           | `payment-architecture.html` 1,207,465 bytes |

All three rows are passed with the same note. Their results, logs, work
folders, runner and Claude Code transcript map are in
`skills-audit/l2-20261220-archify-update/`, with the consistency check output
in `check.json`.

## Not proved

- For `archify`, the library folder's path set was compared equal to its
  upstream tree and `SKILL.md` bytes were compared through each link; the
  other 788 files' contents were not byte-compared.
- No library copy of the four packages updated at 10:34 was compared with its
  upstream tree. The Manager recorded `source_revision` equal to
  `remote_revision` and "content changed", and the library backup commit
  `2624813` holds the result.
- On the `hyperframes` plain request on hermes the skill is still not
  selected.
