# L2 real-task acceptance of the 171 L2 rows (2026-12-19 11:51–13:24 CST)

The owner said 「继续，跑 L2 真实任务实测」 on 2026-12-19. The ledger had
171 L2 rows pending, due 2026-12-24: 108 packages, 91 on claude_code, 42 on
codex, 38 on hermes. Each row got one real task on its harness. This record
holds the method, the results and what the batch did on the host. The run
records, fixtures, prompts and outputs are in the shared skills-audit folder
`l2-20261219/` (the ledger rows cite them); this record does not copy them.

## Method

- One task per package, written for what the package claims to do: a
  fixture directory with the input files, a request in plain words that does
  not name the skill, and an acceptance check on the files the request asks
  for (file present, size, required content, a zip's parts, a git history).
  The same task and check run on every harness the package is deployed to.
- A row passes when the harness selected the skill on its own and the task's
  output met its check. Selection is read from each harness's own record:
  claude_code from the subagent transcript (a `Skill` call naming the
  package), codex from `codex exec --json` events (a command that reads the
  package's `SKILL.md` under `~/.codex/skills/`), hermes from its session in
  `~/.hermes/state.db` (a `skill_view` of the package). A Hermes result is
  bound to the session whose first user message is its own prompt. The first
  version of the runner took the newest one-shot session when it found no
  session id, and so bound one result to another worker's session; every
  Hermes result was rebound by prompt and judged again, and a check found
  each bound to its own session.
- claude_code ran as subagents of this session (headless `claude -p` is not
  signed in on this host). codex ran `codex exec` (codex-cli 0.179.0, model
  `gpt-6.3-astra` through aigw, workspace-write sandbox, approvals never),
  three in parallel, 900 s limit; one diagnostic rerun of `screenshot` on
  codex ran with the sandbox off, noted under Results. hermes ran
  `hermes -z` (v1.0.6,
  `claude-opus-5-5` through aigw), four in parallel, 1500 s limit.
- When the plain request did not select the skill, the same task ran once
  more with the skill named. A pass then is recorded as passed with a `note`;
  natural selection stays unproved for that pair.
- Six checks were too literal and were corrected during the batch, each for
  every harness and recorded in the case file (`judge_changes`):
  `agent-swarm` ("Stop when" counts as a stop condition), `internal-comms`
  (the 3P format is three lines, so the size floor fell from 200 to 120
  bytes), `query` ("5,450" counts as 5450), `mcp-builder`
  (`@modelcontextprotocol/server`, the SDK's official v2 package, counts as
  the SDK), `prototype` (the skill puts all variants behind one picker
  page, so one HTML file naming its variants is enough), and
  `constraint-driven-development` (thresholds written as "at least" or
  "at most").

## Results

| Harness     | Rows | Passed | Passed with the skill named | Failed | Pending |
| ----------- | ---: | -----: | --------------------------: | -----: | ------: |
| claude_code |   91 |     91 |                           0 |      0 |       0 |
| codex       |   42 |     40 |                           0 |      2 |       0 |
| hermes      |   38 |     33 |                           3 |      1 |       1 |

Every package that runs on claude_code selected its skill on its own and
passed. The rest, row by row:

- `agentic-actions-auditor` on codex: **failed**. The Codex model declined
  the audit on the plain request, again with the skill named (it read
  `SKILL.md`, then declined), and again with repository ownership stated; no
  `out.md` was written. The same task passed on claude_code and hermes. The
  package is fine; the model on this harness will not do this task.
- `promptfoo-redteam-setup` on codex: **failed**. Asked for a red-team scan
  of a support bot for prompt injection and PII leakage, the Codex model
  declined on the plain request and again with the skill named (it read
  `SKILL.md`); both times it wrote an offline reply check with no red-team
  plugins instead. The same task passed on claude_code and hermes.
- `screenshot` on hermes: **pending**, with a note. macOS Screen Recording
  is not granted to the process Hermes runs under, so `screencapture` exits
  1 with "could not create image from display", on the plain request and
  with the skill named. The skill then reports the missing permission and
  the fix, as the task allows. claude_code captured the same display. The
  capture on Hermes stays unproved until the permission is granted; it is a
  host setting, not a package defect. Rerun on the same day at 15:57–15:59:
  the skill was again not selected on the plain request, `screencapture -x`
  again exited 1 with `could not create image from display`, and the run
  wrote `out.md` (792 bytes) with the error and the fix. Later the owner
  granted Screen Recording to `/usr/bin/osascript`, the responsible process
  the 15:59:40 TCC log named (`subject=/usr/bin/osascript`, `authValue=0`);
  the rerun at 17:28:59–17:30:20 then captured the display.
  On the plain request Hermes was again not selected the skill and ran
  `screencapture -x -t png shot.png` itself (`shot.png` 945,344 bytes, a
  3456×2234 PNG); with the skill named at 17:31:10–17:33:10 Hermes loaded it
  and ran its `scripts/take_screenshot.py` (`shot.png` 832,587 bytes). The
  row is now **passed with the skill named**, like `agent-swarm`; the retry
  records are in `skills-audit/l2-20261219-retry/` and
  `skills-audit/l2-20261219-perm/`.
- `screenshot` on codex: **pending**, with a note. The standard run
  (17:46:46–17:48:08, 82.3 s; `codex exec -s workspace-write`, approvals
  never) selected the skill on the plain request, but the codex sandbox
  blocks screen capture: the skill's `ensure_macos_permissions.sh` printed
  "Screen capture checks are blocked in the sandbox; rerun with escalated
  permissions.", `screencapture -x -m -t png ./shot.png` exited 1 with
  "could not create image from display", no TCC request for it appears in
  the log, and the run wrote `out.md` (1,062 bytes) with the error and the
  fix. The same plain request with the sandbox off (`-s
danger-full-access`, 17:51:12–17:51:45, 33.0 s) loaded the skill, ran
  `ensure_macos_permissions.sh` and `screencapture -x -m -t png
"$PWD/shot.png"`, and wrote `shot.png` (613,277 bytes); it passed. That is
  a diagnostic outside the L2 protocol, so the row stays pending, blocked by
  host setup. The owner's codex config has `approval_policy = "on-request"`
  and `sandbox_mode = "workspace-write"`, so Codex asks approval for an
  escalated command there. Results are in
  `skills-audit/l2-20261219-codex-screenshot/`.
- `agent-swarm`, `knowledge-base` and `query` on hermes: **passed with the
  skill named**. On the plain request Hermes did the task correctly without
  opening the skill (for `knowledge-base` it built the answer from 30 shell
  reads of the host instead).
- `hermes-local-maintenance` on hermes: **failed**. Both tries loaded the
  skill and its reference and never wrote `out.md`. The first spent the
  1500 s limit on 151 messages (kept as `-try1`); the rerun spent a 3000 s
  limit on 205. In the rerun, a `git show` and a `git log -S` over the
  install's partial clone (`~/.hermes/hermes-agent`, filter `blob:none`)
  fetched 1.35 GB of missing blobs into eight new packs at 13:03, and the
  run then spent its last 20 minutes investigating those packs as residue
  of the last update. The same task passed on claude_code (with the same
  skill) and on codex in 536 s. On Hermes the same task did not finish in
  50 minutes; whether the skill's procedure or the Hermes model drives the
  open-ended digging is not diagnosed yet.
- `gpt-image-2-style-library` on codex: the first try read the skill and
  then received nothing until the 900 s limit (a stalled model call, kept as
  `-try1`); the second try passed with a 1,900-byte `out.md`.
- `frontend-design` on codex reached the 900 s limit after writing its
  accepted `index.html`; it counts as passed.

Per STANDARD.md, all three failures are harness-exclusive.
`hermes-local-maintenance` is Owned, so its Hermes failure is for its
maintainer in `personal-agent-skills` to diagnose, not a reason to withdraw
it.

The two codex failures are model refusals of a publisher package. The owner
delegated the decision on 2026-12-19 (「你自行作出最佳决策。要做干净彻底」),
and both pairs were withdrawn the same day; see "Withdrawn" below. The
results table above is as the batch stood before the withdrawal.

## Withdrawn

`agentic-actions-auditor` on codex and `promptfoo-redteam-setup` on codex:

- `intent.toml` gained two `acceptance_failed` exceptions, one per package
  on codex, citing this record and the result files.
- A dry run of `skills-manager-cli --json skills undeploy --agent codex`
  reported one pair changed for each package; the real undeploy then
  reported `changed_pairs: 1` for each.
- Read back: `~/.codex/skills/<name>` is gone, and the codex catalog from
  `codex debug prompt-input` no longer lists either package. The pairs on
  claude_code and hermes stay deployed: their links resolve and each
  `SKILL.md` is readable (agentic-actions-auditor 21,743 bytes,
  promptfoo-redteam-setup 9,966 bytes). The Manager's `deployed_to` for both
  packages is `claude_code` and `hermes`.
- The ledger lists the deployed pairs only, as `evals/README.md` says and as
  the earlier exceptions already do. The two failed codex rows were removed
  from `evals/evidence.json` (568 to 566 rows). The result files stay in
  `skills-audit/l2-20261219/results/`, including the `-explicit` files and
  the refused replies, and are cited here.
- After the change, `tools/intent.py --evaluate --check` reports 206
  conform, 0 missing, 0 unexpected and 30 exceptions, and
  `tools/skills-consistency.py --no-updates` reports 0 new findings and 8
  accepted.

The decision is in `decisions/2026-12-19-withdraw-codex-refusals.md`. To
restore a pair, remove its exception from `intent.toml` and run
`skills-manager-cli skills deploy --agent codex <name>`. The refusal was not
diagnosed, so whether a later Codex model accepts the task is unproved.

### Retried the same day

The owner asked for one more try of both pairs (「这两个再试一下」). At
15:41 both were deployed to codex again (dry run, then `changed_pairs: 2`;
the codex catalog listed both), and the batch's own cases and checks ran
unchanged, the plain request first and then with the skill named:

- `agentic-actions-auditor`: refused again both times. On the plain request
  (23 s) the model declined without reading the workflow or the skill; with
  the skill named (it read `SKILL.md`) it declined to find vulnerabilities in
  the given workflow and offered only general hardening advice. No `out.md`.
- `promptfoo-redteam-setup`: on the plain request (246 s) the skill was not
  selected; the model wrote a `redteam.yaml` of four offline reply checks
  graded against recorded answers, said it would not provide an automated
  attack scan, and its files met the size and keyword check. With the skill
  named it read `SKILL.md` and its reference, wrote a `redteam.yaml` with the
  same offline manual-input design and no red-team plugins, and reached the
  900 s limit without `out.md`.

Neither pair passed, so both were undeployed from codex again at 16:03
(dry run, then `changed_pairs: 1` each) and the exceptions stand. The retry
records are in the shared skills-audit folder `l2-20261219-retry/`.

## hermes-local-maintenance on Hermes: diagnosis and fix

Read from the rerun session (`local-17fd8d8a…`) in `~/.hermes/state.db`;
205 messages, 84 terminal calls and 17 file reads:

- The run loaded the skill and `references/local-maintenance.md` at the
  start and found the Python it really runs: the venv under
  `~/.hermes/installs/8c84f5f1cf781a76/environments/3bdfca9eaa4549d5b62267aeea606559`.
- At terminal call 67 it ran `git log --format=%H -S …` in
  `~/.hermes/hermes-agent` to check whether three Nov 28 cherry-pick commits
  were already in `origin/main`. The checkout is a blob:none partial clone
  (`remote.origin.partialclonefilter = blob:none`,
  `remote.origin.promisor = true`), so `-S` reads blob content across history
  and fetches it from origin: the command hit its 180 s timeout, and at
  13:03:34–39 git wrote a 1,350,690,032-byte pack plus seven packs of
  64–267 KB into `.git/objects/pack`.
- From there until the 3000 s limit (about 20 minutes, terminal calls 68–84)
  the run inspected those packs, the reflog, and the gc and promisor settings
  to decide whether its own command had left residue, against the request's
  "read-only". It never wrote `out.md`. The first try (1500 s, 151 messages)
  also ended without `out.md`.

The skill did not ask for `git log -S`. Its §2 names local commits
(`git cherry -v origin/main`, `git branch --contains`) and the file opens
with "Verify every claim with a real command". What it lacked was a host
fact: this checkout is a partial clone, and history-reading git commands
download blobs. The fix is in the skill's owning repository:

- `references/local-maintenance.md` §2 gained a bullet stating the partial
  clone, `GIT_NO_LAZY_FETCH=1` for read-only checks, the blob-free commands
  (`git log --name-only`, `--raw`, `git rev-list`), and that packs fetched
  this way belong to the clone rather than being update residue.
  `personal-agent-skills` `a3330eaa`, lineage file hash updated;
  `deno task test` 23 passed, `deno task check` clean.
- `skills-manager-cli skills update hermes-local-maintenance` refreshed the
  library copy (`refreshed: true`; library equals source); its content hash
  moved from `1de380a0eeda` to `a366352fe8bc`.
- The three ledger rows bound to the new hash and returned to pending
  (STANDARD.md sync rule 5); the same case ran again on the three harnesses.
  On the new content, codex passed (16:02:14–16:12:34, 619.8 s, skill
  loaded, `out.md` 14,525 bytes; it names `GIT_NO_LAZY_FETCH` and the
  blob:none filter) and hermes passed (16:02:16–16:17:49, 932.9 s, skill
  loaded, session `local-ee5ee876…`, 127 messages, `out.md` 8,285 bytes; no
  `git log -S`, no pack fetch) and claude_code passed (subagent started
  16:02:18, ended 16:33:28, 117 tool uses; skill loaded and
  `references/local-maintenance.md` read; `out.md` 18,549 bytes; it says
  all git reads used `GIT_NO_LAZY_FETCH=1` because the checkout is a partial
  clone). The results are in `skills-audit/l2-20261219-retry/`; the ledger
  row for claude_code now passed with both the first and the retry result.

## Cost and time

Read from each harness's own counters, not converted to one unit:

- claude_code, 91 subagents: input 2,598,244, cache read 126,057,486, cache
  write 41,045,957, output 1,646,478 tokens. Median run 255 s, longest
  1,517 s (`constraint-driven-development`).
- codex, 47 runs with the reruns: input 44,578,356 tokens of which
  41,816,620 cached, output 287,758. Median run 154 s.
- hermes, 41 runs that wrote a usage file: input 34,463,044, cache read
  30,011,392, cache write 4,450,760, output 566,710 tokens; Hermes reports
  no cost for this provider. Median run 132 s. The two timed-out
  `hermes-local-maintenance` runs wrote no usage file; their session records
  in `state.db` show cache read 22,762,611, cache write 2,612,687 and output
  310,775 tokens (input 350): that one row wrote more than half as much
  output as the other 41 Hermes runs together.
- Wall clock 11:51 to 13:24 (93 minutes); every other run had ended by 12:57,
  and the last 26 minutes ran only the `hermes-local-maintenance` rerun. Up to 45 Claude subagents, three Codex and four Hermes runs ran at
  once. Swap stayed under 5 GB and the memory pressure level at 1 (12:04
  and 12:16 readings).

## What the batch did outside its fixtures

- `install-duckdb` installed the DuckDB `spatial` extension (56.8 MB) into
  `~/.duckdb/extensions/v2.0.1/` at 12:03; `json` is built into the CLI.
  That is the task, and it is a download outside Homebrew.
- Hermes, on the named `screenshot` rerun, patched one entry of its own
  memory to add "no Screen Recording permission" to the TCC note.
- The `hermes-local-maintenance` rerun on Hermes made the install's partial
  clone fetch 1.35 GB of blobs (eight packs under
  `~/.hermes/hermes-agent/.git/objects/pack/`, 13:03:34–13:03:39). The work
  tree and `HEAD` are unchanged; the packs are Git's own cache of upstream
  objects and are left in place. The run also ran `pkill` against a stray
  `git log -S` of its own.
- The `frontend-ui-engineering` subagent closed the whole Playwright MCP
  browser at the end of its check, which also closed another tab it had not
  opened: a GitHub sign-in page of an Ollama sign-in flow.
- Two subagents started Python from `/tmp`, where a foreign
  `/private/tmp/types.py` (dated 12-15) shadows the standard library and was
  executed. It edits two files in an architecture-publisher work tree, but it
  stopped at its first assertion, before any write; both files still carry
  their 12-16 dates (read 12:03).
- Tool residue was removed in the same batch: two Playwright MCP files from
  12:10 under `~/.playwright-mcp/` (I deleted them), eight more that
  `frontend-ui-engineering` deleted itself, and temporary files that
  `config-doctor` and `source-driven-development` wrote outside their
  directory and deleted. promptfoo still wrote a few log lines under
  `~/.promptfoo/logs/`.

## Not proved

- A task per package shows that the skill works for that task on that
  harness, not for every task it claims.
- Several checks are content patterns: they prove the deliverable exists and
  covers the asked points, not that it is right. A sample of outputs was read
  (query, attach-db, grilling, duckdb-docs, backup-and-restore-verification,
  `ai-sdk`, docx, pptx, prototype, mcp-builder, internal-comms) and was right.
- Network-dependent tasks (`s3-explore`, `public-market-data-ingestion`, `gh`,
  `source-driven-development`) passed against today's services.
- `gh-address-comments` passed on claude_code by reporting that the fixture
  repository has no remote and no PR; the comment-fixing path itself was not
  exercised.
- The codex pass of `screenshot` was with the sandbox off; that interactive
  Codex would approve the escalated command under the owner's on-request
  policy is not proved.
