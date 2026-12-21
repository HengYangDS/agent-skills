# 2026-12-21: personal-agent-skills necessity review and skills repositories

Read-only review of `~/projects/personal-agent-skills` made on 2026-12-21 21:2x CST after the owner asked (「按照最小充分原则，论证里面的 skills 存在的必要性」; 「按照道理，应该官方源优先，为何在 personal-agent-skills 有那么多本地变体？成因是什么？」; 「梳理下 projects 下面 skills 主题的仓库」). Nothing in that repository was changed. Usage figures are the genuine invocations of `records/2026-12-21-skill-usage-ranking.md` (read 14:28 CST).

## What the repository holds

- `skills/` holds 205 packages; every one has a parsing `provenance/<name>/lineage.json`. State: 113 `Upstream`, 92 `Owned` (60 host adaptation of upstream, 27 created on this host, 5 upstream unusable on this host).
- The live library takes 31 of the 205 from this repository (`source_ref` points at `HengYangDS/personal-agent-skills`): 30 `Owned` and 1 `Upstream` (`agent-reach`, pinned publisher plus host adaptation). 25 of the 31 are bound through the repository's git URL and 6 through the local checkout path (`/Users/yheng/projects/personal-agent-skills/skills/<name>`): `backup-and-restore-verification`, `git-history-backup`, `hermes-local-maintenance`, `hindsight-server-operations`, `local-model-ops`, `omh-memory-curation`. 30 of the 31 match the library copy file for file; `worktree-guardian` differs — the library copy carries the 12-14 host-facts paragraph (worktree roots, Codex worktree cleanup setting) that the repository copy lacks.
- 83 of the 205 are in the library but the library tracks another source: 57 `Upstream` publisher repositories and 26 `Owned`-state packages whose library source is now the publisher's repository (for example `planning-with-files` from OthmanAdi, `analysis-memo-writer` from imtiazrayhan/agentscamp-library). All 83 differ from the library copy.
- 91 of the 205 are not in the library at all: 55 `Upstream`, 36 `Owned`.
- Usage: 59 of the 205 have at least one genuine invocation. Among the 31 live ones, 29 were used and 2 never: `risk-aging-review`, `screenshot-qa`.

## Why so many local variants

1. Origin as the personal source. The repository began in July 2026 when Codex and Hermes agents on this host wrote skills and installed packages were captured. 27 `Owned` records say the package was created on this host (for example `agent-swarm` first written 2026-07-03, `spec-aligner`, `test-pilot`, `skill-stack-doctor`); other records describe maintenance of a captured workstation-local Skill.
2. The repository's one-source-class rule. `AGENTS.md` says local changes to an upstream package are not kept upstream, and a defect that makes upstream unusable here makes the package `Owned`, not patched; there is no third state. Any needed host adaptation therefore became an `Owned` package: 60 of the 92. Five packages are `Owned` because the upstream is unusable on this host: `accessibility-audit`, `config-doctor`, `improve-skill`, `knowledge-distillation-writer`, `migration-buddy`.
3. Official-source-first came later. The source-and-acquisition priority in `provenance/agents-installed-2026-09-30.md` prefers the publisher's own repository; on 12-20 the library re-pointed 17 skillssh packages to their official git repositories. After that, 83 repository packages are no longer the library source while the library tracks upstream.
4. Superseded copies were never retired from `skills/`. When the library moved to the upstream source, the older local package stayed in `skills/` beside its provenance. That is why the repository shows 92 `Owned` variants while the live library uses only 30 of them.

## Necessity under minimal sufficiency

Principle applied (owner's rule 「如非必要、勿增实体」): a package is necessary in `skills/` when it is the live source of a library skill whose function is used and is not supplied by another single owner. A package that is no longer the library source is history: its provenance stays, its live copy is redundant. A live skill with no use is not yet shown necessary.

### Group A: live source, 31 packages

29 are used and each carries a distinct deliverable; they are necessary as the source of an active library skill. Two have no genuine invocation, so their necessity is unproven: `risk-aging-review` sits next to `risk-register` (31 uses) and `screenshot-qa` next to `screenshot` (3 uses) and the browser-testing skills (`browser-testing-with-devtools`, `dogfood`, both 0 uses); both passed today's functional test. `worktree-guardian` is live but its repository copy is behind the library copy.

| Skill                             | Tag           | Uses | State    | Necessity                                 |
| --------------------------------- | ------------- | ---: | -------- | ----------------------------------------- |
| `config-doctor`                   | debugging     |  125 | Owned    | necessary (used, distinct deliverable)    |
| `test-pilot`                      | testing       |   69 | Owned    | necessary (used, distinct deliverable)    |
| `spec-aligner`                    | review        |   57 | Owned    | necessary (used, distinct deliverable)    |
| `terminal-sense`                  | debugging     |   47 | Owned    | necessary (used, distinct deliverable)    |
| `worktree-guardian`               | operations    |   33 | Owned    | necessary; repository copy behind library |
| `capability-admission`            | review        |   31 | Owned    | necessary (used, distinct deliverable)    |
| `agent-reach`                     | research      |   30 | Upstream | necessary (used, distinct deliverable)    |
| `skill-stack-doctor`              | agent-ops     |   24 | Owned    | necessary (used, distinct deliverable)    |
| `codex-thread-messaging`          | agent-ops     |   20 | Owned    | necessary (used, distinct deliverable)    |
| `agent-swarm`                     | agent-ops     |   15 | Owned    | necessary (used, distinct deliverable)    |
| `knowledge-distillation-writer`   | knowledge     |    7 | Owned    | necessary (used, distinct deliverable)    |
| `improve-skill`                   | agent-ops     |    6 | Owned    | necessary (used, distinct deliverable)    |
| `marketplace-inventory-router`    | agent-ops     |    6 | Owned    | necessary (used, distinct deliverable)    |
| `quant-experiment-admission`      | review        |    6 | Owned    | necessary (used, distinct deliverable)    |
| `quant-research-writer`           | writing       |    6 | Owned    | necessary (used, distinct deliverable)    |
| `git-history-backup`              | operations    |    4 | Owned    | necessary (used, distinct deliverable)    |
| `backup-and-restore-verification` | testing       |    3 | Owned    | necessary (used, distinct deliverable)    |
| `market-data-contract-test`       | testing       |    3 | Owned    | necessary (used, distinct deliverable)    |
| `omh-memory-curation`             | agent-ops     |    3 | Owned    | necessary (used, distinct deliverable)    |
| `accessibility-audit`             | review        |    2 | Owned    | necessary (used, distinct deliverable)    |
| `knowledge-base`                  | knowledge     |    2 | Owned    | necessary (used, distinct deliverable)    |
| `mermaid-design-review`           | visualization |    2 | Owned    | necessary (used, distinct deliverable)    |
| `public-market-data-ingestion`    | data          |    2 | Owned    | necessary (used, distinct deliverable)    |
| `review-router`                   | review        |    2 | Owned    | necessary (used, distinct deliverable)    |
| `convergence-engine`              | development   |    1 | Owned    | necessary (used, distinct deliverable)    |
| `hermes-local-maintenance`        | agent-ops     |    1 | Owned    | necessary (used, distinct deliverable)    |
| `hindsight-server-operations`     | operations    |    1 | Owned    | necessary (used, distinct deliverable)    |
| `local-model-ops`                 | operations    |    1 | Owned    | necessary (used, distinct deliverable)    |
| `migration-buddy`                 | operations    |    1 | Owned    | necessary (used, distinct deliverable)    |
| `risk-aging-review`               | review        |    0 | Owned    | unproven (no use; adjacent skills exist)  |
| `screenshot-qa`                   | review        |    0 | Owned    | unproven (no use; adjacent skills exist)  |

### Group B: Owned-state packages whose library source is now upstream (26)

The library uses the publisher's repository; the repository copy in `skills/` is a superseded local variant and differs from the library copy. Under minimal sufficiency it duplicates the active package; keep its lineage and move it out of `skills/`.

`planning-with-files` (405), `repo-cartographer` (50), `analysis-memo-writer` (41), `dependency-guard` (32), `risk-register` (31), `automation-governance` (15), `cli-anything` (7), `ui-ux-pro-max` (6), `migrate-to-codex` (3), `data-cleaner` (2), `review-animations` (2), `data-lineage` (1), `ci-cd-and-automation` (0), `cli-hub-meta-skill` (0), `constraint-driven-development` (0), `document-to-action-items` (0), `documentation-and-adrs` (0), `doubt-driven-development` (0), `frontend-ui-engineering` (0), `open-code-review-delegate` (0), `pick-ui-library` (0), `prototype` (0), `remotion-best-practices` (0), `security-and-hardening` (0), `ship-checklist` (0), `spec-driven-development` (0)

### Group C: Owned-state packages not in the library (36)

Not published or deployed; zero uses. No current consumer; retire from `skills/` and keep the lineage unless a need is named.

`agent-handoff-packet`, `agent-workstation-status`, `api-contract-tester`, `api-stitcher`, `changelog-miner`, `ci-fixer`, `context-pack`, `decision-log`, `design-sync`, `docs-whisperer`, `evidence-auditor`, `framework-designer`, `grill-me`, `incident-runbook`, `issue-gardener`, `local-provenance-index`, `manual-csv-lane`, `meeting-doc-writer`, `memory-curator`, `nightly-runner`, `ocr-and-documents`, `onboarding-map`, `ponytail-review`, `pr-narrator`, `productivity-first-resource-governance`, `prompt-harness`, `prompt-red-team`, `quant-data-lineage`, `refactor-lens`, `release-notes`, `research-synthesis-writer`, `router-benchmark-curator`, `security-threat-model`, `technical-writing-architect`, `test-driven-development`, `weekly-local-ops-sweep`

### Group D: Upstream-state packages (113)

- `agent-reach`: live source of the library package; necessary.
- 57 are in the library sourced from the publisher repository and differ from the repository copy; the repository copy is a duplicate capture.
- 55 are not in the library.

Under minimal sufficiency the repository's role for these is provenance; the `skills/` copy is not the source of any live package except `agent-reach`.

## Skills repositories under ~/projects

| Repository                                                                                                       | Remote                               | What it is                                                                                                                                                                              |
| ---------------------------------------------------------------------------------------------------------------- | ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `agent-skills`                                                                                                   | HengYangDS/agent-skills              | Skills governance: STANDARD.md, intent.toml, consistency and intent checks, records (this session's repository).                                                                        |
| `personal-agent-skills`                                                                                          | HengYangDS/personal-agent-skills     | Owned sources and provenance; 205 packages, 31 live library sources (above).                                                                                                            |
| `claude-skills`                                                                                                  | fork of xcrrr/claude-skills          | Upstream skills collection, 69 SKILL.md in 13 category folders; the library takes 4 packages from it (`architecture-designer`, `codebase-onboarding`, `data-cleaner`, `risk-register`). |
| `skills-manager`                                                                                                 | fork of xingkongliang/skills-manager | Skills Manager desktop app source, the library executor.                                                                                                                                |
| `skillsgate`                                                                                                     | skillsgate/skillsgate                | Third-party visual skill manager clone; no library package comes from it.                                                                                                               |
| `hermes-agent`                                                                                                   | fork of NousResearch/hermes-agent    | Hermes Agent product; bundles about 200 SKILL.md; 21 library packages come from it.                                                                                                     |
| `archify`                                                                                                        | fork of tt-a1i/archify               | Archify publisher repository; the library takes the archify skill from it.                                                                                                              |
| `architecture-publisher`                                                                                         | local                                | Architecture Publisher product; ships `skills/architecture-publisher`.                                                                                                                  |
| `agentic-workstation-notes`                                                                                      | HengYangDS/agentic-workstation-notes | Workstation notes; holds the `owner-intent` skill (`intent-and-communication/skill`).                                                                                                   |
| `ai-agent-book`                                                                                                  | bojieli/ai-agent-book                | Book repository; 24 SKILL.md are book examples, not a library source.                                                                                                                   |
| `browser-use`, `context-mode`, `code-review-graph`, `semantica`, `teamai-cli`, `understand-anything`, `repowise` | upstream clones                      | Product repositories that bundle their own skills (7, 9, 8, 18, 7, 10, and plugins respectively); none is a library source.                                                             |
| `dmgr`, `ethos`, `multica`, `rethinking-work`, `data-department-work-guidelines`, `data-department-recruitment`  | owner repositories                   | Project-bound skills under `.claude/skills` or `.agents/skills`; not library packages.                                                                                                  |
| `handoffs`                                                                                                       | local                                | Dated handoff records, not a skills repository.                                                                                                                                         |

Worktree and `-candidate-dev` siblings (`agentic-workstation-notes-worktrees`, `architecture-publisher-candidate-dev`, `ethos-candidate-dev`, and so on) are copies of the repositories above, not separate skills sources.

## Applied

On the owner's 2026-12-21 instruction 「移出非活源」 the 174 non-live packages were removed from `skills/` in `personal-agent-skills` commit `df01e578` (pushed to main): 83 in the library whose source is elsewhere and 91 not in the library. Each `provenance/<name>/lineage.json` gained a `retired_20261221` record (owner words, reason, library id and source where present, last content `c2acd479:skills/<name>`, restore instruction). `skills/` now holds the 31 live packages. `deno task check` and `deno task test` (23 passed) ran after the change; the library, Skills Manager database and deployments were not touched. On the owner's follow-up 「把 worktree-guardian 的仓库副本同步到库副本」 the repository copy was set to the library copy byte for byte (commit `ef54775f`); `skills update worktree-guardian` then reported `up_to_date` and the two copies still match.

## Limit

Duplication judgements come from names, descriptions and the tag taxonomy, not from a task comparison of each pair. Usage is the 14:28 ranking snapshot; the library state was read through the Manager CLI on 12-21 evening. Whether the owner wants the 91 non-library and 83 superseded packages removed from `skills/` is a decision not taken here.
