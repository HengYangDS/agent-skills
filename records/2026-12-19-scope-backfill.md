# Scope backfill of the 109 unscoped library packages (2026-12-19 05:0x–05:2x CST)

The owner said 「继续」 on 2026-12-19. The open item was that 109 deployed
library packages had no `state`/`scope` in their lineage, so the intent check
covered only 97 packages. This record holds what was written, which
exceptions were added or removed, and what was deployed.

## Lineage records (personal-agent-skills)

- 66 new records under `provenance/<Manager name>/lineage.json`, 43 existing
  records extended. Every one carries the minimal schema; earlier fields stay
  as history. Where a record already had `observed_at_utc`, that time is kept
  and the scope reading is dated in `scope_observed_at_utc`.
- Publisher fields come from the Manager database (`source_ref`,
  `source_subpath`, `source_revision`); `reverse-engineer-anything` names the
  shipping tool (rea-agents 7.2.0, `github.com/morluto/rea`).
- Licence: the package's own licence file or field first, then the record's
  earlier publisher fields, then the publisher repository's licence read with
  `gh api repos/<repo>/license` (recorded in `license_source`). Three stay
  `unknown`: `ai-sdk` (vercel/ai reports NOASSERTION),
  `writing-clearly-and-concisely` (obra/the-elements-of-style has no licence),
  and the two Owned packages below.
- Owned: `owner-intent` (created here, in the owner's notes repository,
  first commit `b4c0d76` on 2026-11-19) and `openmontage` (no source found:
  OpenMontage at `08e2151f` ships no `.runtime/agent-skill`; the question
  stays open).
- Scope is judged on the installed library copy under `STANDARD.md`. Bound:
  `cli-creator`, `codex-memory-curator`, `define-goal`, `jupyter-notebook`
  (codex) and `read-memories` (claude_code); each record cites the lines.
  The other 104 are portable; where a harness token appears, the record says
  why it does not bind (for example `agent-merge-conflict-arbiter` has a
  standalone shape beside its optional Hermes `delegate_task`/`kanban_` shape,
  and `pdf` calls `web_extract` only as a first try with local extractors as
  the fallback). The earlier per-spec review had called these two and
  `creative-ideation` bound on the publishing repository; that is the reading
  `STANDARD.md` rules out.
- Seven Manager names differ from their library folders. The record is kept
  under the Manager name, which deployment, the evidence ledger and
  `intent.toml` use, and names the folder in `library_folder`. For `docx` and
  `pdf` the existing record under that name described a retired package; a
  dated note `library_package_20261219` says so.

## Exceptions (`intent.toml`, now 28)

Removed: `improve-skill`/codex. Its reason said Codex is served by the
official plugin-eval plugin, but `codex plugin list` on 2026-12-19 shows
`plugin-eval@openai-api-curated` not installed. It was deployed to codex.

Added, 15 in all, with the evidence in each reason:

- `elsewhere` on claude_code and codex for `docx`, `pptx`, `xlsx`, `pdf`
  (Claude Code's bundled anthropic-skills; Codex's enabled documents,
  presentations, spreadsheets and pdf plugins), and for `pptx-generator`
  (same job).
- `elsewhere`: `frontend-design`/claude_code (bundled
  anthropic-skills:frontend-design), `mcp-builder`/claude_code (enabled
  mcp-server-dev plugin), `differential-review`/codex (enabled codex-security
  plugin's security-diff-scan).
- `no_facility` on hermes for `i-have-adhd` and `show-me`: both are
  manual-only (`disable-model-invocation: true`) and Hermes has no reader for
  that field in its source, so the model could start them unasked.

The `package` field is now documented as the Manager's package name.

## Deployments

Dry-run first for each harness; no name collided on any harness.

- claude_code +35, codex +23, hermes +6 (64 pairs; lists in the dry-run and
  deploy receipts under `/tmp/backfill-20261219/`).
- Links: 64 of 64 resolve to a library `SKILL.md` (two Claude and two Codex
  links are named by folder: `merge-reconciler`, `ideation`).
- Native catalogs: `codex debug prompt-input` lists all 23; `hermes skills
  list --enabled-only` lists all 6; this Claude Code session's skill list
  update shows all 35.
- Evidence ledger: 64 `pending` rows (`layer` L2, `due` 2026-12-24), bound to
  each package's current `content_hash`.

## Result

```text
managed: claude_code, codex, hermes (default symmetric); exceptions recorded: 28
evaluated: 206 packages (portable 195, bound 11); conform 206; missing 0 pairs; unexpected 0 pairs; unmanaged 0 pairs
not evaluated: candidate 17, no scope 1, bound without scope_harness 0, bound to an unmanaged harness 0, outside library 175
```

`--check` exits 0. The one package without scope is `baoyu-infographic`, an
open candidate with no deployment. Daily check on 3.9: new 0, accepted 8,
exit 0. Tests: 102 pass in `tools/`; 23 pass in personal-agent-skills.

No code changed in this batch, so no independent code review was run. The
commit message of `2efcf13` says 14 exceptions were added; the count is 15
(the `differential-review`/codex block was added after the first count).

## Not done or unproved

- No real task ran on any of the 64 new pairs.
- `reverse-engineer-anything` on claude_code and hermes: neither has the
  `rea` MCP server registered (Codex has it). The body says so itself and
  plans `rea setup` when tools are absent, so it was deployed; whether that
  setup path works there is unproved.
- `browser-testing-with-devtools` still has no chrome-devtools MCP server on
  any harness; that decision is the owner's.
