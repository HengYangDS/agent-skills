# Reporting warehouse migration from Postgres to DuckDB — decision proposal, deferred

**Keep reporting on Postgres for now.** We have no measured service gap or cost baseline that would justify moving consumers. The authorized warehouse technical owner should decide whether to retain, selectively offload, or replace Postgres before committing migration funds or scheduling a cutover. No decision has been made. The mandate, names and calendar deadline remain unconfirmed.

## What must improve?

Can report users get correct, current answers by their deadlines at a sustainable total cost, even when refreshes overlap peak demand? A faster query matters only if it improves that outcome.

**Fact cutoff — 31 December 2026.** The department request identifies Postgres as the incumbent and DuckDB as a candidate. It supplies no workload traces, incident history, cost records or service commitments. This assessment covers the reporting path from refresh through dashboards and scheduled exports. It excludes source applications, changes to metric definitions and permission expansion. Reassess when the workload, commitments or deployment design change.

Before testing, agree on these constraints and record the actual limits. They are currently unknown.

- **Time and service.** Report owners specify delivery deadlines, maximum data age, peak response targets and permitted downtime. Production specifies recovery time and tolerable data loss.
- **Cost and resources.** Infrastructure prices compute, memory, storage and transfers over one agreed horizon. Delivery sets budget and staffing limits including conversion, parallel operation, support and displaced work.
- **Compliance and technology.** Governance confirms permitted copies, access, audit, retention and location. Platform engineering inventories clients, SQL dependencies, writers, refresh overlap and available capacity. A design that cannot enforce required access or serve a critical client is ineligible.

## Evidence that could change the choice

**Hypothesis.** Large scans dominate late reports, and DuckDB could shorten them. Trace one critical report from source arrival to display during a peak refresh. If most delay occurs before SQL starts or after it finishes, fix scheduling or rendering first. If no target is missed, require a credible net saving before testing a replacement.

**Inference.** If scans dominate, compare against a practical Postgres improvement. [Postgres materialized views](https://www.postgresql.org/docs/current/sql-refreshmaterializedview.html) can move work into refreshes, which may block readers or leave results stale. [DuckDB documents several ways to serve multiple clients](https://github.com/duckdb/duckdb-web/blob/main/faq.md). A single local query cannot establish how the proposed deployment handles overlapping clients and writes.

For an authorized trial, replay the same approved snapshot, cutoff, parameters and peak client mix under an equal resource budget. Include a scheduled export and an interactive report during refresh. Record versions, settings, failed runs, refresh lag, end-to-end 95th percentile latency, deadline misses and total cost. Check keys, joins, totals, time boundaries and role-specific visibility against domain-approved expectations. Rehearse a failed refresh and recovery. A discrepancy blocks promotion until explained. A small trial can rule an option out but cannot qualify untested consumers.

## Options under the same workload

| Option | Potential benefit | Cost and displaced work | Main risk and reversal |
| --- | --- | --- | --- |
| Keep Postgres unchanged | Preserves existing integrations | Current operating spend continues, potential savings delayed | Any existing delays persist. No reversal needed |
| Tune Postgres | Precompute repeated queries | Refresh capacity and engineering time displace other fixes | Stale results. Restore the original query |
| Offload selected reports to DuckDB | Isolate expensive scans | Two paths require reconciliation and support | Copies diverge. Route affected reports back to Postgres |
| Replace the reporting warehouse | Could reduce recurring cost across reports | Convert clients, retrain operators and run both systems during transition | Shared access or recovery fails. Keep Postgres current and rehearse switching back |

## Judgment and decision boundary

**High confidence in deferring a cutover, low confidence in ranking engines.** Waiting could prolong a costly bottleneck. Measure the most consequential report first. Prefer the least costly qualifying option that meets all agreed limits. Reopen replacement only if the full consumer set passes, recovery works and the gain over the best smaller change clears an owner-agreed margin after transition costs. If only isolated reports benefit, consider offloading those alone.

Treat this comparison as L1 and any production migration as L2. Stop and escalate unclear authority, unauthorized copies, access failures or an unproved recovery path to the authorized owner. Production requires a written decision, explicit authorization, independent review, a release window, tested rollback and human acceptance. Keep the old interface until each consumer has migrated or its owner has authorized withdrawal. This proposal authorizes no data access, trial or change.

## First action and acceptance

Within five working days of assignment (proposed), one Platform Engineering lead should attach the baseline and agreed limits to the existing work record. The decision owner must first confirm the mandate, people and review date. Development and Production reviews refresh and recovery evidence. Domain owners verify meaning. The reporting product owner accepts the baseline when it identifies affected consumers, traces the critical report, quantifies the gap or savings opportunity and lists unresolved constraints. Inform report users and operations of the outcome.

At that review, decide whether any trial is warranted. If evidence is missing, keep the migration deferred and assign each gap an owner and review date. Record any authorized choice with its actual date, rationale, trade-off, revisit trigger and first action with owner, deadline and acceptance test.

## Guidelines applied

Read from the local Git clone of [Data Department Work Guidelines v11.4.0](https://github.com/HengYangDS/data-department-work-guidelines/tree/v11.4.0/docs), the highest published tag found, as no release was specified. Followed the [task map](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.4.0/docs/README.md) under “Direction and Decisions” → “Frame a decision”.

- **Analysis and Decisions** (`governance/decide.md`) — Frame the Right Problem, Keep Six Meanings Distinct, Use the Smallest Sufficient Model, Make the Choice Comparable and Actionable, Record the Choice and Next Action, Decision Readiness.
- **Charter** — How to Read a Rule, Two Kinds of Authority, Form Follows Risk, Roles and Records, Stop and Escalate.
- **Data Quality and Adoption** (`governance/data.md`) — Ownership and Change Boundaries, Assign Modeling and Lifecycle Decisions, Change Shared or Production Data, Retire an Interface Only After Its Consumers Migrate.
- **Communication** — Structure a Decision Document and Review Before Sending. **Execution and Delivery** — Close the Work.

Reading was limited to the map, Charter, Analysis and Decisions, Communication and the cited portions of Data and Execution and Delivery. Other topics, including human–AI collaboration, growth and practice improvement, were not reviewed.
