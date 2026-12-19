# Library updates of 2026-12-19 (13:40–14:00 CST)

The daily audit of 2026-12-19 09:38 reported ten `update_available`
findings (exit 2) and one accepted entry it suggested deleting,
`update:hindsight-coding-agent*@*`. It handed them to this session. This
record holds what was checked, what was updated, what waits, and the two
changes to the check.

## What was checked

For each package with a git source, the installed and the remote revision
were fetched (shallow, blobless, into a scratch directory) and the package
folder compared file by file with the library copy. Every library copy
equals its installed revision. The newest commit touching each package
folder was read with `gh api repos/<owner>/<repo>/commits?path=<folder>`
at 05:40Z and compared with the host's release age,
`mise settings get minimum_release_age` = 24h
(`decisions/2026-12-19-update-release-age.md`).

| Package                     | Change, installed → remote           | Newest change to the folder (UTC) | Action  |
| --------------------------- | ------------------------------------ | --------------------------------- | ------- |
| `architecture-designer`     | none (only the repository moved)     | 2026-12-07 03:48                  | updated |
| `hyperframes-registry`      | 1 file (`references/templates.md`)   | 2026-12-18 04:41                  | updated |
| `reverse-engineer-anything` | 8 files changed, 1 added (rea 7.2.0) | npm 7.2.0 published 12-17 00:53   | updated |
| `archify`                   | v3.4.0: +119 −1 ~230 files           | 2026-12-18 18:09                  | waits   |
| `archify-pr`                | 2 files                              | 2026-12-18 18:09                  | waits   |
| `cua-driver`                | 3 files                              | 2026-12-18 18:38                  | waits   |
| `diagram-design`            | 5 files                              | 2026-12-18 22:02                  | waits   |
| `hyperframes`               | 1 file (`references/review.md`)      | 2026-12-18 18:25                  | waits   |
| `pdf`                       | `SKILL.md`                           | 2026-12-18 17:33                  | waits   |
| `planning-with-files`       | v3.34.1: +2 ~22 files, hook scripts  | 2026-12-18 23:25                  | waits   |

The seven that wait reach 24 hours between 2026-12-20 01:33 and 07:25 CST,
before the next daily audit at 09:17, unless upstream changes them again.
The Manager updates to the remote head and takes no commit argument, so a
package is updated only when its newest change has aged.

`reverse-engineer-anything` has a local source: the folder inside the
Homebrew-installed npm package `rea-agents` (7.2.0, installed 12-18 16:23,
published 12-17 00:53). It has no remote revision, which the audit printed
as `?`; nothing is missing from its record. The library copy was from rea
7.1.0.

## Updates

The three packages' library folders were copied first (scratch directory,
deleted after acceptance). Then
`skills-manager-cli --json skills update <name>` ran once per package,
started at 13:42:43, 13:42:52 and 13:42:59:

- `architecture-designer`: `refreshed: false`, `up_to_date`; the content
  hash stayed `aaaaded6abd6`, so its three passed L2 rows stand.
- `hyperframes-registry`: `refreshed: true`, `up_to_date`, content hash
  `34b1beca0c1b` → `e37645981564`.
- `reverse-engineer-anything`: `refreshed: true`, `local_only`, content hash
  `152543b18101` → `acf9a99e12d2`.

Read back after the updates: each library folder equals its source file by
file; on claude_code, codex and hermes each deployment is still a link that
resolves to the library folder, and the `SKILL.md` read through it equals the
source's (5,123, 4,761 and 39,009 bytes). `deployed_to` is unchanged
(`claude_code`, `codex`, `hermes` for all three).

## Ledger

The rows of the two changed packages bind to the new content hash, dated
2026-12-19 (STANDARD.md sync rule 5). They were pending and stay pending,
except `reverse-engineer-anything` on hermes, which the L2 batch of the same
day had passed at the old content. That row's task ran again on Hermes at the
new content (13:44–13:48, 231 s, the same case and check as the batch): the
skill loaded and its `out.md` (4,837 bytes) met the check, so the row stays
passed, with both runs as evidence and a `note`. The run records are in the
shared skills-audit folder `l2-20261219-update/`, with the fetch and diff
scripts and the deployment list read before the update.

## Changes to the check

- An accepted `update:<name>@*` entry accepts every revision of a package
  that is deliberately not followed. On a day with no upstream change it
  matched nothing, and the report told the reader to delete it. It is now
  idle, not unseen, while a library package matches its name; the
  Hindsight entry stays, as both library entries still exist.
- A local source's update finding is keyed `<name>@local`, not `<name>@?`.

The change is commit `03ee992`, with a test for each. An independent
reviewer (a fresh agent on a clone, read-only) found three points, all
answered in the next commit: the `local` stand-in had applied to any source
with no remote revision, so a git source would have been keyed `@git`; it
now applies to local sources only, and a git source still prints `@?`; the
test of standing entries gained a non-update `@*` entry that must stay
unseen; and the decision cited this record before it existed in the
repository.

## Not proved

- No real task ran at the new content of `hyperframes-registry`, nor of
  `reverse-engineer-anything` on claude_code and codex; those rows are
  pending.
- The seven waiting packages were not updated, so the next audit reports
  them again; whether they are eligible then depends on upstream activity
  overnight.
