# Reporting warehouse | Postgres or DuckDB? | Decision deferred

**Recommendation for the Data Department, 29 December 2026.** Keep reporting on Postgres for now. Ask the authorized warehouse technical owner to decide whether to fund a bounded comparison before committing migration effort. The request identifies a candidate engine but gives no measured reporting problem, cost target or evidence of a gain. Confidence is high that a cutover is premature. Which engine fits better remains open.

## What would justify a move?

Can we deliver correct reports to authorized readers by their deadlines, including during peak refreshes, at a lower total cost or with a material improvement in service? Compare against the current Postgres service and the least costly credible improvement to it. A faster query matters only if it changes what readers receive, when they receive it, or what delivery costs.

The scope runs from warehouse refresh through dashboards and scheduled exports. Include report users, analysts, pipeline operators and on-call staff. Exclude upstream system replacement, changes to metric definitions and retirement of Postgres. This draft authorizes no data access, spending, trial or production change.

**Authority and timing.** No named mandate, acceptor or calendar deadline was supplied. Before any trial, the department should confirm the technical owner's mandate and record the people and due date in the existing work record. Proposed assignments follow department responsibilities.

- One Platform Engineering lead owns the comparison end to end. Infrastructure supplies capacity and cost figures. Development and Production reviews refresh, recovery and operational burden.
- Domain owners validate report meaning. Product Governance checks permitted use and access. The reporting product owner accepts the result against consumer needs and informs affected users.
- The authorized technical owner decides the architecture within mandate, after review and before any migration commitment. Production release and use permissions remain separate decisions.

## What we know and what could change the answer

The department request is the sole source for the current engine and proposed replacement as of 29 December 2026. No workload traces, incident history, service commitments or invoices accompanied it. This assessment holds only while that evidence and scope remain unchanged.

**Hypothesis.** If scans and aggregations dominate the time to deliver a report, moving that work to DuckDB might help. Trace a late or costly report from source arrival to display. If it waits mainly for upstream data, a refresh slot or dashboard rendering, replacing the query engine would leave the main delay intact. If readers retry during refresh, measure how that extra load changes queue time. A single fast query cannot resolve that question.

Before comparing engines, agree on the following constraints and thresholds. Their values are unknown.

- **Time and service.** Set the refresh deadline, maximum data age, peak 95th-percentile report latency, recovery time and available change window. A missed deadline can outweigh a lower average latency.
- **Cost and resources.** Set a common planning horizon, minimum worthwhile improvement, budget and staff limit. Include compute, memory, storage, integration, dual running, support and displaced work. Count delayed delivery once even if several stages contribute.
- **Technical and compliance limits.** Identify peak readers, overlapping writers, data growth, required SQL and reporting connectors, allowed data locations, access rules, audit and retention duties. A design that cannot enforce an obligation is ineligible.

## Options under the same workload and service targets

| Option | Potential benefit | Cost and work displaced | Main risk and way back |
| --- | --- | --- | --- |
| Keep Postgres unchanged | Preserves current interfaces and staff capacity | Current operating cost continues, possible savings deferred | Any existing delay persists. Reopen on a measured miss or cost increase. |
| Tune Postgres | Could remove a specific bottleneck with limited disruption | Engineering and validation time displace other fixes | A plan change can hurt other reports. Replay the full workload and retain the previous configuration. |
| Use DuckDB for selected batch reports | Tests whether expensive aggregations benefit while shared reporting stays in place | Two execution paths require reconciliation and support | Copies may become stale or expose data. Restrict inputs, verify cutoff and permissions, and reroute the job to Postgres on failure. |
| Replace the reporting warehouse with DuckDB | Could extend a proven gain across reports | Conversion, serving, training and parallel operation delay other delivery | Peak refreshes may disrupt readers. Rehearse failback to a current Postgres copy before switching consumers. |

## Proposed next action and decision rule

The strongest objection to waiting is that a recurring reporting delay could already be costly. **Within five working days of authorization** (proposed), the Platform Engineering lead should bring the reporting product owner a baseline from an ordinary cycle and a peak cycle, with affected reports, stage timings, costs, agreed targets and evidence gaps. The product owner accepts the baseline when it represents critical consumers and shows which target is missed or what saving would justify a trial. If neither case exists, retain Postgres.

If a gap warrants a separately approved trial, replay the same permitted snapshot, cutoff, report definitions and peak read/write schedule under comparable resource limits. Start with the costly report and a critical control report. Record versions, inputs, failures, timings and spend. Compare detail rows, keys, totals and access by role. Test refresh failure and recovery. A sample can justify widening the test only.

Revisit at baseline review and after any trial. Prefer tuning if it meets the targets at lower total cost. Limit DuckDB to batch work if gains hold only there and cover the extra support. Consider full replacement only if all critical consumers pass, no unexplained discrepancies remain, recovery works and the agreed gain survives migration and operating costs. Growth beyond the tested load reopens the choice.

Stop and escalate unclear authority, unauthorized access, conflicting results or failed recovery to the decision owner. Treat this comparison as L1 and production change as L2. Require a written decision, explicit authorization, independent review, a tested rollback path and human acceptance before cutover. Record the actual choice, decision date, rationale, trade-off, revisit trigger and first action with owner, deadline and acceptance condition. No choice has been approved.

## Guidelines applied

I assumed **Data Department Work Guidelines v11.2.0**, the newest [published tag](https://github.com/HengYangDS/data-department-work-guidelines/tags) checked on 29 December 2026, because no release was specified. I read the local Git tag via `git show v11.2.0:docs/README.md` and followed [Direction and Decisions → Frame a decision](https://github.com/HengYangDS/data-department-work-guidelines/blob/v11.2.0/docs/README.md) and Follow the Work Through.

- **decide.md** — Frame the Right Problem, Keep Six Meanings Distinct, Use the Smallest Sufficient Model, Make the Choice Comparable and Actionable, Record the Choice and Next Action, Decision Readiness.
- **charter.md** — Two Kinds of Authority, Form Follows Risk, Roles and Records, Stop and Escalate.
- **data.md** — Ownership and Change Boundaries, Assign Modeling and Lifecycle Decisions, Change Shared or Production Data.
- **communicate.md** — Structure a Decision Document, Review Before Sending.
- **deliver.md** — Before Acting, Close the Work, Evidence Sets the Limit of the Claim.
- **human-agent.md** — Delegate a Boundary, Not a Pile of Context, Execute and Verify, Agent Execution.

I did not read the full handbook, including the coaching and practice-improvement topics, or inspect warehouse data or systems. The proposed roles, timing and tests await confirmation.
