# Decision Frame: Moving the Reporting Warehouse from PostgreSQL to DuckDB

Status: Blocked — frame for the authorized decision owner; not decision-ready until the evidence gaps in §3 are closed.
Framed: 2026-12-31.

## 1. Conclusion, Decisive Facts, and Requested Decision

The question is whether the department should replace PostgreSQL with DuckDB as its reporting warehouse. On the evidence read for this frame, no current-state facts about the warehouse, its workload, its consumers, or its costs were available, and no authorized decision owner or deadline was named. The decision is therefore **not ready**: a full replacement should not be approved now, because the facts that would separate the options have not been collected.

**Recommendation (for the owner's decision, not itself a decision):** keep PostgreSQL as the system of record and serving store, and authorize a bounded evaluation of DuckDB as an analytical query layer over Parquet extracts (Option 3), with a full replacement (Option 2) revisited only if that evaluation passes stated checks. If the owner declines a two-engine arrangement, the default is the status quo (Option 1) until the gaps close.

**Requested decision:** the authorized decision owner chooses among the options in §5 and names the task lead, acceptor, and deadline. No production change is authorized by this document.

## 2. Background, Problem, Scope, and Constraints

**Decision.** Who must decide what, and by when: not settled here. The decision right belongs to the authorized decision owner under the charter's authority order, on the recommendation of the technical owner for the shared platform and the product owner for the reporting consumers. Names and deadline were not supplied; they are a gap the framing owner must fill before the decision is put. The decision is needed before any production cutover, consumer notice, or retirement of the PostgreSQL reporting path.

**Problem.** The subject is the reporting warehouse that serves the department's reporting consumers: its query performance, concurrency, operating cost, access control, and maintenance burden. Affected parties are report authors, downstream consumers of critical management reports, the platform and production owners, and governance (permissions and exit). Present state, comparison baseline, target, success criteria, non-goals, and constraints are listed below; the present-state facts are unknown and named as unknowns.

**Present state / baseline.** Not observed in this session. Required: PostgreSQL version, topology, data volume and growth, workload mix (read/write, concurrency, batch windows), critical reports and their SLAs, extensions in use, access model, and current cost.

**Target and success criteria.** Not yet agreed. Proposed criteria for the owner to accept: reporting queries meet stated latency and freshness at the agreed concurrency; permissions and audit meet the same or a stricter standard; recovery path is demonstrated; total operating and migration cost is justified against the status quo.

**Non-goals.** Moving transactional/operational stores, changing business metric definitions, changing reporting semantics, and retiring any report interface are outside this frame.

**Constraints that must be named.** Time (decision and migration windows), cost (licence, compute, storage, staff), compliance (data residency, access, retention), technical (version support, SQL compatibility, concurrency, ecosystem/tooling), and resource (engineering capacity, on-call). Unknown at framing; the technical and compliance constraints must be verified against the current stable releases and the department's policies before a choice is recommended.

**Risk level (preliminary).** Probably L2 (high risk): the reporting warehouse is shared production data and a critical management chain, and a cutover can involve overwrite or irreversible consumer breakage. The authorized owner confirms the level. If L2, the charter requires a written decision with explicit authorization, a rollback or degradation path, independent review, and human acceptance.

**Six boundaries (required for L1/L2 work).**

| Boundary       | This frame                                                                                                                                        |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| Subject        | The department's reporting warehouse and its consumers.                                                                                            |
| Scope          | In: engine choice for reporting storage and query serving. Out: transactional stores, metric definitions, report interfaces, other domains' data.  |
| Time           | Fact cutoff: 2026-12-31. Facts must be re-read before the decision; this frame is valid until the facts table in §3 is filled or the owner decides. |
| Responsibility | Task lead, decision owner, reviewer, acceptor, and those to inform: not yet named — a required gap before a decision.                              |
| Evidence       | What was read: the guidelines only. It establishes the process; it establishes nothing about the warehouse's state, workload, or costs.             |
| Action         | This document authorizes no action. Evidence gathering within delegated scope may proceed; production change, cutover, or retirement needs the owner's decision and L2 safeguards. |

## 3. Facts, Evidence, Unknowns, and the Six Meanings

### Facts

| Statement                                                        | Source, subject, time, scope                                                                 |
| ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| No warehouse state, workload, consumer, cost, or permission data | No primary source was read in this session; subject and scope: this decision, 2026-12-31.     |
| Guidelines release v11.4.0 was read for process only            | Tag `v11.4.0` of `data-department-work-guidelines`; read 2026-12-31; process, not warehouse facts. |

### Unknowns that matter (and which judgment each could change)

| Unknown                                                                 | Judgment it could change                                                                    |
| ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Workload: read/write ratio, concurrency, query shapes, batch windows     | Whether a single-writer embedded engine fits reporting at all; Option 2 vs 3 vs 1.           |
| Data volume and growth; number and size of critical reports              | Whether DuckDB's single-node model is sufficient; cost comparison.                           |
| Consumer count, access roles, row/column security, audit obligations     | Whether DuckDB's access model meets governance; may rule out Option 2 outright.              |
| Freshness and latency SLAs for critical management reports               | Whether the hybrid extract path keeps freshness; Option 3 acceptance.                        |
| Recovery point/time objectives and failure modes                         | Whether each option has an acceptable rollback or degradation path (L2 requirement).         |
| Total cost and engineering capacity for migration and dual operation     | Whether the expected benefit repays migration and carries maintenance cost.                  |
| Current PostgreSQL version, extensions, SQL features in reports          | SQL compatibility and rewrite effort.                                                       |
| DuckDB current stable release capabilities (concurrency, access, tools)  | Whether documented limits are acceptable; must be verified, not taken from memory.           |

### Keeping six meanings distinct

| Meaning    | This frame                                                                                                                       |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Fact       | Only the two rows above: the request and the guidelines read; no warehouse facts were observed.                                  |
| Hypothesis | Reporting is read-dominant, batch-refreshed, and single-writer tolerant; PostgreSQL's row store and concurrency features are underused for reporting. Refuted by: workload data showing high concurrent writes, low-latency point reads, or multi-user interactive writes on the reporting layer. |
| Inference  | If the workload facts match the hypothesis, a columnar engine over Parquet can lower cost per scanned byte and simplify analytical reads; this rests on general product characteristics, not a benchmark here — strength: possible until measured. |
| Judgment   | Current information is insufficient to justify a full replacement; a bounded evaluation is the smallest decisive test. Criterion: decision readiness requires the gaps in §3 closed; confidence: high that the gaps exist, low that they hide a clear-cut winner. Limits: no warehouse evidence was available. |
| Decision   | None yet. Only the authorized decision owner chooses among §5 options, with trade-off and revisit condition recorded.              |
| Action     | Owner: framing task lead (to be named). Deadline: before the next decision review (to be set). Completion condition: owner, deadline, and the §3 facts are recorded in the work record, then the owner decides. |

**What collecting information could change.** Filling the workload, access, and SLA rows could show that DuckDB cannot meet concurrency or permission requirements (supporting Option 1 or 3), or that PostgreSQL's cost dominates while the workload is analytical and single-writer (supporting Option 2). It cannot settle authority, permissions, or acceptance; those stay with the named owners.

**Stop and escalate.** Escalate now if the decision is being forced without these facts, if the decision owner or authority is unclear, or if any action would cut over, delete, or retire the reporting path without the L2 safeguards.

## 4. Options and Trade-offs

Options are compared on the same basis. Figures are unmeasured unless stated; qualitative expectations are hypotheses to test, not facts.

| Dimension           | 1. Stay on PostgreSQL (status quo)                          | 2. Replace with DuckDB as the reporting warehouse             | 3. Hybrid: PostgreSQL serves, DuckDB queries Parquet extracts |
| ------------------- | ------------------------------------------------------------ | -------------------------------------------------------------- | -------------------------------------------------------------- |
| Benefit             | No migration; current features and concurrency retained     | Expected lower scan cost and simpler local analytics (hypothesis, untested) | Analytical queries get columnar scans while transactional serving stays; expected, untested |
| Cost                | Current operating cost (unmeasured); opportunity cost of unmet analytical performance (unmeasured) | Migration, SQL rewrite, retraining, consumer migration (unmeasured) | Two pipelines and two operating surfaces; extract freshness management (unmeasured) |
| Risk                | Analytical performance or cost pain persists (unmeasured)   | Concurrency, access control, and operational maturity must be proven; rollback is harder once consumers move | Duplicated data and drift between serve and extract; governance of two stores |
| Reversibility       | N/A — no change                                             | Low after consumer cutover; recovery requires keeping the old path until retirement evidence exists | Medium: extracts can be regenerated; PostgreSQL remains available |
| Opportunity cost    | Effort spent elsewhere; no columnar capability              | Effort taken from other platform work; lock-in to a different engine | Engineering time spent maintaining two engines |
| Consumer migration  | None                                                         | Every report consumer must migrate; unverified joins block retirement | Consumers may stay on SQL endpoints, but extract consumers need migration |
| Fit with guidelines | Solves no failure mode by itself; verifiable and recoverable | Only if it fits workloads and passes L2 safeguards; exit and replacement conditions must be stated | Fits if workload hypothesis holds; clear exit conditions needed for the extract layer |

## 5. Recommendation, Risks, Limits, and Revisit Triggers

**Recommendation: Option 3, gated.** Premises: reporting is a read-heavy analytical workload, PostgreSQL's transactional guarantees are still needed for serving, and the access model can be met by the serving store while DuckDB handles analytical extracts. These premises are hypotheses, not verified facts. Strongest objection: a second pipeline duplicates storage, risks drift, and adds an engine to operate and govern; if the team lacks capacity, Option 1 may be better than a poorly operated hybrid. First step if chosen: collect the §3 facts and benchmark the same representative reporting queries against both engines on the same data snapshot, then present measured results to the owner. Revisit trigger: benchmark shows no material benefit, access or concurrency requirements fail, or operating burden exceeds the stated budget — then fall back to Option 1 and revisit in one year or when a named trigger occurs.

**Material risks and mitigations (proposed):**

- Concurrent-write or permission gap in DuckDB — mitigation: verify against the current stable release and test the exact access model; otherwise reject Option 2.
- Silent drift between PostgreSQL and extracts — mitigation: one owned transformation, freshness monitoring, and reconciliation checks on the same entities, not row counts alone.
- Consumer breakage at cutover — mitigation: keep the old interface and recovery material until each consumer's migration is verified, with owners and next actions recorded.
- Irreversible retirement — mitigation: explicit rollback or degradation path and human acceptance before retiring anything.

**Limits of this frame:** no warehouse state was read; no benchmark was run; no costs or permissions were verified; the decision owner, acceptor, task lead, and deadline are unnamed. This frame states no fact about DuckDB's or PostgreSQL's current capabilities beyond what the guidelines record.

## 6. Action and Acceptance Condition

| Who    | What                                                                                                                          | When                     | Completion condition                                                                    |
| ------ | ----------------------------------------------------------------------------------------------------------------------------- | ------------------------ | --------------------------------------------------------------------------------------- |
| Task lead (to be named) | Name the decision owner, acceptor, and deadline; collect the §3 facts and record them in the work record; run the bounded query benchmark if the owner authorizes it. | Before the decision review | Owner and deadline recorded; facts table filled from primary sources; benchmark reproducible. |
| Authorized decision owner | Choose among Options 1–3 and record the decision, trade-off, date, reason, and revisit trigger.                                 | By the named deadline    | Written decision in the work record; L2 conditions met if L2 applies.                    |
| Acceptor / product owner | Confirm consumer impact, migration, and acceptance against the chosen option's success criteria.                               | After the decision       | Acceptance recorded with current verification.                                          |

## 7. Guidelines Basis

- **Release:** `v11.4.0` of `HengYangDS/data-department-work-guidelines`. No release was named in the request or the project's rules, so the highest semantic `v` tag was taken as the procedure allows.
- **Read at the tag:** `docs/README.md` task map, then `docs/governance/decide.md`, `docs/governance/communicate.md`, `docs/governance/charter.md`, `docs/governance/data.md`, and `docs/governance/deliver.md`.
- **Sections applied:**
  - `decide.md`: Frame the Right Problem; Keep Six Meanings Distinct; Use the Smallest Sufficient Model; Make the Choice Comparable and Actionable; Decision Readiness.
  - `communicate.md`: Structure a Decision Document; Write for Fidelity, Clarity, and Elegance; Review Before Sending.
  - `charter.md`: Two Kinds of Authority; Four Non-Negotiable Boundaries; Form Follows Risk; Stop and Escalate; Roles and Records.
  - `data.md`: Ownership and Change Boundaries; Assign Modeling and Lifecycle Decisions; Retire an Interface Only After Its Consumers Migrate; Change Shared or Production Data.
  - `deliver.md`: Before Acting.
- **Not read:** `docs/governance/evolve.md`, `grow.md`, `human-agent.md`, the guides, decision records, and reference pages.
