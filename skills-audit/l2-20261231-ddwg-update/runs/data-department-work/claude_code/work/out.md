# Decision Frame: Move the Reporting Warehouse from Postgres to DuckDB

**Status:** Decision readiness — **Deferred** (missing information; see §6). This is a decision frame, not a recommendation to migrate, and nothing here is approved.
**Guidelines release applied:** `v11.4.0`, read from the local clone of `HengYangDS/data-department-work-guidelines` with `git show v11.4.0:<path>`. The release was chosen as the highest `v` tag and the release the surrounding project pins (`ddwg-pin-v114`). Task map: `docs/README.md`.

## 1. Summary

The data department is asking whether to move its reporting warehouse off Postgres onto DuckDB. This document frames that question so the authorized owner can decide it on comparable options. No measurements of the current warehouse, its workload, or its consumers were supplied, so the frame records them as unknowns rather than facts. **No decision is requested yet**: the requested action is to measure the workload (§7) and return to the owner with the options filled in. The decision owner is the person with authority over the reporting warehouse and its operating budget — the department head unless the department's authority record names another owner — and the proposed decision deadline is 2027-01-30 (proposed; adjust to the reporting calendar).

## 2. Problem

- **Subject:** the reporting warehouse that serves management and operational reports, currently on Postgres, and whether DuckDB should replace it, sit beside it, or be trialled.
- **Affected:** report consumers, the pipelines that load the warehouse, the on-call/operations owner, and the budget owner.
- **Present state and comparison baseline:** Postgres as it runs today. Both the current cost, latency and incident record and the target are unknown at framing time (listed in §4).
- **Target:** not yet stated as numbers. The candidate success criteria to be agreed with the owner are: report query latency and freshness, load/refresh window, operational burden (people needed to keep it running), total cost, and migration effort.
- **Non-goals:** changing the source systems that feed the warehouse; changing report definitions or metrics; adopting a different BI layer; evaluating cloud warehouse services (Snowflake, BigQuery, MotherDuck) unless the owner adds them as an option.
- **Constraints (to be confirmed, currently unquantified):**
  - *Technical:* write concurrency, data volume, single-node memory fit, SQL-dialect compatibility with existing report queries and transformations.
  - *Time:* the decision deadline above; any reporting freeze windows.
  - *Cost:* licence/hardware cost of the current Postgres and of the proposed setup, plus engineer time for the migration.
  - *Compliance:* data-location, access-control and audit requirements that the reporting data carries.
  - *Resource:* engineering capacity available without displacing current work.

### Six boundaries (L1/L2 work)

| Boundary       | Statement for this frame |
| -------------- | ------------------------ |
| Subject        | The reporting warehouse (Postgres) and a possible move to DuckDB. |
| Scope          | In: serving layer for reports. Out: source systems, metric definitions, BI tooling. |
| Time           | Facts cut off at 2026-12-31; this frame is valid until the decision is made or 2027-01-30, whichever is first. |
| Responsibility | Task lead: the reporting-warehouse engineering owner (to be named). Decision owner: the authorized owner named in §1. Reviewer: an independent reviewer required at L2 (charter, *Form Follows Risk*). Acceptor: the decision owner. To inform: report consumers. |
| Evidence       | This document establishes the framing only. It contains no measured facts about the warehouse. |
| Action         | Authorized: gather the measurements in §7. Not authorized: any change to the production warehouse, its data, or its consumers without the owner's written decision. |

## 3. Facts, Evidence, and Unknowns

**Facts observed:** none about the warehouse. No workload figures, schema, consumer list, or incident history were provided for this frame.

**Unknowns that matter, and how each would change the decision:**

| Unknown | Why it matters | How to resolve |
| ------- | -------------- | -------------- |
| Write pattern (single-writer batch load vs. concurrent writers) | DuckDB is an embedded analytical engine; concurrent multi-process writes to one database file are not its design point. If reports depend on concurrent writes or many simultaneous writers, a full replacement is likely ruled out and a hybrid is the realistic option. | Inspect the load jobs and connection logs. |
| Data volume and working-set size | DuckDB runs on one machine; the data and peak query memory must fit the host. | Measure table sizes and peak query memory. |
| Query mix (scan-heavy analytics vs. point lookups/OLTP) | The benefit of a columnar engine comes from scan-heavy analytical queries. A mixed OLTP load favours staying on Postgres. | Profile the slowest and most frequent report queries. |
| Report consumers and their SQL | Migration effort and breakage depend on how many reports and tools connect, and on Postgres-specific SQL. | Inventory every consumer (see `data.md`, *Retire an Interface Only After Its Consumers Migrate*). |
| Current cost, latency, and incident record | Without a baseline the comparison has no reference point. | Collect 90 days of metrics and cost. |
| Compliance and access requirements | Row-level security, roles, and audit may be weaker or differently implemented in DuckDB. | Confirm with the data-security owner. |

**Model:** the warehouse is a read-mostly serving layer fed by batch loads and read by reports. The plausible explanations for wanting to move are (a) analytical report queries are slow or expensive on the current Postgres, (b) operating Postgres is burdensome, or (c) data volume has outgrown the current setup. These are **hypotheses**; the measurements in §7 would refute or confirm each.

## 4. Options and Trade-offs

All four options are compared on the same basis. Every figure is **unmeasured** at framing time; the table states the dimension, not a value.

| Option | Benefit | Cost | Risk | Reversibility | Opportunity cost |
| ------ | ------- | ---- | ---- | ------------- | ---------------- |
| **0. Status quo** (stay on Postgres) | Unmeasured; known to work today | Current operating cost, unmeasured | Current failure modes persist | None needed | The problem motivating the question stays unsolved |
| **1. Full replacement** (DuckDB as the warehouse) | Unmeasured; potentially faster analytical queries, lower ops surface | Migration of schema, loads, reports; unmeasured | Highest: production cutover of a critical reporting chain; DuckDB concurrency and access-control limits | Low once consumers are cut over; rollback requires keeping Postgres in sync during a transition | Engineering time diverted from current work |
| **2. Hybrid** (Postgres remains system of record; DuckDB reads exports/Parquet for analytical reports) | Unmeasured; captures analytical speedup without removing Postgres | Two systems to operate; unmeasured | Medium: data-freshness and consistency between the two | High: DuckDB layer can be dropped without touching the source | Two systems to maintain |
| **3. Bounded pilot** (trial DuckDB on a copy of one reporting dataset and its queries) | Produces the measurements the decision lacks | Small, bounded engineer time; unmeasured | Low: no production change | Complete: pilot is discarded if it fails | Delays the decision by the pilot duration |

## 5. Recommendation

**Recommendation: option 3 (bounded pilot) first, then decide among 0, 1 and 2.** Premises: the unknowns in §3 are decisive, and a pilot is the smallest experiment that distinguishes the hypotheses. Strongest objection: if the write pattern or compliance check already rules out a full replacement, the pilot's scope shrinks to the hybrid case only. First step if chosen: run the measurements in §7 on a copy of the data, not in production. Revisit trigger: when the pilot results and consumer inventory are in hand, or at the decision deadline, whichever comes first.

## 6. Decision Readiness

**Deferred.** The missing information is the workload profile, data volume, consumer inventory, baseline metrics, and compliance requirements (§3). How to resolve it: the measurements in §7. When to revisit: at the decision deadline, 2027-01-30. Once those are in hand the frame becomes **Ready** for the owner's decision; it is not approved until the owner decides in writing.

This is an L2 (high-risk) change under `charter.md`, *Form Follows Risk*: it touches a production reporting chain that feeds management decisions. It therefore requires a written decision and explicit authorization, a rollback or degradation path, independent review, and human acceptance (`data.md`, *Change Shared or Production Data*).

## 7. Action and Acceptance

| Action row item | Value |
| --------------- | ----- |
| Owner           | The reporting-warehouse engineering owner (task lead), to be named by the decision owner |
| Deadline        | 2027-01-23 for the measurements; decision by 2027-01-30 |
| Completion condition | The §3 unknowns are answered with dated measurements and the consumer inventory; the options table in §4 is filled with figures; the decision owner receives the completed frame |

Acceptance condition: the decision owner has either made a written decision recorded per `decide.md`, *Record the Choice and Next Action*, or extended the deadline with a stated reason.

## 8. Risks and Limits of This Frame

- **Limit:** no measurements were available, so the options table contains no figures. Treat any number added later as unverified until it carries a source and date.
- **Risk of acting without the frame:** migrating a production reporting chain without a baseline and consumer inventory risks breaking reports and losing the ability to compare against the current system.
- **Mitigation:** the bounded pilot runs on a copy; production stays on Postgres until a written decision and rollback path exist.

## 9. Guidelines Release and Sections Applied

- **Release:** `v11.4.0` (tag `v11.4.0` of `HengYangDS/data-department-work-guidelines`, read via `git show v11.4.0:<path>` from the local clone).
- **Route:** `docs/README.md` → *Direction and Decisions* → *Frame a decision*.
- **Sections applied:**
  - `docs/governance/decide.md` — *Frame the Right Problem*; *Keep Six Meanings Distinct*; *Use the Smallest Sufficient Model*; *Make the Choice Comparable and Actionable*; *Record the Choice and Next Action*; *Decision Readiness*.
  - `docs/governance/communicate.md` — *Structure a Decision Document*; *Write for Fidelity, Clarity, and Elegance*.
  - `docs/governance/charter.md` — *Form Follows Risk*; *Two Kinds of Authority*; *Four Non-Negotiable Boundaries*; *Stop and Escalate*; *Roles and Records*.
  - `docs/governance/data.md` — *Change Shared or Production Data*; *Retire an Interface Only After Its Consumers Migrate*.
- **Read but not applied:** `data.md` *Answer Six Questions First*, *Admit a Durable Data Asset*, *Move from a Signal to Controlled Use*, *Own Implementation and Verification*.
- **Not read:** `deliver.md`, `human-agent.md`, `evolve.md`, `grow.md`, `docs/decisions/`, `docs/guides/`, `docs/reference/`, and the OpenSpec records; within `data.md`, *Preserve the Historical Point of View*, *Ownership and Change Boundaries*, *Assign Modeling and Lifecycle Decisions*, and the worked example.
