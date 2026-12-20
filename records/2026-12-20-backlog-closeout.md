# L2 backlog closeout: six pending rows and one failed row (2026-12-20 to 21)

At 22:52 CST on 2026-12-20 the ledger had 569 rows: 562 passed, 6 pending
and 1 failed. The owner asked to settle the remaining pending and failed rows.
Two rows were rerun: `slideshow` on hermes passed once the run had a higher
turn limit, and `git-workflow-and-versioning` on codex stayed pending after
the fixture's signing block was removed and the codex sandbox's own block on
writes to `.git` showed up. The other five rows stay pending; the owner chose
to keep `constraint-driven-development` on hermes pending, and a HeyGen sign-in
started for `style-sampling` expired without approval.

## slideshow on hermes: passed

The three earlier runs had all stopped at hermes's tool-call iteration cap
of 100 (`agent.max_turns` in `~/.hermes/config.yaml`): a 1500 s timeout on
2026-12-19, exit 2 after 1,345.3 s on 2026-12-19, and exit 2 after 1,560.7 s
on 2026-12-20 (`records/2026-12-20-hermes-retry.md`). Hermes 1.0.6 declares
`--max-turns` only on its `chat` subcommand; the top-level `-z` form rejects
it (`hermes -z x --max-turns 300` printed "'300' is not a `hermes` command").
The runner's new `hermes-turns` subcommand therefore ran:

    hermes chat -q <prompt> --oneshot --max-turns 200 --run-budget 2700 --in <work> --yolo

The request was the plain case prompt, with no skill named. The run took
23:08:09 to 23:47:26 CST (2,356.8 s), exit 0, session
`local-ede6f48e93f5695d7f93dba8af6e00344d5ef65de5f7df2aedfc0735d7baa20a`, and
loaded the skill (`tool/skill_view` on `~/.hermes/skills/slideshow`). The
accept check passed: `out.md` 1,640 bytes, and `index.html` 10,787 bytes in
the HTML glob (1/1 good). `out.md` reports `hyperframes check --no-cache` as
ok; the runner did not repeat that check.

The ledger row moved from failed (since 2026-12-20) to passed (since
2026-12-20), keeping layer L2 and its earlier evidence, with the new result
appended and the `reason` removed. Its note now names the turn cap of the
passing run.

## git-workflow-and-versioning on codex: fixture fixed, still blocked

The 2026-12-19 run had failed because host global git config sets
`commit.gpgsign true` and `user.useconfigonly true`, so `git commit` could not
sign inside the sandbox. The case fixture for this run (in the archive's
`cases.json`) sets repo-local `user.name Owner`, `user.email
owner@example.com` and `commit.gpgsign false` in its setup. A throwaway commit
in a copy of the prepared fixture succeeded before the run.

The run took 23:08:11 to 23:10:52 CST (161.5 s), exit 0, and loaded the
skill. `out.md` is 1,878 bytes, but the git check failed with
`git commits=1`: the worktree is still at the base commit `765b3e1`. The
events record `fatal: Unable to create '.../.git/index.lock': Operation not
permitted` and `Command denied by sandbox`. The codex 0.179.0
workspace-write sandbox protects the workspace `.git` directory from writes.
The agent left the worktree alone, made the two commits (`d288f55` for
`shop/pricing.py`, `560e545` for `README.md`) in a temporary clone, and wrote
`shop-fixes.bundle` (938 bytes) and `out.md` with import instructions.

The row stays pending. Its evidence list gains the new result, and its note
states both blocks: the signing one removed by the fixture, the `.git` write
one from the sandbox. The fixture change is also stated in the case's note.

## Rows that stay pending

- `screenshot` on codex: unchanged. Under the standard protocol
  (`codex exec -s workspace-write`, approvals never) the sandbox blocks
  `screencapture`; the owner decided on 2026-12-19 to stay on the standard
  protocol and keep the row pending, with the `-s danger-full-access`
  diagnostic run kept as evidence only.
- `constraint-driven-development` on hermes: the owner chose on 2026-12-20
  to keep it pending. Hermes's protected-instruction gate asks a person for
  every write to `AGENTS.md` or `CLAUDE.md`, and no unattended approval path
  exists; a person using hermes interactively can approve the write, so the
  skill remains usable there.
- `style-sampling` on claude_code, codex and hermes: these need a HeyGen Pro
  sign-in. At the owner's choice a device sign-in was started at 23:56 CST
  (`npx hyperframes auth login --device`, code BNRE-RZSJ); the code expired
  at 00:07 CST on 2026-12-21 without approval, and `npx hyperframes auth
status` still reports "Not signed in to HeyGen". Each row's note records
  the expired sign-in.

## Ledger and archive

The ledger now has 569 rows: 563 passed, 6 pending and 0 failed. The archive
is `skills-audit/l2-20261220-backlog-closeout/` (1.1 MB): `run.py` with the
`hermes-turns` subcommand, `cases.json` with the changed git fixture, both
results and both run folders. The fixture's `.git` folder was removed from
the archive as `evals/README.md` requires.

## Not proved

- That `hyperframes check` passes on the slideshow `index.html`; only the
  accept check (`out.md` and the HTML glob) was run, and the ok result is
  the run's own report.
- That a HeyGen sign-in would let `style-sampling` pass on the three
  harnesses; no signed-in run exists yet.
- That codex's workspace-write sandbox has a supported setting that allows
  writes to `.git` or screen capture; none was found in 0.179.0's sandbox
  help and the host configuration.
