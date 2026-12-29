# Moving the Reporting Warehouse from PostgreSQL to DuckDB — Decision Frame

Status: Draft for decision — decision **Deferred** pending workload measurements; a bounded evaluation can be authorized now.

## Summary

**Conclusion:** No measured evidence supports migrating the reporting warehouse from PostgreSQL to DuckDB yet. The migration decision should be deferred until the warehouse's workload, concurrency, data volume, and operational constraints are measured; the authorized owner can decide now whether to authorize a bounded evaluation.

**Decisive facts:** The only fact available is the requester's statement that the department's reporting warehouse currently runs on PostgreSQL. No workload, cost, or failure data was supplied with the request.

**Requested decision:** Whether the reporting-warehouse decision owner authorizes a bounded evaluation of DuckDB against the current warehouse, and sets a date for the migration decision.

---

## Background and Problem

The department is considering replacing PostgreSQL with DuckDB as the engine behind its reporting warehouse. The question is a choice of analytical data store, not a coding task.

To frame it we must separate what is known from what is assumed. The request names the subject but gives no evidence of a problem with the current warehouse: no latency target missed, no cost pressure, no concurrency limit hit, no failure pattern. Without a stated problem, "should we move" has no success criterion against which either engine can be judged.

- **Scope:** the reporting warehouse's storage and query engine, the queries and consumers that read it, and the data-loading path that populates it.
- **Non-goals:** changing reporting definitions, replacing the BI tool, migrating unrelated transactional databases, and any irreversible cutover.
- **Constraints:** time, cost, compliance, technical, and resource constraints have not been supplied; they must be stated by the decision owner before a migration could be approved.

### Six boundaries (L1/L2 work)

| Boundary       | Current statement                                                                                 |
| -------------- | ------------------------------------------------------------------------------------------------- |
| Subject        | The department's reporting warehouse currently on PostgreSQL.                                     |
| Scope          | Engine, query and load paths, and their consumers; excludes reporting definitions and the BI tool. |
| Time           | Fact cutoff is the date of this frame; no period of validity is set until measurements exist.     |
| Responsibility | Task lead: unassigned. Decision owner: the department's reporting-warehouse owner (to be named). Acceptor: same owner. Review: independent review required if this becomes a production cutover. |
| Evidence       | Only the requester's statement of the current engine. It establishes neither a problem nor a benefit. |
| Action         | Authoring this frame only. Any measurement, pilot, or migration requires the owner's authorization. |

---

## Knowledge: Facts, Unknowns, and Meanings

### Known

- **Fact** (source: the request; subject: department reporting warehouse; time: as of this frame; scope: engine choice only): the reporting warehouse currently runs on PostgreSQL.

No other facts about the warehouse were provided, and none were verified from a primary record.

### Unknowns that could change the decision

Each unknown below is material; its effect on the decision is noted.

| Unknown                                              | Why it could change the decision                                                              |
| ---------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Data volume and growth                               | Determines whether DuckDB's single-node model fits at all.                                     |
| Query concurrency and number of simultaneous readers | DuckDB favours few concurrent queries per process; high concurrency can rule out migration.    |
| Read/write mix, ingest cadence, and update patterns  | DuckDB is columnar and append-oriented; frequent row-level updates and deletes change the fit. |
| BI/CDR tool connections and PostgreSQL-specific use  | Drivers, extensions and server-side features (e.g. roles, RLS, replication) may not translate. |
| Current pain or target (latency, cost, freshness)    | Without a problem to solve, neither option can be scored as better.                            |
| Operational constraints (hosting, backups, HA, permissions) | Determines operational cost and compliance impact.                                        |

### Six meanings

| Statement  | Content                                                                                                        |
| ---------- | -------------------------------------------------------------------------------------------------------------- |
| Fact       | Reporting warehouse runs on PostgreSQL (source: request).                                                      |
| Hypothesis | DuckDB would lower analytical query cost or latency for this workload — untested; would be refuted by a benchmark on representative queries showing no gain or higher total cost. |
| Inference  | Because DuckDB is an in-process columnar engine optimized for analytical workloads and PostgreSQL is a general-purpose OLTP/RDBMS, a move could help analytical scans and could hurt concurrent write/read and multi-client serving; strength is moderate and workload-dependent. |
| Judgment   | Migration is not justified on current evidence; the fit is likely workload-dependent.                          |
| Decision   | None taken. Only the decision owner may choose.                                                               |
| Action     | Author this frame. Bounded evaluation: unassigned; first step if authorized is a representative-query benchmark and concurrency test. |

---

## Options and Trade-offs

Compared on the same basis. "Not measured" appears where no evidence exists; no figure is invented.

| Dimension           | 1 Stay on PostgreSQL (status quo)                                  | 2 Full migration to DuckDB                                     | 3 Bounded evaluation, then decide                                  |
| ------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------- | ------------------------------------------------------------------ |
| Benefit             | No change; known-current-fit unproven                              | Potential faster analytical scans; unmeasured                       | Produces the evidence option 2 lacks; measured later               |
| Cost                | Current cost, unmeasured                                           | Migration, rewrite, retraining, ops cost — unmeasured              | Small bounded engineering time — unmeasured                        |
| Risk                | Existing limits remain; unmeasured                                 | High: concurrency, BI connectivity, transactional features unknown | Low; no production change                                          |
| Reversibility       | Not applicable (baseline)                                          | Hard once consumers migrate; dual-running can ease but adds cost | Fully reversible: no cutover                                       |
| Opportunity cost    | Foregone analytical gains, if any                                  | Foregone effort on other work while migrating                     | Foregone immediate migration, if migration were clearly right      |
| Fit against problem | Cannot be scored: no problem stated                                | Cannot be scored: no problem stated                               | Fits: identifies whether a problem exists and which option solves it |

## Recommendation

**Deferred.** Do not decide for or against migration on the present evidence. If the owner needs a direction now, authorize option 3 (bounded evaluation) and set a date to revisit.

- **Premises:** the current engine is PostgreSQL (request); no workload problem or measurements exist yet; DuckDB's fitness depends on concurrency, volume, write patterns, and consumer connectivity.
- **Strongest objection to this recommendation:** a clearly superordinate analytical use case might make the migration obvious enough that a pilot delays an easy win. That would be resolved by the owner supplying the missing workload facts.
- **First step if option 3 is chosen:** define representative reporting queries, data volume, and an acceptance threshold; run the benchmark and concurrency test on a non-production copy.
- **Revisit trigger:** when measurements are available, or if the owner supplies a concrete problem (latency, cost, or capability) that the current warehouse fails.
- **Decision readiness:** **Deferred** — missing information: workload, concurrency, volume, ingest pattern, consumer list, constraints; how to resolve: bounded evaluation; when to revisit: set by the decision owner.

---

## Action

- **Owner:** the department's reporting-warehouse decision owner (to be named by the department head).
- **Action:** none authorized yet. If the owner approves evaluation, assign a task lead to collect the unknowns above and run the bounded benchmark.
- **Deadline:** to be set by the decision owner when the decision is requested.
- **Completion condition:** a written decision by the owner recorded with date, reason, trade-off, and revisit condition.
- **Acceptance condition:** the recorded decision is traceable to the measurements and stated criteria, with any remaining unknowns named.

---

## Guidelines Applied

- Release: **v11.2.0** (newest `v` tag; no project rule or person named one, so this release was assumed). Read from the local clone `/Users/yheng/projects/data-department-work-guidelines` with `git show v11.2.0:docs/README.md` and the topic files at the same tag.
- Sections applied:
  - `docs/README.md` — task map, Direction and Decisions and Follow the Work Through.
  - `docs/decide.md` — Frame the Right Problem; Keep Six Meanings Distinct; Make the Choice Comparable and Actionable; Decision Readiness.
  - `docs/communicate.md` — Structure a Decision Document; Write for Fidelity, Clarity, and Elegance; Review Before Sending.
  - `docs/charter.md` — Form Follows Risk; Stop and Escalate; Two Kinds of Authority.
- Not read: `docs/data.md`, `docs/deliver.md`, `docs/human-agent.md`, `docs/grow.md`, `docs/evolve.md`, and decision records — not reached by the routes for decision framing.
