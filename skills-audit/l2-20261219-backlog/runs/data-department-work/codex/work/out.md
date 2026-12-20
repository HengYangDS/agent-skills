# Reporting warehouse: replace Postgres with DuckDB? Decision frame — proposed deferral

**Recommendation: keep Postgres serving reports for now.** No evidence supplied with the request establishes a service or cost problem that a different engine would solve. That is a reason to withhold a migration commitment, not proof that Postgres is the better engine.

**Decision requested.** Defer replacement. By **8 January 2027** (proposed review date, not an agreed deadline), the authorized warehouse technical owner should decide whether there is a measurable gap worth a limited DuckDB trial. If not, retain Postgres. No decision has been made. This draft authorizes neither a trial nor a production change.

## What must improve?

Report users need the right figures, visible to the right people, on time. Can we meet that obligation at lower total cost, or close a documented service gap within budget? Compare the whole path from source cutoff through refresh to the report a user sees. Include scheduled jobs, interactive queries, client connections, support and recovery. Exclude transactional systems, metric redefinition and retirement of source data.

**Baseline and constraints.** Measure the current Postgres service over a normal reporting cycle and a peak period, including reads during refresh. Before testing, agree on report deadlines, maximum data age, peak response time, recovery time, tolerable data loss and the minimum saving that would justify a switch. Fix the cost horizon, budget, staffing, on-call capacity, hardware limits and permissible change window. Access, audit, location and retention rules apply to every copy. Actual limits, permissions and available resources are unknown.

## What the evidence supports

**Facts as of 19 December 2026.** The request identifies Postgres as the incumbent and DuckDB as the candidate. No workload traces, bills, service commitments, deployment versions or grants of authority accompanied it. The following product documentation describes mechanisms, not this warehouse:

- [Postgres](https://www.postgresql.org/docs/19/tutorial-arch.html) serves concurrent clients. With [DuckDB 2.0](https://duckdb.org/docs/2.0/connect/concurrency), direct access to one native file permits one read/write process or multiple read-only processes. Its Quack server supports multiple client processes. Test the proposed serving arrangement, not just an embedded query.
- The same ratio can change silently: with integer operands, [1 / 2 yields 0 in Postgres and 0.5 in DuckDB](https://duckdb.org/docs/2.0/sql/dialect/postgresql_compatibility). Check the intended business definition, not just whether SQL runs.

**Hypothesis.** If large scans dominate, DuckDB's [analytical execution model](https://duckdb.org/why_duckdb) could shorten report delivery. A faster scan with no improvement in delivery time would refute that benefit for the report tested.

**Inference.** A query benchmark alone cannot justify replacement: late inputs, queues or dashboard rendering could account for the wait. Compare timestamps at each stage first. If the delay lies elsewhere, address that stage rather than migrate.

## Options against the same reporting obligations

| Option                                    | Potential benefit                                                 | Cost and opportunity forgone                                                           | Main risk and way back                                                     |
| ----------------------------------------- | ----------------------------------------------------------------- | -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| Keep Postgres unchanged                   | Preserve existing delivery                                        | Current run cost; potential savings forgone                                            | Any existing gap persists; reopen on a measured miss                       |
| Tune Postgres                             | Address an expensive query without moving clients                 | Engineering time instead of report development                                         | Other queries regress; revert the tested change                            |
| Use DuckDB for selected batches           | Isolate expensive scans while Postgres serves reports             | Operate two paths instead of simplifying one                                           | Stale copies; resume the original job and withdraw the copy                |
| Replace the reporting service with DuckDB | Improve a broad scan-heavy workload; potentially retire a service | Port clients, train operators and run both systems during transition; delay other work | Incorrect or unavailable reports; route back to a current Postgres service |

## What would change the recommendation?

**Judgment.** High confidence that replacement is unjustified on this evidence; low confidence about which design would win. The strongest objection to waiting is that expensive batch scans may already be delaying critical reports. A documented miss or material avoidable cost warrants an earlier review. Otherwise revisit on the proposed date, or sooner if workload, permissions or service targets change.

**Smallest useful test, only if approved.** Replay a critical aggregation and a concurrent dashboard during refresh on an authorized, isolated snapshot. Use the same inputs, client path, load and resource budget for current Postgres, a targeted Postgres fix and the relevant DuckDB design. Record versions, outputs, failures, refresh lag, 95th-percentile user wait and recovery time. Compare total cost over one agreed horizon: transition and parallel operation plus ongoing compute, storage and support.

Prefer the least costly option that meets every agreed limit. Require domain-approved results, correct access for each role and demonstrated recovery. A batch-only win supports only that batch. Reopen full replacement only after representative coverage of all critical consumers shows a material net saving or closes a gap the narrower options cannot. A sample cannot establish peak reliability.

## Ownership, next action and acceptance

Assignments and dates are proposed. By **23 December 2026**, the requesting member should confirm the decision owner's mandate, one Platform Engineering lead, an independent reviewer and the reporting product owner as acceptor in the existing work record. If authority is unclear, escalate to the department head before commissioning work.

By the review date, the lead should bring service targets, stage timings, peak reader/writer overlap, costs and staffing estimates. Domain owners check figures; Infrastructure checks cost and capacity; Product Governance checks permissions; Development and Production owns release and recovery. The reviewer checks the underlying records. The acceptor should confirm that each critical report has an owner, a target, a measured baseline and a proposed course of action.

The lead should record the authorized choice, actual decision date, reason, trade-off, revisit condition and first action with its owner, deadline and acceptance test. Notify report owners and operators. If evidence is missing, record the gap, its owner and a new review date.

The decision frame is **L1** (competing options and uncertainty). Production or sensitive-data work is **L2**: require a written decision, explicit authorization, independent review, a rehearsed fallback and human acceptance. Stop on a discrepancy, unclear permission or failed recovery; escalate to the authorized owner. Keep Postgres current through any approved parallel run and switch back if agreed limits fail.

## Guidelines applied

I assumed **Data Department Work Guidelines v11.1.0** because neither the request nor the workspace specified a release. On 19 December 2026 I matched the newest `v` tag on [GitHub](https://github.com/HengYangDS/data-department-work-guidelines/tags) to the local clone and read `git show v11.1.0:docs/README.md` and the tagged topics below.

- [Task map](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.1.0/docs/README.md): Direction and Decisions → Frame a decision; Follow the Work Through.
- [Analysis and Decisions](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.1.0/docs/decide.md): Frame the Right Problem; Keep Six Meanings Distinct; Use the Smallest Sufficient Model; Check the Reasoning; Make the Choice Comparable and Actionable; Decision Readiness; Record the Choice and Next Action (for a future decision).
- [Charter](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.1.0/docs/charter.md): How to Read a Rule; Two Kinds of Authority; Four Non-Negotiable Boundaries; Form Follows Risk; Roles and Records; Stop and Escalate.
- [Communication](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.1.0/docs/communicate.md): Structure a Decision Document; Review Before Sending.
- [Data Quality and Adoption](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.1.0/docs/data.md): Ownership and Change Boundaries; Assign Modeling and Lifecycle Decisions; Change Shared or Production Data.
- [Execution and Delivery](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.1.0/docs/deliver.md): Before Acting; Close the Work; Evidence Sets the Limit of the Claim.
- [Human–AI Collaboration](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.1.0/docs/human-agent.md): Agent Execution; Execute and Verify; Check Agent Output.

I did not read the coaching, practice-evolution or historical decision materials. No department systems were inspected, benchmarked or changed.
