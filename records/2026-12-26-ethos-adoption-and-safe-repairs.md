# 2026-12-26: ETHOS adoption of agent-skills and the first safe repairs after the committee

The owner said 「纳管，然后把下一批安全修复做了」 at 07:05 CST and added 「要求 python 版本用 3.14, 即 >=3.14, <3.15」.

## ETHOS adoption

Preview with the pinned ETHOS 0.2.0 (`ethos adopt --root ~/projects/agent-skills --json`): pass, no
required gaps, plan writes `.ethos/profile.toml`, `openspec/config.yaml` and `.config/mise/config.toml`.
Applied with `--apply --authorize --expect-head d843d8a --expect-plan-digest f0d99e2…`, then
`mise lock` wrote `.config/mise/mise.lock`.

Commit `50c9bbe` "Adopt ETHOS 0.2.0: bindings, toolchain owner, entry documents and the Python 3.14 range":

- `.ethos/profile.toml` (profile_id `agent-skills`), `openspec/config.yaml` (spec-driven schema with the
  four artifact rule sets ETHOS adds: proposal, specs, design, tasks).
- `.config/mise/config.toml`: python 3.14.11, uv 0.14.0, `github:HengYangDS/ethos` 0.2.0, locked,
  24 h release age, tasks bootstrap, check, test, fix; `mise.lock` committed.
- `pyproject.toml` (`requires-python = ">=3.14,<3.15"`, `[tool.uv] package = false`) and `uv.lock`,
  as the owner required. `mise run test` runs the unit suite on 3.14.
- `README.md`, `CONTRIBUTING.md`, `VERSION` (0.1.0), `CHANGELOG.md`, `.editorconfig`,
  `.gitattributes` (`* text=auto eol=lf`; `skills-audit/** linguist-generated`), ETHOS opening paragraph
  in `AGENTS.md`.
- Removed `justfile` (replaced by mise tasks), `skills-audit/run-dry.sh` and
  `skills-audit/l2-20261219/copy-evidence.sh` (one-off scripts, nothing calls them). `AGENTS.md` and
  `STANDARD.md` now name `mise run roster` / `mise run intent`, not `just`.

Commit `0b32f38` "Move the intent tests to their own module; declare the OpenSpec artifact rules":
`tools/test_skills_consistency_intent.py` (136 lines) holds IntentPins, IntentEvaluation and
DoubledPrefixTest so `test_skills_consistency.py` (548 lines) fits the 500-effective-line ceiling;
115 tests pass.

`dev` branch created at the main head and pushed (`origin/dev`), matching the other adopted repos.
The checkout stays on `main` because this session does not switch branches.

`ethos status --json` after these commits: `blocked`, 10 required gaps:

- `write_admission_not_armed` × 6: `ethos hook install` not run yet (installing hooks arms write
  admission; it was left until the migration Change so the ordinary commit path here is unchanged).
- `commit_trust_anchor_missing`: no SSH signing trust bound in the repo's local Git config yet.
- `repository_paradigm_root_catalog:STANDARD.md` and `intent.toml`: ETHOS admits only catalogued entries
  at the root. Moving the two files under a product directory touches `tools/intent.py`,
  `tools/skills-consistency.py`, `tools/roster.py`, the notes repository's `skills.md` pointer
  (`~/projects/agent-skills/STANDARD.md`, read-only here) and dated records; it belongs to the migration
  Change on the dev branch.
- `candidate_branch_missing`: `ethos lane candidate` needs the checkout on `dev` (role accepted root).

## Safe repairs landed

`personal-agent-skills` commit `ac10d9cd`: the 77 `provenance/<name>/lineage.json` records that cite
`build/` paths deleted on 2026-12-26 now carry a top-level `evidence_retention` note ("The build/
evidence paths named in this record were deleted on 2026-12-26 and are not retained."); 76 were
rewritten with the record's own JSON formatting (indent 2, ensure_ascii=False), one was edited textually
because its bytes do not round-trip. `tests/source-contract_test.ts` gained a test that every lineage
record citing `build/` carries the note and the text has none. `deno task check` passes; `deno task test`
25 passed.

## Not done in this batch

- personal: the 156 tracked zip/tar archives stay tracked (every one is named by some tracked text by
  path or basename; untracking needs a per-archive citation scan and a custody decision); the consumer
  inventory (`provenance/agents-installed-2026-09-30.md`) still reads as current state; orphan lineage
  directories stay where they are; pin reconciliation (16 lineage `publisher_pin` vs intent pins) is
  not started.
- agent-skills: single `cases.json` and the runner under `tools/`; loose-file cleanup by citation;
  exception blocks merged by decision; ledger `trigger` / `blocked_by` / `review_by`; live plugin read
  in the consistency config.

## Unproved

- Behaviour of `git commit` once `ethos hook install` arms write admission on this repo.
- Whether the notes repository pointer to `STANDARD.md` can be updated in the same batch as a move.
