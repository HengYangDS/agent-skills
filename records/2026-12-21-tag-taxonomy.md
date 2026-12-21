# 2026-12-21: Skills Manager tag taxonomy

The Skills Manager library tags were replaced on 2026-12-21 with a single-axis taxonomy: 15 tags, exactly one per skill, assigned by the primary deliverable. Live library state read 2026-12-21 15:49 CST; the assignment, an independent check and the verification are below.

## Summary

- 225 skills, 225 tag rows: 15 tags, one tag per skill, no untagged skill. Eight old tags were retired and six names were kept with new membership.
- Criterion: the kind of result a skill leaves the user (its primary deliverable or action), not its subject matter, tool or harness. Each skill was read through its description and, for 46 borderline skills, its SKILL.md body.
- Why `testing-review` held 16 skills before: the previous 14-tag pass used a loose definition ("verification") and put code review, test design and runners, browser automation, accessibility and screenshot audits, spec comparison, market-data contract validation and an SDLC handoff review in one bucket. That was this session's earlier assignment, not an upstream schema. The new scheme separates the three acts: `review` (judge an existing artifact or request), `testing` (build and run an executable check) and `debugging` (find the cause of a failure that already happened). The 16 former members now sit in `review` (10), `testing` (5) and `debugging` (1); the one dual-tagged one, `differential-review`, is `review`.
- 153 of 225 skills changed tag; 72 kept their tag string (their membership may still differ). Membership: review 28, development 25, agent-ops 24, operations 22, writing 19, planning 17, design 15, data 13, media 13, research 10, visualization 10, knowledge 9, testing 9, debugging 6, office 5.
- Applied with `skills-manager-cli --json skills tag set <skill> <tag>` for each changed skill (153 calls, 0 failures), then checked against the CLI list and a read-only SQLite read.

## Criterion

One axis, one tag per skill. A skill is tagged by what it leaves behind when it is done: a plan, a piece of evidence, a text, a design, a diagram, a media file, code, a dataset, an office file, a note, a verdict, a test result, a diagnosis, an operated system, or a changed agent. The tag vocabulary is the same for every harness and every upstream publisher.

## Decision rules

1. Primary deliverable over topic and tool. `xurl` and `hf-cli` are named after tools and act on the host, so they are `operations`; `duckdb-docs` answers from DuckDB documentation, so it is `data`; `apple-notes` manages a notes system, so it is `knowledge`; `animation-vocabulary` turns a vague motion description into its term, so it is `knowledge`, not `design`.
2. Evaluate, check, diagnose. A judgment on something that exists is `review`; an executable check and its result is `testing`; the cause of a failure that already happened is `debugging`. `web-design-reviewer` inspects a site and also applies source fixes; the inspection and verdict are its primary act, so `review`.
3. Judge a request, not only an artifact. `dependency-guard`, `automation-governance`, `capability-admission` and `quant-experiment-admission` give an admission verdict, so `review`.
4. Agent machinery versus host services. Skills, plugins, MCP, memory, sessions and context are `agent-ops`; a daemon, model runtime or CLI on the host is `operations`. `hermes-local-maintenance` maintains the agent itself (`agent-ops`); `hindsight-server-operations` and `local-model-ops` run host services (`operations`).
5. Library guidance is `development`. `ask-sonner` (a React toast library guide) and `pick-ui-library` (choosing and wiring a UI library) are library practice, so `development`; `ui-ux-pro-max`, `frontend-design`, `emil-design-eng` and the motion skills are `design`.
6. Prose over format. `codebase-onboarding`, `framework-builder` and `i-have-adhd` deliver text, so `writing`; `pptx`, `pptx-generator`, `docx`, `xlsx`, `pdf` deliver office files, so `office`.
7. Plan bookkeeping is `planning`. `data-department-work` (decision framing, risk escalation, work closure), `threat-mitigation-mapping` and `refactor-plan` produce a frame or a plan, so `planning`.
8. A suite keeps each member by its own deliverable. The HyperFrames skills are all `media`; the DuckDB skills are `data` except `install-duckdb` (`operations`); the Promptfoo skills are `testing` except `promptfoo-provider-setup` (`operations`).

## Tag definitions

| Tag             | What the skill leaves behind                                                                                                                                                                                                                   | Boundary                                                                                                                  |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `review`        | A judgment on an existing artifact or request: code review, security audit, design, accessibility and screenshot review, spec alignment, dependency and experiment admission, risk review, pre-ship check, motion review.                      | The output is findings or a verdict; it does not rewrite the subject or build executable checks.                          |
| `agent-ops`     | A change to the agent itself: skills, plugins, MCP, memory, sessions, context, multi-agent orchestration and handoff.                                                                                                                          | What changes is the agent's behavior and configuration, not a host service.                                               |
| `development`   | Code, architecture or software design: writing or changing code, API and module design, language/framework/library practice, performance, refactoring, reverse engineering, building CLIs and MCP servers, merge-conflict resolution.          | The deliverable is code, an architecture decision or a software design.                                                   |
| `operations`    | A changed system state or a completed tool action: install, configure, deploy, migrate, release, back up, maintain, and use a CLI or desktop tool: git and GitHub, mail, reminders, lights, screenshots, GUI driving, model runtimes, Hub CLI. | The deliverable is an operation on the host or a service.                                                                 |
| `writing`       | A text a person reads: technical docs, ADRs, PR descriptions, release notes, postmortems, runbooks, reports, memos, rewrites.                                                                                                                  | The deliverable is prose, not code, a diagram or data.                                                                    |
| `planning`      | A plan, spec, goal, decision, interview question set, risk register or task breakdown made before the work starts.                                                                                                                             | The output is a judgment or a plan, not a produced artifact.                                                              |
| `design`        | How an interface, brand, image or motion looks and behaves: UI/UX, visual style, themes, prototypes, motion implementation, image prompts, UI library use and choice.                                                                          | The deliverable is a visual or interaction design (including its code); it is not a diagram meant to explain information. |
| `data`          | Data read, converted, cleaned, queried, validated or traced; quant research data and experiment admission inputs; DuckDB reference.                                                                                                            | The object is data files, databases or data pipelines, not the stakeholder writeup or the chart.                          |
| `media`         | A time-based media artifact or presentation: video, audio, music, spectrograms, slideshows.                                                                                                                                                    | The deliverable has a timeline or plays as a presentation.                                                                |
| `research`      | Sourced facts gathered, verified or synthesized from outside sources: web, papers, feeds, social platforms, Notion sources, docs lookup.                                                                                                       | The input is the outside world; the output is evidence, not code or design.                                               |
| `visualization` | Information drawn or rendered so a reader understands it: architecture, flow and sequence diagrams, infographics, repo maps, explainer pages.                                                                                                  | The purpose is to explain information, not to be the product interface.                                                   |
| `testing`       | An executable check and its result: test design, browser and Playwright tests, contract tests, evals and red-team scans, backup and restore drills.                                                                                            | The output is a runnable check and its evidence.                                                                          |
| `knowledge`     | Notes and knowledge bases read, written or organized: Notion, Obsidian, Apple Notes, project knowledge bases, knowledge distillation.                                                                                                          | The object is a notes or knowledge system, not general prose.                                                             |
| `debugging`     | The root cause of a failure that already happened: debuggers, CI failure diagnosis, config drift diagnosis, terminal errors, live DOM inspection.                                                                                              | The output is a diagnosis.                                                                                                |
| `office`        | Word, Excel, PowerPoint and PDF files read, written or generated.                                                                                                                                                                              | The skill is defined by an office file format.                                                                            |

## Membership

### review (28)

`accessibility-audit`, `agentic-actions-auditor`, `archify-review`, `automation-governance`, `capability-admission`, `code-review`, `code-review-and-quality`, `dependency-guard`, `differential-review`, `doubt-driven-development`, `find-animation-opportunities`, `improve-animations`, `improve-codebase-architecture`, `open-code-review`, `open-code-review-delegate`, `quant-experiment-admission`, `review-animations`, `review-router`, `risk-aging-review`, `screenshot-qa`, `sdlc-review`, `security-best-practices`, `security-ownership-map`, `ship-checklist`, `spec-aligner`, `stride-analysis-patterns`, `supply-chain-risk-auditor`, `web-design-reviewer`

### agent-ops (24)

`agent-swarm`, `ce-handoff`, `cli-hub-meta-skill`, `codex-memory-curator`, `codex-thread-messaging`, `context-engineering`, `evaluation-methodology`, `find-skills`, `hermes-agent`, `hermes-agent-skill-authoring`, `hermes-local-maintenance`, `hindsight-coding-agent`, `hindsight-coding-agent-setup`, `improve-skill`, `manage-skills`, `marketplace-inventory-router`, `mcporter`, `migrate-to-codex`, `omh-memory-curation`, `opencode`, `owner-intent`, `read-memories`, `skill-stack-doctor`, `using-agent-skills`

### development (25)

`agent-merge-conflict-arbiter`, `ai-sdk`, `api-and-interface-design`, `api-contract-guard`, `api-integration-specialist`, `architecture-designer`, `ask-sonner`, `cli-anything`, `cli-creator`, `code-simplification`, `codebase-design`, `constraint-driven-development`, `convergence-engine`, `domain-modeling`, `incremental-implementation`, `mcp-builder`, `observability-and-instrumentation`, `performance-optimization`, `pick-ui-library`, `reverse-engineer-anything`, `rust-anything`, `security-and-hardening`, `source-driven-development`, `spike`, `write-swift`

### operations (22)

`apple-reminders`, `ci-cd-and-automation`, `cua-driver`, `deprecation-and-migration`, `email-inbox-triage`, `gh`, `gh-address-comments`, `git-history-backup`, `git-workflow-and-versioning`, `github`, `hf-cli`, `himalaya`, `hindsight-server-operations`, `install-duckdb`, `local-model-ops`, `migration-buddy`, `openhue`, `promptfoo-provider-setup`, `screenshot`, `shipping-and-launch`, `worktree-guardian`, `xurl`

### writing (19)

`analysis-memo-writer`, `architecture-decision-records`, `codebase-onboarding`, `documentation-and-adrs`, `documenting-legacy-codebases`, `framework-builder`, `humanizer`, `humanizer-zh`, `i-have-adhd`, `internal-comms`, `meeting-recap`, `quant-research-writer`, `technical-writing`, `write-pr-description`, `writing-changelogs`, `writing-clearly-and-concisely`, `writing-issues`, `writing-postmortems`, `writing-runbooks`

### planning (17)

`creative-ideation`, `data-department-work`, `define-goal`, `document-to-action-items`, `grilling`, `idea-refine`, `interview-me`, `meeting-action-items`, `notion-meeting-prep`, `notion-spec-to-implementation`, `planning-and-task-breakdown`, `planning-with-files`, `refactor-plan`, `risk-register`, `spec-driven-development`, `threat-mitigation-mapping`, `weekly-review-planning`

### design (15)

`animate`, `animate-expo`, `apple-design`, `canvas-design`, `claude-design`, `emil-design-eng`, `frontend-design`, `frontend-ui-engineering`, `gpt-image-2-style-library`, `hallmark`, `mobile-native`, `popular-web-designs`, `prototype`, `theme-factory`, `ui-ux-pro-max`

### data (13)

`attach-db`, `convert-file`, `data-cleaner`, `data-context-setup`, `data-lineage`, `duckdb-docs`, `jupyter-notebook`, `public-market-data-ingestion`, `query`, `read-file`, `run-provenance`, `s3-explore`, `spatial`

### media (13)

`figma`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `openmontage`, `remotion-best-practices`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `songsee`, `songwriting-and-ai-music`, `style-sampling`

### research (10)

`agent-reach`, `blocked-page-recovery`, `blogwatcher`, `competitor-news-monitor`, `grounded-citations`, `literature-search-arxiv`, `notion-research-documentation`, `product-price-monitor`, `research-synthesis`, `source-grounded-research`

### visualization (10)

`answer-me-with-html`, `archify`, `archify-pr`, `baoyu-infographic`, `birdview`, `diagram-design`, `fireworks-tech-graph`, `mermaid-design-review`, `repo-cartographer`, `show-me`

### testing (9)

`backup-and-restore-verification`, `browser-testing-with-devtools`, `dogfood`, `market-data-contract-test`, `playwright-cli`, `promptfoo-evals`, `promptfoo-redteam-run`, `promptfoo-redteam-setup`, `test-pilot`

### knowledge (9)

`animation-vocabulary`, `apple-notes`, `knowledge-base`, `knowledge-distillation-writer`, `llm-wiki`, `notion-knowledge-capture`, `obsidian-bases`, `obsidian-cli`, `obsidian-markdown`

### debugging (6)

`config-doctor`, `diagnose-ci-failures`, `inspecting-hermes-desktop-dom`, `node-inspect-debugger`, `python-debugpy`, `terminal-sense`

### office (5)

`docx`, `pdf`, `pptx`, `pptx-generator`, `xlsx`

## Retired and reused tag names

Retired (no longer in use): `agent-tooling`, `architecture`, `data-quant`, `engineering`, `machine-learning`, `productivity`, `security`, `testing-review`.

Kept, with new membership: `design`, `media`, `operations`, `planning`, `research`, `writing`. New: `agent-ops`, `data`, `debugging`, `development`, `knowledge`, `office`, `review`, `testing`, `visualization`.

## Applied and verified

- Resolver: `~/.skills-manager/bin/skills-manager-cli` with `.version` stamp 1.46.0.
- Writes: `skills tag set` for the 153 skills whose tag differed from the old scheme, then two corrections after the independent check (`capability-admission` to `review`, `animation-vocabulary` to `knowledge`); `skills tag list` returned the 15 new tags and no old one.
- Read-back: `skills list` 225 skills, each with exactly one tag and matching the final map (0 mismatches); `skills list --untagged` returned none; read-only SQLite on `skills-manager.db` showed `skill_tags` rows 225, 15 distinct tags, no skill with two tags.
- Rollback: the pre-change tags of all 225 skills were read into `/tmp/tagplan-1221/before.json` before the writes; a tag change is reversible with the same `skills tag set` command. The temporary files were removed after this record was written.

## Independent check

A fresh read-only agent that had not seen the assignment compared all 225 tags against the Criterion, Decision rules and Tag definitions, using the library descriptions and, for 20 uncertain skills, the SKILL.md body. It found two clear misclassifications, both corrected above: `capability-admission` was `agent-ops` and gives an admission verdict, so `review` (rule 3); `animation-vocabulary` was `design` and leaves a term, so `knowledge` (rule 1). It listed 19 borderline skills whose current tag follows the stated definitions and left them unchanged: `improve-animations`, `improve-codebase-architecture`, `stride-analysis-patterns`, `security-ownership-map`, `security-best-practices`, `security-and-hardening`, `skill-stack-doctor`, `marketplace-inventory-router`, `evaluation-methodology`, `cli-hub-meta-skill`, `opencode`, `shipping-and-launch`, `migration-buddy`, `constraint-driven-development`, `domain-modeling`, `spike`, `data-context-setup`, `jupyter-notebook`, `notion-meeting-prep`.

## Limit

Tags describe a skill's primary deliverable; a skill that spans two deliverables carries the tag of its main act only. The assignment was made by reading, not by invoking each skill; a skill whose description hides a second main act could need a second pass.
