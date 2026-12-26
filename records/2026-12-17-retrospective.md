# 2026-12-17: review, retrospective and plan

## Reviews of HEAD `ccb97d7`

Two independent reviews read the whole repository: a ponytail audit
(read-only, whole tree, 2026-12-17 evening) and `ocr scan` (OpenCodeReview
1.14.14, 7 code/config files, 6 comments, 1 of 27 tool calls failed: a
`code_comment` call on `tools/intent.py`, covered by the ponytail read).

Findings, most important first:

1. `tools/skills-consistency.py:255-261`: `expected_opencode_skills` takes
   plugin skills from the opencode cache for every plugin named in the
   config, without checking `opencode["enabled"]`. Removing a plugin from
   opencode's `plugins` list leaves its skill names allowed and
   `allow_stale` stays silent; the standard says "enabled plugins". Fix:
   require `name in opencode["enabled"]`; add a disabled-plugin test.
2. `tools/derive-opencode-allowlist.py:36-41,69,82-83`: `changes()` compares
   key sets, not rule order, although opencode's last-match-wins order is
   what makes the rules work. `{"foo": "allow", "*": "deny"}` is reported as
   "already matches" while every skill is effectively denied; the read-back
   check has the same blind spot. Fix: compare ordered items.
3. `tools/derive-opencode-allowlist.py:81`: the write truncates the user's
   `opencode.json` in place and uses the locale encoding. An interruption
   leaves it empty or partial. Fix: write a temp file in the same directory,
   `os.replace`, `encoding="utf-8"` on read and write.
4. `tools/derive-opencode-allowlist.py:46-50,68,81`: `permission` and
   `permission.skill` are assumed to be objects. The string shorthand
   (`"skill": "deny"`) turns `set(current)` into characters; a missing
   `permission` passes the dry run and fails `--apply` with an uncaught
   `ValueError`. Fix: validate the shape before the diff in both modes.
5. `tools/skills-consistency.py:82-86`: an unlistable folder is dropped
   silently (`except OSError: return`), contradicting the `read_error`
   contract; hidden findings keep exit 0 and `unseen` is not cleared. Fix:
   record the folder and error as a read error.
6. Managed-harness list exists in three places: `tools/intent.py:15`
   (`HARNESSES`), `tools/skills-consistency.json:2-7` (`agents`), and
   `intent.toml:10`. Adding a harness needs edits in all three. Fix: one
   source, the other two read from or are checked against it.
7. Native-output parsers have no canned-output tests: `read_plugins`
   (`tools/skills-consistency.py:163-180`), `read_opencode` (144-160),
   `newest_packages` (121-134), `read_updates` (211-216). Only `read_hub`
   has one. A layout or key change is caught only if it raises.
8. `main` exit codes 0 and 2 and the `--json` shape have no test
   (`tools/skills-consistency.py:328-353`); the daily audit's alerting rests
   on them, and only exit 1 is tested.
9. `justfile:4-8`: the `allowlist` and `intent` recipes accept no arguments,
   so `just allowlist --apply` fails; the sanctioned path in `AGENTS.md`
   cannot be used.
10. `STANDARD.md:96-297`: the normative document also carries the dated
    registry log; 2026-12-17 counts (223 / 537) appear both here and in
    `records/2026-12-17-stage1.md`. Fix: keep the current snapshot pointer
    here, move history to `records/`.

Not confirmed: the ocr comment that `newest_packages` picks the newest copy
by lexicographic version comparison. The cache directories are epoch
milliseconds (`1797327511410`, `1797315544670`), for which string order is
time order; running `newest_packages` returned ponytail 5.4.0 and superpowers
7.1.0. Left out of the findings; revisit if opencode changes the layout.

## Retrospective

What the repository is: the workstation's Skill governance carrier — the
standard, the deployment intent, the read-only consistency check, the
opencode allowlist generator, the intent validator and their tests. It
stores no package and no deployment state. Load: one machine, one daily
read-only run by `/usr/bin/python3` (3.9), occasional manual generator runs
while the Manager app is running.

Facts at this writing: HEAD `ccb97d7` on main, clean, pushed to the private
origin; 26 tests pass on Homebrew Python 3.14 (3.5 s); `tools/intent.py`
exits 0; the daily command `--no-updates --json` prints new 0, accepted 8;
the full daily run after the WAL fix printed no `read_error`. Stage 1
delivered the carrier, the white-list derivation, the intent draft and the
records. Stage 2 has only its inventory (64 `main`/`trunk` revisions, 205
missing licences, 18 candidates); its checks, pinning, evals and licence
work are not started.

What held: the migration left the daily audit's behaviour unchanged; the
SQLite 3.54 read failure became a `read_error` with exit 1 and a root-cause
fix with a test in the shared function; the opencode allowlist stopped being
hand-edited.

What does not yet hold, with root causes:

- Intent is recorded but not evaluated. `intent.toml` says so itself; the
  symmetric default is not checked by any tool, and the empty exception list
  means the asymmetric pairs have not been assessed, not that none exist.
- One fact is written in several places: harness list x3, snapshot numbers
  in `STANDARD.md` and `records/`, and the standard doubles as a history log
  (about 200 of its 297 lines).
- The check sees links, allow rules, plugin versions, hub status and
  upstream updates. It does not see content hashes, executable bits or
  permission changes, pinned revisions, or evidence per
  (package x harness x revision). Three of the ideal end state's questions —
  unchanged copy, pinned revision, why kept — have no data source yet.
- Evidence and provenance are empty: `evals/` holds only a README; licences
  are unknown for 205 of 223 entries; the six `skillssh` sources still point
  at the market rather than a publisher commit.
- Robustness of the derivation and write path: findings 1-4 sit in the only
  script that writes user configuration.
- Tool capability is unproved: whether a tag pin is respected by the
  Manager's updater is untested; the CLI has no commit argument; and on
  2026-12-17 21:04-21:05 three entries were auto-updated while
  `auto_update_check_interval=off`. This decides whether stage 2 pinning can
  stand and whether a tool evaluation is triggered.
- Boundary facts are held by accepted entries in
  `tools/skills-consistency.json` rather than by the standard's owner table
  (for example Orca's links; the Orca owner is not named in `STANDARD.md`).

## Plan

Target: each capability has one declaration (where from, which harnesses,
which revision, why kept), each harness materialises from it natively,
reality is read from native roots and reconciled daily, and every list is
derived. Six workstreams, each with one owner question and one acceptance:

| #   | Stream     | What changes                                                                                                                                                                                                                                                                                                                                                                           | Acceptance                                                                              |
| --- | ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| 1   | Intent     | `intent.toml` becomes the one evaluated declaration: managed harnesses single source; symmetric default evaluated to an expected set per harness; exceptions filled only with evidence; pin/hold fields; boundary owners (Hindsight, Orca, grok/pi links, hub name clash) moved to the standard's owner table or retired; `STANDARD.md` slimmed to rules plus current snapshot pointer | `intent.py` rejects any asymmetric pair without an exception; one fact appears once     |
| 2   | Derive     | opencode allowlist regenerated from the same evaluated set (finding 1 fixed, findings 2-4 write path fixed); Hermes `external_dirs` and the 10 shadowed names resolved or recorded; `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS` measured; effective-directory check for all four harnesses; deploy as a rehearsed transaction                                                                | no hand-written second list; effective roots checked from native output                 |
| 3   | Verify     | findings 5-10 fixed; daily check adds content hash and executable/permission-bit change -> needs re-review and revert to old hash; pinned drift check; evidence-expired marker; exit codes tested                                                                                                                                                                                      | pinned entries unchanged after the updater runs; permission change flagged the same day |
| 4   | Evidence   | `evals/` starts: Owned 6 and newly added 20 recorded with acceptance state; the 18 candidates each concluded or dated; L1/L2 at decision points; L3 usage snapshot on demand only; expiry rule on revision change                                                                                                                                                                      | every deployed pair traces to evidence or "pending"; candidates zero or dated           |
| 5   | Provenance | licences filled 205/205 (SPDX or explicit unknown); the six `skillssh` sources resolved to publisher commits; Upstream/Owned lineage complete; licence gate on new entries                                                                                                                                                                                                             | 205/205 licences; every entry has lineage and a pin                                     |
| 6   | Tool       | single-package tag-pin trial first (blocks streams 1 and 3 pin work): if respected, proceed; if not, Magpie copy evaluation; four-harness footprint measured, hot-set trial only if the budget overflows; Manager config, remote and backup optimisation (owner's open items)                                                                                                          | pin trial recorded with a decision; footprint figures with a conclusion                 |

Order: findings 5-10 and 1-4 are small and go first in stream 2/3; the tag
pin trial goes before any pin declaration in streams 1 and 3; streams 4 and
5 are independent and can run in parallel. The owner's two earlier items
(remote/backup settings, Manager configuration) sit in stream 6.

## Fixes (2026-12-17, same day)

Findings 1-11 were fixed after the review:

- 1: `expected_opencode_skills` requires the plugin to be in
  `opencode["enabled"]`; a disabled-plugin test was added.
- 2-4: `changes()` reports same rules in another order; `current_rules()`
  rejects a missing `permission` object and treats a string shorthand as
  empty in both modes; `--apply` writes a temp file beside the target,
  `os.replace`s it and uses `encoding="utf-8"`.
- 5: `scan()` returns folders it could not list; `read_state` records each
  as a `read_error` named `<agent> scan`.
- 6: managed harnesses come only from `intent.toml` (`managed_harnesses` in
  `skills-consistency.py`); `skills-consistency.json` has no `agents` key and
  `intent.py` has no hard-coded harness tuple.
- 7-8: canned-output tests for `read_plugins`, `read_opencode`,
  `newest_packages` and `read_updates`; `main` exit codes 0 and 2 and the
  `--json` shape are tested.
- 9: `just allowlist --apply` and `just intent <file>` forward arguments.
- 10: registry history moved to `records/standard-registry-history.md`;
  `STANDARD.md` keeps the rules and a pointer.
- 11: `read_revisions` refuses the immutable fallback while a non-empty
  `-wal` file is present.

Tests: 43 pass on Python 3.14; the three scripts compile on
`/usr/bin/python3` (3.9); the daily `--no-updates --json` run prints new 0,
accepted 8, unseen []; `derive-opencode-allowlist.py` dry run reports 110
allowed names and "already matches".
