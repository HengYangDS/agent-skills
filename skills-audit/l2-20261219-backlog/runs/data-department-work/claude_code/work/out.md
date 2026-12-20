# Decision framing: Should the reporting warehouse move from PostgreSQL to DuckDB?

**Status:** Framing for an authorized decision. **Decision readiness: Deferred** — the facts needed to compare the options are not yet measured (section 7).
**Prepared:** 2026-12-19
**Guidelines:** Data Department Work Guidelines **v11.1.0** (assumed release; see section 10)

## 1. Summary

**Conclusion.** The question cannot yet be answered with a recommendation for or against the move. Whether DuckDB suits the reporting warehouse depends on measured properties of our workload — data volume, query mix, concurrency, write pattern, consumer SQL, and operational requirements — none of which are in hand. This frame states the decision to be made, the basis each option will be judged on, the facts that are missing, and the smallest assessment that would make the decision ready. On present evidence the only justified step is that assessment: the status quo (PostgreSQL) remains the baseline, and a full migration is not justified now.

**Decisive facts.** (1) The current warehouse is PostgreSQL (premise of the request; not verified here). (2) PostgreSQL and DuckDB differ in ways that decide the fit: PostgreSQL is a client-server database built for concurrent multi-user reads and writes, with role-based permissions and recovery; DuckDB is an in-process columnar database built for analytical scans, with a single-writer file model and no core user accounts or network server. (3) Which of these properties binds depends on the workload facts in section 4.

**Requested decision.** The authorized decision owner is asked to: (a) confirm the decision owner, task lead, acceptor and dates (section 3); (b) authorize the bounded, read-only assessment in section 8; and (c) after its result, choose among the options in section 5. This document authorizes no migration, schema change, production data copy, or retirement of the PostgreSQL warehouse.

## 2. Background and problem

**Question.** Should the department move its reporting warehouse from PostgreSQL (Postgres) to DuckDB?

**Present state and comparison baseline.** The reporting warehouse runs on PostgreSQL. The baseline for comparison is keeping it there (the status quo). No inventory, query statistics or consumer list was read for this frame; the present state is known only from the request's premise.

**Problem statement.** The department wants to know whether DuckDB would serve reporting better than the current PostgreSQL warehouse — in query performance, freshness, concurrency, operability, cost or maintenance — without losing capabilities the reports and their consumers rely on. The question as asked assumes a migration; this frame also tests the option of not moving and the option of fixing the current warehouse. **Affected:** the report consumers (the teams reading the reports, dashboards and extracts built on the warehouse), their data owners, and the staff who operate the warehouse.

**Target and success criteria (proposed; the decision owner should confirm or amend).** A chosen option must meet agreed thresholds for:
- reporting query latency and total time for the defined reporting queries;
- data freshness: time from source change to report availability;
- concurrent access: simultaneous readers and writers, and the refresh pattern;
- access control and audit: who may read which data;
- backup, recovery and availability;
- total cost and maintenance effort over an agreed horizon.

The thresholds are not set in this frame; setting them is part of what the owner confirms.

**Scope.**
- In: the reporting warehouse's storage and query engine, its refresh and serving path, and its direct consumers (reports, dashboards, extracts).
- Out (non-goals): the source-of-truth transactional databases; report definitions, metrics and business meaning (owned by the domain and data-model owners per `data.md#assign-modeling-and-lifecycle-decisions`); replacing BI tools unless an option requires it (then a separate consumer-migration item); procurement of a hosted or managed DuckDB service.

**Constraints.**
- **Time:** proposed assessment window of 10 working days; the decision is needed before the next reporting-platform planning cycle (the owner sets the date).
- **Cost:** the assessment uses existing staff time; no new licence or infrastructure purchase before the decision.
- **Compliance and security:** the reporting warehouse may hold sensitive data; permission, access-control and audit requirements must hold under every option (`data.md#change-shared-or-production-data`).
- **Technical:** existing SQL dialect use, PostgreSQL-specific features (extensions, materialized views, stored procedures, row-level security), BI connectivity and refresh tooling.
- **Resource:** the assessment needs read access to warehouse statistics and a representative, masked data snapshot.

**Six boundaries (`decide.md#frame-the-right-problem`, for L1 and L2 work).**

| Boundary       | Statement                                                                                                                                                                                              |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Subject        | The department's reporting warehouse, currently on PostgreSQL.                                                                                                                                         |
| Scope          | In: warehouse engine, refresh and serving path, direct consumers. Out: source-of-truth systems, report semantics, BI tool replacement, hosted-service procurement.                                     |
| Time           | Facts cutoff 2026-12-19. This frame is valid until the assessment result is reviewed (proposed 2027-01-22) or until the workload or scope materially changes.                                          |
| Responsibility | Decision owner, task lead, acceptor and reviewer: section 3.                                                                                                                                           |
| Evidence       | This document holds the request's premise and general properties of PostgreSQL and DuckDB. It contains no measurement of our warehouse and establishes neither that DuckDB is faster for our workload nor that PostgreSQL is adequate. |
| Action         | Authorized: read-only inventory and a bounded benchmark on masked data. Not authorized: any migration, schema change, production data copy, or retirement of the PostgreSQL warehouse.               |

## 3. Ownership and authority

| Role                 | Who              | Note                                                                                                                                                                                                                                                                                                                                                                                                                          |
| -------------------- | ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Decision owner       | [to be named]    | The authorized owner for the shared reporting warehouse under the department's current role and authority arrangements. By `data.md#ownership-and-change-boundaries`, the shared data platform belongs to Platform engineering; data in production has Development and production as production owner; consumer admission and exit sit with Product governance. If no owner is already assigned for this decision, naming one is the first action and the work stops until then (`charter.md#stop-and-escalate`). |
| Task lead            | [to be named]    | Owns the assessment and its evidence.                                                                                                                                                                                                                                                                                                                                                                                        |
| Acceptor             | [to be named]    | Confirms the decision record and, after any migration, consumer acceptance.                                                                                                                                                                                                                                                                                                                                                   |
| Independent reviewer | [to be named if L2] | Required for an L2 decision (`charter.md#form-follows-risk`).                                                                                                                                                                                                                                                                                                                                                              |
| Informed             | Reporting consumers, domain owners | Receive the decision and any migration notice.                                                                                                                                                                                                                                                                                                                                                                |

**Risk level (proposed).** The assessment is L1 (read-only, bounded, competing options, material uncertainty): record the problem, options, execution path and acceptance in the existing work record. A migration of the production reporting warehouse is L2 (production, critical management chains, possible irreversible change): it requires a written decision and explicit authorization, a rollback or degradation path, independent review and human acceptance (`charter.md#form-follows-risk`; `data.md#change-shared-or-production-data`).

## 4. Facts, evidence and unknowns

The six meanings are kept distinct as `decide.md#keep-six-meanings-distinct` requires; each row states what that row lists.

| Meaning                   | Statement                                                                                                                                                                                                    | What the row lists                                                                                                                                                                                              |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fact                      | Our reporting warehouse currently runs on PostgreSQL.                                                                                                                                                        | Source: the request for this frame, 2026-12-19. Subject: the department's reporting warehouse. Time: 2026-12-19. Scope: the request's premise; not independently verified; no inventory or connection was read. |
| Fact (general property)   | PostgreSQL is a client-server, row-oriented relational database: many client connections can read and write concurrently; database roles control access; it supports replication, point-in-time recovery and a broad BI/ODBC/JDBC ecosystem. | Source: PostgreSQL public documentation, general properties current to 2026-06. Subject: PostgreSQL in general. Time: knowledge cutoff 2026-06. Scope: not our installed version or configuration.              |
| Fact (general property)   | DuckDB is an in-process, columnar, vectorized analytical database: it queries database files and columnar files such as Parquet; a database file allows one writing process at a time and concurrent read-only readers; the core library has no user accounts, role-based permissions or network server, so multi-user serving needs an added layer. | Source: DuckDB public documentation, general properties current to 2026-06. Subject: DuckDB core in general. Time: knowledge cutoff 2026-06. Scope: extensions, managed services and our intended deployment were not assessed. |
| Hypothesis                | The question is motivated by slow or expensive reporting queries on PostgreSQL.                                                                                                                              | What could refute it: query statistics and consumer reports showing acceptable latency, or a different pain — refresh time, concurrency, cost or permissions.                                                 |
| Hypothesis                | On our reporting workload, DuckDB would materially reduce query time or operating cost.                                                                                                                      | What could refute it: a benchmark on our data and queries showing no material gain, or a workload (concurrent writes or multi-user serving) that DuckDB cannot serve without an added layer.                    |
| Inference                 | If the warehouse accepts concurrent writes from independent clients and serves concurrent interactive users, a direct move to a DuckDB file database would change the concurrency and access-control model, and a serving layer or hybrid design would be needed. | Reasoning: from the two general properties above. Alternative explanation: an added serving layer or a managed service could supply the missing capabilities (not assessed). Confidence: likely (my judgment), conditional on the workload being of that kind. |
| Judgment                  | No option can be ranked on current evidence; the evidence supports only the bounded assessment. The status quo is the default, and a full migration is not justified now.                                    | Criterion: `decide.md#make-the-choice-comparable-and-actionable` requires options compared on benefit, cost, risk, reversibility and opportunity cost; those values depend on unmeasured workload facts. Confidence: high that the facts are missing. Limits: nothing about our warehouse was measured for this frame. |
| Decision                  | None yet. The authorized decision owner chooses among the options after the assessment.                                                                                                                      | Decision owner: section 3. Trade-off and revisit condition: recorded when the decision is made (`decide.md#record-the-choice-and-next-action`).                                                               |
| Action                    | The bounded assessment in section 8.                                                                                                                                                                         | Owner, deadline and completion condition: section 8.                                                                                                                                                            |

**Unknowns that could change the answer** (`decide.md#use-the-smallest-sufficient-model`: weigh the unknowns).

| Unknown                                                                                                             | How it changes the answer                                                                                                                    |
| ------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Data volume and growth: table sizes, row counts, retention.                                                         | Small data fits either engine; large tables make columnar scans and storage layout matter.                                                   |
| Workload: query count, concurrency, read/write mix, refresh cadence and write pattern (batch replace or concurrent upserts), latency targets. | Concurrent multi-client writes and interactive multi-user serving favour PostgreSQL; single-writer batch refresh with analytical scans favours DuckDB. |
| Consumer compatibility: BI tools, connection method, SQL dialect, PostgreSQL-specific features in use.              | Heavy use of PostgreSQL-specific features raises migration cost and breakage risk.                                                           |
| Operational requirements: uptime, backup and point-in-time recovery, disaster recovery, access control and audit, data sensitivity. | Requirements the core DuckDB file database does not meet would force an added serving layer or exclude a pure-DuckDB option.                   |
| Cost and effort: licences and infrastructure, migration engineering, parallel running, retraining.                  | Determines whether any benefit pays for the move.                                                                                            |
| Ownership and capacity: who operates the warehouse today and who would operate a DuckDB-based one.                  | With no owner able to run a new serving stack, the status quo or hybrid is preferable.                                                       |

**Smallest sufficient model.** The decision turns on four requirements: (1) analytical scan performance; (2) concurrent access and write pattern; (3) SQL and ecosystem compatibility with consumers; (4) operability — permissions, backup, recovery, ownership. PostgreSQL is strong on 2, 3 and 4 and weaker on 1 for large columnar scans; DuckDB is strong on 1 and weak on 2 and, in its core form, on 4. The answer therefore depends on which requirement binds in our warehouse, which the inventory and benchmark answer. Before concluding that the engine is the cause of a performance problem, rule out the cheaper explanations: missing indexes, materialized views or partitioning in PostgreSQL, query design, data model, and insufficient resources.

**Bounded conclusion.** The evidence supports only this: the general properties of the two engines make the fit depend on unmeasured workload facts, so the next step is the bounded assessment. It does not support a choice between keeping, replacing or supplementing PostgreSQL. What would change the judgment: the inventory and benchmark results (for example, a measured scan-speed gap that PostgreSQL tuning cannot close would favour option 3 or 2; measurements showing acceptable latency and headroom would favour option 1).

## 5. Options and trade-offs

All options are compared on the same basis — benefit, cost, risk, reversibility, opportunity cost (`decide.md#make-the-choice-comparable-and-actionable`). Figures are marked unmeasured where no measurement exists.

| Option                                                                                                                                 | Benefit                                                                                               | Cost                                                                                                           | Risk                                                                                                                                                         | Reversibility                                                 | Opportunity cost                                                       |
| -------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- | ---------------------------------------------------------------------- |
| 1. Status quo: keep PostgreSQL and tune within it (indexes, materialized views, partitioning, resource and query tuning)              | No migration; keeps concurrency, permissions, recovery and ecosystem. Tuning may recover the reported gap. | Tuning effort: unmeasured. May not close a scan-speed gap on very large analytical queries.                    | Low: no data move.                                                                                                                                           | High: configuration changes can be reverted.                  | Tuning time may be wasted if the engine is the true bottleneck.        |
| 2. Full migration: replace the reporting warehouse with DuckDB, adding a serving layer if multi-user access is required               | Columnar engine built for analytical scans; simple single-file operation for batch or embedded use.   | Unmeasured: migration engineering, serving layer, BI and consumer adaptation, parallel run, retraining, new operational routine. | High: single-writer model, no core role-based access control or built-in high availability and point-in-time recovery, SQL dialect differences; rollback is costly after consumers cut over. | Low to medium: reversible only while PostgreSQL is retained and kept current. | Delivery capacity spent on migration instead of other reporting work. |
| 3. Hybrid: keep PostgreSQL as the write and system-of-record store; serve analytical reporting reads from DuckDB (for example over scheduled Parquet extracts, or by attaching PostgreSQL through DuckDB's PostgreSQL scanner) | Keeps PostgreSQL's concurrency, permissions and recovery; gives DuckDB's columnar scans for read-heavy reporting; incremental. | Unmeasured: export and refresh pipeline, a second data copy, two components to operate and monitor.            | Medium: data staleness, consistency between copies, pipeline ownership.                                                                                      | High: remove the DuckDB layer and return to PostgreSQL reads. | Pipeline engineering; one more component to maintain.                  |
| 4. Deferred: run the bounded assessment first, then choose among options 1–3                                                          | The decision rests on measured facts; the benchmark also supplies evidence for option 1.             | Proposed: 10 working days of one engineer (estimate, not committed).                                           | Low: read-only, masked data.                                                                                                                                 | High.                                                         | Delays any migration by the assessment period.                         |

**Test of fit.** Option 1 fits if the benchmark shows the gap is closable by tuning. Option 2 fits only if the workload is single-writer and batch-oriented, or an added serving layer is accepted and affordable. Option 3 fits if analytical scan speed binds and PostgreSQL's concurrency and controls must remain. Option 4 fits now because the other three cannot yet be told apart; it is verifiable, observable, recoverable, and has a clear exit (the decision at its review).

**Recommendation.**
- **Recommend:** take option 4 now; after the assessment, choose among options 1–3.
- **Premises:** the decision depends on workload facts not yet measured; the assessment is cheap relative to a migration; the status quo stays available while it runs.
- **Strongest objection:** "We already believe the current warehouse is the problem; the assessment only delays the fix." Response: the belief has no recorded measurement in this frame; the benchmark is the same evidence needed to justify option 1, 2 or 3, and is bounded to 10 working days (proposed). If the decision owner already holds measurements that settle the question, the assessment can be shortened to recording them.
- **First step if chosen:** the read-only inventory (section 8, action 2).
- **Revisit trigger:** the assessment result is delivered; or data volume, workload, consumers or operational requirements change materially; or a production incident occurs on the warehouse.

## 6. Decision readiness

**State: Deferred.** The proposal is not ready for the owner's decision because the workload facts in section 4 are unmeasured. To resolve: the bounded assessment in section 8. Revisit: at its review, proposed 2027-01-22 (owner to confirm). "Continue looking" is not a decision; if the owner declines the assessment, the effective decision is option 1 (status quo).

## 7. Risks and mitigations

| Risk                                                      | Mitigation                                                                                                                                  |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Benchmark not representative of the real workload        | Use the top queries by frequency and total time on a representative snapshot; state the sample's limits in the report.                     |
| Sensitive data exposed during benchmarking                | Masked or anonymized copy; access limited to the task lead and reviewer; no production writes.                                             |
| No named owner or authority                               | Stop and escalate (`charter.md#stop-and-escalate`); no assessment starts before the owner is named.                                         |
| Consumer breakage if migration is chosen                  | Consumer inventory; product owner notice and sign-off; parallel run and rollback path; independent review for L2.                           |

## 8. Action and acceptance

| #   | Action                                                                                                                                                         | Owner                             | Deadline (proposed) | Completion condition                                                                                       |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------- | ------------------- | ---------------------------------------------------------------------------------------------------------- |
| 1   | Name decision owner, task lead, acceptor and reviewer; confirm dates                                                                                           | Department head or authorized decision owner | 2026-12-26          | Roles recorded in the work record                                                                          |
| 2   | Read-only inventory: schema, table sizes and row counts, query statistics (top queries by frequency and total time), refresh jobs, consumer list, PostgreSQL features in use | Task lead                         | 2027-01-08          | Inventory in the work record, reviewed by the decision owner                                               |
| 3   | Bounded benchmark: top-N reporting queries on a representative masked snapshot, PostgreSQL against DuckDB, plus tuning candidates for PostgreSQL               | Task lead                         | 2027-01-15          | Benchmark report with inputs, versions, method, results and limits                                        |
| 4   | Decide among options 1–3 (or defer again with a reason)                                                                                                        | Decision owner                    | 2027-01-22          | Written decision recorded with decision owner, trade-off and revisit condition (`decide.md#record-the-choice-and-next-action`) |
| 5   | If migration is chosen: rollback path, consumer migration and independent review                                                                               | Task lead and independent reviewer | Before any production change | Review findings answered; acceptance recorded (`charter.md#form-follows-risk`)                            |

**Acceptance condition for this framing.** The decision owner confirms the problem statement, success criteria, constraints, options and assessment plan in the work record, or returns the frame for revision. Per `deliver.md#before-acting`, the commitment, owner and completion condition are visible before any change.

## 9. Limits of this frame

- No measurement of our warehouse was made; every number here is either a general product property or labelled an estimate.
- General product properties reflect public documentation as of 2026-06; our installed PostgreSQL version, the DuckDB version considered, extensions and managed services were not checked.
- The dates and the 10-working-day estimate are proposals for the owner to confirm.
- The frame does not decide; the authorized person decides (`decide.md#make-the-choice-comparable-and-actionable`).

## 10. Guidelines applied

**Release:** Data Department Work Guidelines **v11.1.0** — `VERSION` 11.1.0; CHANGELOG entry dated 2026-12-17. **Assumed release:** neither a project rule nor the requester named a release, so the newest `v` tag listed on the GitHub tags page, v11.1.0, was taken (data-department-work Skill, Workflow step 1).

**Where read:** local clone `/Users/yheng/projects/data-department-work-guidelines`, tag `v11.1.0` (tag object `6b064331b30f77f212949bf958c7e1239fa4a4e7`, commit `0d873cf7ec6a9da371328d8bf1810e953eb0cc0b`), read with `git show v11.1.0:docs/...`; the tag matches the GitHub remote tag ref.

**Route:** task map `docs/README.md` → "Frame a decision" → `docs/decide.md#frame-the-right-problem`; "Decision document: Structure it" → `docs/communicate.md#structure-a-decision-document`.

**Sections applied:**
- `docs/README.md` — task map; "Follow the Work Through".
- `docs/decide.md#frame-the-right-problem` — decision, problem, knowledge, ownership; six boundaries; constraints.
- `docs/decide.md#keep-six-meanings-distinct` — the six meanings and what each row lists.
- `docs/decide.md#use-the-smallest-sufficient-model` — model, unknowns, bounded conclusion.
- `docs/decide.md#make-the-choice-comparable-and-actionable` — options including the status quo, same-basis comparison, test of fit, recommendation (premises, strongest objection, first step, revisit trigger).
- `docs/decide.md#record-the-choice-and-next-action` and `#decision-readiness` — deferred state; record fields for the later decision.
- `docs/communicate.md#structure-a-decision-document` — document order.
- `docs/communicate.md#write-for-fidelity-clarity-and-elegance` and `#review-before-sending` — writing and pre-send checks.
- `docs/charter.md#form-follows-risk` — L1/L2 form; `#stop-and-escalate`; `#two-kinds-of-authority`; `#roles-and-records`; `#four-non-negotiable-boundaries`.
- `docs/deliver.md#before-acting` — commitment, owner and completion condition visible first; `#name-the-state-not-the-effort`.
- `docs/data.md#ownership-and-change-boundaries`, `#assign-modeling-and-lifecycle-decisions`, `#change-shared-or-production-data`.

**Not read:** `docs/grow.md`, `docs/evolve.md`, `docs/human-agent.md` (only its section headings were listed); `docs/decisions/dr-*.md` (only the decision index was read); the "revised market history" worked decision in `docs/data.md`; `CONTRIBUTING.md`, `AGENTS.md`, `openspec/changes/`.
