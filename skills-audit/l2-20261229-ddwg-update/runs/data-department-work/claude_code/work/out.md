# Move the reporting warehouse from Postgres to DuckDB — decision framing

**Status:** Framed, not decided. Decision readiness: **Deferred** (see §7).
**Guidelines release applied:** `v11.2.0`, read from the local clone at
`/Users/yheng/projects/data-department-work-guidelines` with `git show v11.2.0:<path>`.
The release was taken as the newest `v` tag because neither the project rules nor the requester named one.

**Sections applied:**

- `docs/README.md` — Start with the Work Question (route: Direction and Decisions → Frame a decision)
- `docs/decide.md` — Frame the Right Problem; Keep Six Meanings Distinct; Use the Smallest Sufficient Model (incl. Bound the conclusion); Make the Choice Comparable and Actionable; Decision Readiness
- `docs/communicate.md` — Structure a Decision Document; Write for Fidelity, Clarity, and Elegance; Review Before Sending
- `docs/charter.md` — Form Follows Risk (L2), Two Kinds of Authority, Stop and Escalate, Roles and Records, Four Non-Negotiable Boundaries
- `docs/deliver.md` — Before Acting

**Not read:** `docs/data.md`, `docs/human-agent.md`, `docs/grow.md`, `docs/evolve.md`, `docs/decisions/`, and any other topic. This document frames a decision; it does not qualify a data asset, change production data, or authorize a migration.

---

## 1. Conclusion and requested decision

We are asking whether to move the department's reporting warehouse off Postgres and onto DuckDB. No department facts about the current warehouse (data volume, query load, concurrent writers and readers, BI tooling, freshness targets, operating cost, team capacity) were supplied with this request, so this document frames the choice and names the facts that decide it; it does not recommend a move.

**Decision requested:** whether to keep the warehouse on Postgres (status quo), move it fully to DuckDB, or adopt DuckDB only for a bounded part of the reporting path (hybrid). The recommendation below is to decide nothing yet: first run a bounded measurement against the agreed criteria, then decide.

- **Who must decide:** the authorized owner of the reporting warehouse (the department head or the role the department names as owner of this system — not established here; to be confirmed).
- **By when:** a date is not set. The decision is needed before any migration work starts, and before the next reporting-contract change that would make a move more expensive.
- **What is being decided:** the system of record and query engine for the department's reporting warehouse.

## 2. Background, scope, and constraints

**Problem.** Postgres currently serves the reporting warehouse. The question is whether DuckDB would serve it better enough to justify a move. "Better" must be defined before it can be judged: faster or cheaper queries, simpler operations, lower total maintenance, fewer manual interventions, or support for data volumes or file formats Postgres handles poorly.

**Affected.** Report consumers and downstream dashboards, the warehouse's writers/ETL, the on-call/operating owner, and anyone whose queries or pipelines depend on the current Postgres interface.

**Present state and comparison baseline.** Postgres as it runs today, with its current cost, latency, reliability, and maintenance load. These numbers were not measured for this framing and are the baseline any option must beat.

**Target and success criteria (to be agreed).** Any chosen option must, against the baseline: (a) meet the reporting freshness and query-latency requirements; (b) keep existing report consumers working or name their migration; (c) be no worse on cost and operating burden; (d) have a tested rollback path; (e) be verifiable by a named owner.

**Non-goals.** Moving transactional/application databases; changing report definitions; changing the BI tooling, unless a chosen option requires it and that is decided separately.

**Constraints to name (values not yet supplied):** time available before the next reporting cycle; budget; compliance and data-residency requirements; technical compatibility (SQL dialect, BI/connector support, concurrency model, write patterns); team operating capacity; recovery and backup requirements.

### Six boundaries (L1/L2 work)

- **Subject:** the department's reporting warehouse, currently on Postgres, and the question of moving it to DuckDB.
- **Scope:** in — choice of engine and storage for the reporting warehouse, and the decision process for it. Out — transactional databases, report definitions, BI tool replacement.
- **Time:** fact cutoff is the date of this framing (2026-12-29). No fact about the current warehouse has been verified yet. The framing is valid until the missing facts in §3 are gathered.
- **Responsibility:** task lead — not yet named; decision owner — owner of the reporting warehouse (to confirm); reviewer — independent reviewer required for L2; acceptor — the authorized owner; those to inform — report consumers and the ETL owner.
- **Evidence:** this document establishes only the structure of the choice and the list of facts that would change it. It establishes no measurement of the current warehouse and no benchmark of DuckDB.
- **Action:** authorized — gathering the facts in §3 and running a bounded benchmark. Not authorized — any change to the production warehouse, its data, or report consumers. Such a change is L2 (production, possible overwrite/irreversibility) and needs a written decision, explicit authorization, rollback path, independent review, and human acceptance.

## 3. Facts, evidence, and unknowns

Nothing below is a measured department fact except the premise that the reporting warehouse currently runs on Postgres.

| Statement | Content | What would change it |
| --- | --- | --- |
| **Fact (premise)** | The department's reporting warehouse is on Postgres and the question is whether to move to DuckDB. | An owner statement that the warehouse is not Postgres or the question is already decided. |
| **Unknown — data volume and growth** | Size of the warehouse in GB/TB, largest tables, growth rate. | Measurement from the Postgres instance. Decides whether DuckDB's single-node file model fits at all. |
| **Unknown — workload** | Query mix (analytical scans vs point lookups), concurrency (number of simultaneous readers/writers), write pattern (batch loads vs row-level updates), latency targets. | Query logs and load measurements. Decides whether DuckDB's concurrency model (single writer, embedded engine) is acceptable. |
| **Unknown — consumers** | BI tools, SQL clients, and pipelines that connect to Postgres, and which SQL dialect features they rely on. | Inventory of connections and query text. Decides migration cost and whether a hybrid keeps them working. |
| **Unknown — operations** | Backup, recovery, access control, and current operating cost and toil. | Current runbooks and cost records. Decides the cost and risk side of the comparison. |
| **Unknown — team capacity** | Who can operate DuckDB, and what training or tooling it would need. | Named owners and a skills check. Decides feasibility and maintenance burden. |
| **Hypothesis** | DuckDB would be cheaper or faster for reporting queries than Postgres at our scale. | Refuted if a benchmark on representative queries at representative data size shows no material gain, or if concurrency/write needs rule it out. |
| **Hypothesis** | A full move is necessary rather than a hybrid. | Refuted if DuckDB can serve only the heavy analytical reads on exported Parquet while Postgres stays the system of record and handles writes and concurrent access. |
| **Inference** | The decision cannot be made responsibly from the information currently available. | Resolved by collecting the unknowns above. |
| **Judgment** | Collecting the unknowns is cheap relative to the cost of a wrong irreversible move. Confidence: high, on the general shape; the size of the difference is unknown. | — |

**Smallest sufficient model.** The reporting warehouse has one system of record (where data is written and kept), one query path (what reports read), and consumers. Postgres currently fills all three. DuckDB is an embedded analytical engine with a single-writer, file-based model; it is strong for analytical scans and weak where concurrent multi-user writes or a long-running server are required. The decision therefore turns on whether the reporting workload is read-heavy and batch-loaded (favours DuckDB or hybrid) or needs concurrent writes and always-on multi-client service (favours keeping Postgres for that role). This is a model, not a finding about our warehouse.

## 4. Options and trade-offs

| Option | Benefit | Cost | Risk | Reversibility | Opportunity cost |
| --- | --- | --- | --- | --- | --- |
| **A. Status quo — stay on Postgres** | No migration; consumers keep working; known operations. | Keeps any current Postgres pain (cost, slow analytics) unaddressed. | Low; the known risks continue. | n/a | Forgoes any DuckDB gain. |
| **B. Full move to DuckDB** | Potentially cheaper, faster analytical reads; one engine; file-based portability. | Rewrite of connections, SQL dialect, ETL and ops; retraining. | High: concurrency/write model may not fit; production cutover is L2. | Low once consumers migrate; rollback requires keeping Postgres warm. | The migration effort could exceed the gain. |
| **C. Hybrid — DuckDB for analytical reads on exported Parquet; Postgres stays system of record** | Gets DuckDB's analytical speed without changing writes or the system of record; bounded blast radius. | Export pipeline to build and maintain; two engines to operate. | Medium: two systems, data freshness lag. | High: analytical path can be dropped and reads pointed back to Postgres. | Some duplication of operating effort. |

The options are compared on the same basis: benefit, cost, risk, reversibility, opportunity cost. Figures are **not measured** for any cell; the table states the direction each option takes.

## 5. Recommendation

**Recommendation: Defer the decision and run the bounded measurement in §6.** Premises: the facts in §3 decide between A, B, and C; they are cheap to obtain; a wrong full move (B) is costly and hard to reverse. Strongest objection: if the department already knows its workload is read-heavy and batch-loaded, the measurement is delay. First step if the measurement is done: compare A, B, C against the agreed success criteria in §2 with real numbers. **Revisit trigger:** the measurement in §6 is complete, or the warehouse's data volume, concurrency, or cost crosses a level the owner names as unacceptable.

## 6. Action and acceptance

| Action | Owner | Deadline | Completion condition |
| --- | --- | --- | --- |
| Confirm the decision owner and the success criteria in §2 | Task lead (to be named) | Before measurement starts | Owner and criteria recorded in the work record |
| Collect the unknowns in §3 (volume, workload, consumers, ops, capacity) | Task lead | To be set | Each unknown has a measured value and a source |
| Run a bounded benchmark: representative queries at representative data size on both engines | Task lead | To be set | Results recorded against the success criteria |
| Return the completed comparison to the decision owner for a written decision | Task lead → decision owner | To be set | Written decision with reason and date in the work record |

**Acceptance condition for this framing:** the decision owner confirms the decision question, owner, criteria, and unknowns are the right ones. No production change is authorized by this document.

## 7. Decision readiness

**State: Deferred.** Missing information: every department fact in §3. How to resolve: the actions in §6. When to revisit: once the measurements and the benchmark are recorded. Until then the choice is not ready for an authorized decision, and no migration may start.
