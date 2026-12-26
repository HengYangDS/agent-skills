# Symmetric fill of the 56 missing pairs (2026-12-18T16:0xZ / 2026-12-19 00:0x CST)

The owner answered the analysis of the 56 missing pairs with 「按推荐补齐」.
This record holds what changed, what was deployed and what was left out.

## Rule and scope corrections

`STANDARD.md` now states that scope is judged on the installed library copy
that the harnesses read, never on a source-repository copy; a product named in
frontmatter that is not a managed harness (`metadata.openclaw`) does not bind
the package to a managed harness.

`skills-audit/review-per-spec-20261215.md` carries a dated correction section
(2026-12-18) for the 17 evaluated packages where the 12-15 review and the
12-17 backfill disagreed:

- 13 openclaw-source packages: review said bound (hermes official repo);
  lineage `portable` stands, because the installed copy is the openclaw
  version with `metadata.openclaw`, shell CLIs only, and a publishing
  repository name never binds.
- `answer-me-with-html`, `planning-with-files`, `review-router`: review said
  bound-facility on Claude tokens; the installed bodies handle other hosts
  (`answer-me-with-html` substitutes the skill directory path; the
  `planning-with-files` hooks are an optional Claude plugin contract; the
  `review-router` `$ARGUMENTS` sits inside a quoted publisher example), so
  `portable`.
- `improve-codebase-architecture`: `portable`, with `no_facility` exceptions
  on codex (body calls the Skill tool; none there) and hermes (Hermes has no
  Skill tool, it uses `skill_view`).

`migrate-to-codex` lineage in `personal-agent-skills` is now `bound` /
`codex`: the need itself is to migrate files into Codex, and the body starts
with Codex's built-in TODO tool. It was the only package whose Owned scope was
wrong under the 12-15 rule; it needs no exception.

## Exception kinds

`tools/intent.py` accepts a fifth kind, `elsewhere`: another owner already
supplies the skill or its function on that harness (a harness-bundled copy, an
enabled official plugin, a publisher installer, or an existing skill with the
same job). `--check` with `--evaluate` exits 1 while any finding remains.

`intent.toml` has 14 exceptions:

- changed to `elsewhere`: `github`/hermes (Hermes bundles its own),
  `hermes-agent`/hermes (Hermes runs its bundled 3.3.0), `improve-skill`/codex
  (official plugin-eval plugin).
- unchanged: six Hindsight blocks (`withdrawn`: the owner leaves them
  undeployed), `improve-codebase-architecture`/codex (`no_facility`).
- added: `improve-codebase-architecture`/hermes (`no_facility`);
  `code-review-and-quality`/claude_code (Claude Code already has code-review,
  ponytail-review, superpowers:requesting-code-review and the code-review
  command; duplicates-tradeoff-20261215 §4), `code-simplification`/claude_code
  (the enabled code-simplifier plugin, which the skill is adapted from),
  `using-agent-skills`/claude_code (superpowers:using-superpowers is the
  enabled meta-skill) — all `elsewhere`.

Not added: a grow direction (deploying beyond a bound scope). No package needs
it today; an agnostic package declares `portable` instead.

## Deployments

Each batch was dry-run first; all links resolve into the library.

- claude_code +37: 20 Owned missing only there (capability-admission,
  ci-cd-and-automation, config-doctor, constraint-driven-development,
  data-lineage, documentation-and-adrs, doubt-driven-development,
  frontend-ui-engineering, improve-skill, knowledge-distillation-writer,
  market-data-contract-test, open-code-review-delegate,
  public-market-data-ingestion, quant-research-writer, review-router,
  risk-aging-review, risk-register, security-and-hardening, ship-checklist,
  spec-driven-development), 4 Owned on codex only (agent-swarm,
  convergence-engine, knowledge-base, planning-with-files), migration-buddy,
  and 12 upstream (`api-and-interface-design`, browser-testing-with-devtools,
  context-engineering, deprecation-and-migration, git-workflow-and-versioning,
  incremental-implementation, observability-and-instrumentation,
  shipping-and-launch, source-driven-development, birdview, open-code-review,
  gpt-image-2-style-library).
- codex +2: gpt-image-2-style-library, migration-buddy.
- hermes +11: answer-me-with-html, cli-anything, cli-hub-meta-skill,
  mermaid-design-review, pick-ui-library, prototype, review-animations,
  agent-swarm, convergence-engine, knowledge-base, planning-with-files.

## Live result

```text
managed: claude_code, codex, hermes (default symmetric); exceptions recorded: 14
evaluated: 97 packages (portable 91, bound 6); conform 97; missing 0 pairs; unexpected 0 pairs; unmanaged 0 pairs
not evaluated: candidate 17, no scope 110, bound without scope_harness 0, bound to an unmanaged harness 0, outside library 175
```

`intent.py --evaluate --check` exits 0. Tests: 96 pass in `tools/`; 23 pass
in `personal-agent-skills`.

Independent review of the code change (a reviewer that had not seen it, on a
copy of commit ce381ef) found that the `--check` tests covered only `missing`.
Tests were added for `unexpected`, `unmanaged`, `unused_exceptions` and
`--check --json`. Its other two notes are left as they are: an exception on a
not-evaluated package is still reported as unused (intended, it removes
nothing), and a missing intent file still exits 1 with a traceback
(pre-existing, outside this change).

## Not done or unproved

- `--check` is not yet wired into the `hindsight-daily-audit` prompt; that
  prompt is not edited by this session.
- No real task was run on the newly deployed pairs. In particular the
  chrome-devtools MCP server is not configured on this host, so
  `browser-testing-with-devtools` has no runtime tool on any harness yet.
- The 12 addyosmani overlap check was by reading the enabled plugin inventory
  and the skill bodies, not by measuring triggers.
- The 12 openclaw-source lineage records still carry `distribution` and
  `publisher_url` = NousResearch/hermes-agent while the Manager source is
  openclaw/openclaw since 2026-12-15; aligning them needs the openclaw pin and
  subpath and is left open.

## Follow-up (2026-12-19 04:2x CST, owner 「继续」)

- Native catalogs: `hermes skills list --enabled-only` lists all 11 new
  hermes pairs (212 enabled shown); `codex debug prompt-input` lists
  `gpt-image-2-style-library` and `migration-buddy`. Claude Code has no list
  command; its 37 links resolve. No real task was run on any new pair.
- Evidence ledger: 50 `pending` rows added for the new pairs (`layer` L2,
  `due` 2026-12-24, `since` 2026-12-19); the two pending
  `answer-me-with-html` rows were re-bound to the new `content_hash`
  `98529ff7bb17`. The Manager updated that package at 2026-12-18 21:59:09
  (audit_log 6285, `update`, "git; content changed"; library backup commit
  `6784f66`): the only change is `scripts/am.mjs` `VERSION` 0.6.4 → 0.6.5.
  Rows were pending, so no accepted evidence went stale.
- Lineage: the 12 openclaw-source records now carry `publisher_url`
  openclaw/openclaw, `publisher_subpath` `skills/<name>` and `publisher_pin`
  `f344db3c` (personal-agent-skills `f117a091`). Before the write, every file
  of each installed package was compared by git blob id with the openclaw
  tree at that commit (`gh api git/trees`): 12 of 12 equal. The earlier
  Hermes-distribution fields stay as history inside each record.
- Daily audit: `skills-consistency.py` now reports `intent` findings by
  calling `intent.evaluate()` on the deployments, candidates and lineage it
  already reads. It runs on the audit's Python 3.9 (`intent.py` imports
  without `tomllib`; `[[exception]]` is read by the `[[pin]]` line reader, and
  a test checks that reader against `tomllib` on the repository's file). The
  audit's prompt is unchanged: step 9 already runs this script.
- Result: `/usr/bin/python3 -I tools/skills-consistency.py --no-updates`
  exits 0 with new 0, accepted 8; through the audit's link the intent
  evaluation reads evaluated 97, conform 97, missing/unexpected/unused 0.
  Tests: 98 pass in `tools/`; 23 pass in personal-agent-skills.

## Independent review of the audit wiring (`63866ae`)

A reviewer that had not seen the change read a copy of `63866ae` and ran the
tests there (3.14) and the imports on 3.9. Its findings and the answers:

1. The three existing `read_state` tests reached the real home's lineage
   through the new intent read. `read_state` now takes `provenance`, and the
   tests pass an empty temporary folder.
2. The wiring had no test through `read_state`, and the 3.9 import path
   (`intent.py` without `tomllib`) had none on a 3.14 test run. Added
   `test_read_state_wires_the_intent_evaluation` and
   `test_intent_imports_on_a_python_without_tomllib`.
3. The line reader dropped a block headed `[[ exception ]]` or followed by a
   comment, and a quoted word in a comment inside `managed.harnesses` read as
   a harness. The header and field patterns now allow spacing and a trailing
   one-line comment, comments are stripped from the harness array, and
   `test_header_with_spacing_or_comment_is_read` covers it. Multi-line
   strings stay unsupported; the existing test against `tomllib` on the
   repository's file catches a layout the reader cannot read.
4. A missing provenance folder made every exception read as unused instead
   of an error. `read_intent` now raises, which the daily check reports as a
   `read_error` (exit 1).

After: 102 tests pass; `/usr/bin/python3 -I -m py_compile` passes for both
tools; the daily check on 3.9 exits 0 with new 0, accepted 8.
