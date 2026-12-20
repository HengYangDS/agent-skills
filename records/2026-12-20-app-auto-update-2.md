# Skills Manager app auto-update of 2026-12-20 17:00 (cua-driver, hyperframes-cli)

The Skills Manager app, open since about 16:20 CST, applied two updates
between 16:59:35 and 17:01:03. Its audit log rows 6421–6423 and the library
database show the result:

| Package           | Revision before → after         | Content hash before → after     | Update recorded                                  | Version in `SKILL.md` |
| ----------------- | ------------------------------- | ------------------------------- | ------------------------------------------------ | --------------------- |
| `hyperframes-cli` | `d48f4622f225` → `c28af4456f7b` | `05113ef90b22` → `76fb5a175ba2` | 16:59:35 (content changed), 17:01:03 (unchanged) | not stated            |
| `cua-driver`      | `4a81eacf6d46` → `86595176d1cc` | `8fc2326670ac` → `87bd85ab7f3b` | 17:00:39 (content changed)                       | 0.80.0                |

At the 14:00 check `cua-driver` was at `4a81eacf6d46` with the remote at
`eef1c31fdd28` (release 0.79.3, 13:42:50 CST), which this session's 24-hour
release-age wait would have allowed only from 2026-12-21 13:42:50. The app
applies its own updates without that wait (`decisions/2026-12-19-update-release-age.md`)
and installed `86595176d1cc`, whose `SKILL.md` states version 0.80.0. Both
packages read `up_to_date` with `source_revision` equal to `remote_revision`.

## hyperframes-cli source

`hyperframes-cli` was the last package on the `skillssh` source, kept back
from the 16:34 re-pointing because its upstream content differed from the
installed copy. With the update applied, a `--dry-run` at 17:32:29 reported
`content_changed: false` at revision `a06b2f699b83` (the upstream head then),
and the applied `set-source` finished at 17:32:43: `source_type` `git`,
`source_ref` `https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes-cli`,
subpath `skills/hyperframes-cli`, revision `a06b2f699b83`, content hash
`76fb5a17…` unchanged. Its links on the three harnesses still resolve to the
library. The library is now 216 `git` and 9 `local` packages, none on
`skillssh`.

## Ledger

The consistency check at 17:29 reported `evidence_expired` on six rows:
`cua-driver` and `hyperframes-cli` on `claude_code`, `codex` and `hermes`.
Under STANDARD.md sync rule 5 the six rows fell to `pending` at the new
content hashes, dated 2026-12-20, keeping their earlier evidence, and ran
again from 17:34:25 to 17:47:19 with the same cases and runner:

| Row                             | Result               | Time                       | Output checked                                 |
| ------------------------------- | -------------------- | -------------------------- | ---------------------------------------------- |
| `cua-driver` / claude_code      | passed, skill loaded | ended 17:44:28             | `out.md` 5,554 bytes                           |
| `cua-driver` / codex            | passed, skill loaded | 158.6 s, 17:34:25–17:37:04 | `out.md` 676 bytes                             |
| `cua-driver` / hermes           | passed, skill loaded | 250.9 s, 17:34:26–17:38:37 | `out.md` 2,650 bytes                           |
| `hyperframes-cli` / claude_code | passed, skill loaded | ended 17:37:13             | `out.md` 3,331 bytes; 7 files under `q4-card/` |
| `hyperframes-cli` / codex       | passed, skill loaded | 615.1 s, 17:37:04–17:47:19 | `out.md` 2,299 bytes; 7 files under `q4-card/` |
| `hyperframes-cli` / hermes      | passed, skill loaded | 71.3 s, 17:38:37–17:39:48  | `out.md` 2,154 bytes; 7 files under `q4-card/` |

The claude_code rows were fresh subagents given the case prompt, judged with
the same `judge-claude` command as before. All six rows are `passed` with the
note "passed at the earlier contents (2026-12-19 and after the 10:34 update
on 2026-12-20) and again after the 17:00 update on 2026-12-20"; the results,
logs, work folders, runner and Claude Code transcript map are in
`skills-audit/l2-20261220-app-update2/`. The consistency check at 17:48
reported no new problem.

The `cua-driver` claude_code run's `cua-driver mcp` probe started the bundled
CuaDriver.app daemon (`/Applications/CuaDriver.app/Contents/MacOS/cua-driver serve`,
pid 94920), which was still running at 17:47; the run logged one transient
"daemon is not running" and one transient `permissions_pending`, retried
successfully. The `hyperframes-cli` run reported from the CLI that version
0.10.56 is available and two installed HyperFrames skills are outdated;
nothing was updated.

## Not proved

- No library copy of the two packages was compared file by file with its
  upstream tree; the Manager recorded `source_revision` equal to
  `remote_revision` and "content changed".

## CuaDriver daemon

The CuaDriver.app daemon (pid 94920) that the `cua-driver` probe started
was stopped at 22:24 CST with `cua-driver stop`. It had no client on its
socket before the stop; the process and its socket
`~/Library/Caches/cua-driver/cua-driver.sock` were gone afterwards.
