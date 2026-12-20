# Decision frame: moving the reporting warehouse from Postgres to DuckDB

**Status:** draft frame, not a decision and not a proposal approval. Deferred:
the facts that decide it (section 4) have not been collected. The decision owner
is asked to decide one thing now: whether to authorize a bounded evaluation
(section 7).

**Guidelines release:** v11.1.0, read 2026-12-19 from a clone of
`github.com/HengYangDS/data-department-work-guidelines` at that signed tag
(commit 0d873cf7). No release was named in the request, so the newest tag was
assumed. Sections applied and what was not read: last section.

## 1. Summary

The question is whether the reporting warehouse should move its system of record
from Postgres to DuckDB. Nothing in this session shows the warehouse's size,
query load, concurrent writers, or consumer list, so no evidence-based answer
exists yet; the request is to frame the decision, and the frame says so.

Decisive fact from public documentation: DuckDB in its native format allows one
read-write process at a time; several processes may read the same file, and
several processes may write only through Quack (a client-server protocol) or
DuckLake with a Postgres catalog (DuckDB 2.0 docs, Concurrency, read
2026-12-19). That directly meets a shared reporting warehouse where more than one
job loads data, and it is the question the evaluation must test.

**Requested decision now:** may a bounded, read-only evaluation run for four
weeks to collect the baseline in section 4 and test one DuckDB path against it?

## 2. Decision, problem and ownership

| Item | Answer | Basis |
| --- | --- | --- |
| Decision to make | Whether to replace Postgres as the reporting warehouse's system of record, or to keep it and use DuckDB beside it | Request |
| Decision owner | Not named in the request. Proposed: the technical owner for the reporting warehouse (Platform Engineering, per data.md "Assign Modeling and Lifecycle Decisions", technical choices) | Proposal; charter.md "Name the owner" requires a person |
| By when | Not set. Proposed: decide the pilot now; the move-or-not decision after the evaluation, 4 weeks from authorization | Proposal |
| Task lead / acceptor | Not named. The decision owner names the task lead; the acceptor is the owner who confirms the chosen outcome | Proposal |

**Subject:** the reporting warehouse that serves reports and dashboards; its
schema, data, load jobs, queries and consumers.
**Scope:** the store that production reporting reads from. **Non-goals:** the
department's operational or transactional databases, the BI tool, the semantic
meaning of metrics (unchanged whatever the store), and the modeling and
lifecycle decisions that *own* shared definitions (data.md).
**Time:** facts in this frame are as of 2026-12-19; valid until the baseline is
taken.
**Constraints to name before deciding:** reporting freshness and query latency
the consumers already rely on; backup, recovery and access permissions; cost of
the move in engineering time; and any compliance boundary on where the data may
live. Values are unknown (section 4).

Risk level: a move of a production reporting store with a cutover and possible
deletion of old copies is **L2** under charter.md "Form Follows Risk", so a
decision needs explicit authorization, a rollback path, independent review and
human acceptance. The evaluation itself is L1: record problem, options, path
and acceptance in the existing work record.

## 3. Six kinds of statement

| Kind | What the frame holds |
| --- | --- |
| Fact | DuckDB 2.0 native-format concurrency is single-process read-write, multi-process read-only; multi-process writes go through Quack or DuckLake with a Postgres catalog. Source: duckdb.org 2.0 docs, Concurrency page, read 2026-12-19. DuckDB's `postgres` extension can attach a running Postgres and read or copy tables from it (docs, PostgreSQL Extension, same date) |
| Fact | The warehouse's volume, table count, query mix, concurrent loaders, consumers, freshness target, and current pain are not known in this session. Source: no records were supplied and none were read |
| Hypothesis | The warehouse is read-heavy with one loader, so DuckDB's limit does not bite. Refuted by finding more than one concurrent writer process or a need for row-level updates during the day |
| Hypothesis | Postgres latency or cost is the present pain. Refuted by measuring the query mix: if the pain is the BI tool or the models, neither store change fixes it |
| Inference | If more than one process loads concurrently, a plain DuckDB file cannot replace Postgres as the shared write target without adding a server layer, which would put back much of what Postgres provides. Strength: follows from the documented concurrency model, likely for a warehouse |
| Judgment | Not enough is known to recommend a move. Confidence: high that the frame is deferred; the direction after the evaluation is open |
| Decision | None made. Only the decision owner can make it |
| Action | See section 7 |

## 4. Unknowns that would change the decision

Each is collected in the evaluation and recorded with source and date.

1. Data volume, table count, largest table, and growth per month.
2. Query mix and latency: how many reports, how often, p50 and p95, against what
   freshness target.
3. Concurrent writers: how many processes load the warehouse and when.
4. Present pain and comparison baseline: what Postgres costs now (money,
   engineering time) and what failure mode prompts the question.
5. Consumers and their means of access: BI tool, scripts, API; who would need to
   change.
6. Permissions, backup and recovery today; who holds them.

## 5. Options (same basis)

| Dimension | 1 Keep Postgres | 2 Replace with DuckDB file | 3 Keep Postgres as system of record; DuckDB as read layer |
| --- | --- | --- | --- |
| Solves what | Baseline | Single-writer analysis only | Faster analytical reads over the same data |
| Main risk | Present pain continues | One-writer limit; migration of loaders and consumers | Two stores, a copy to keep in sync (DuckDB `postgres` extension or export) |
| Migration cost | None | High: schema, loaders, consumers | Low to medium: consumers that opt in |
| Reversibility | — | Low after cutover | High: drop the read layer |
| Cost / maintenance | Current | To measure | One more component to monitor |

Option 2 is the question as asked. Option 3 is the smallest step that tests
DuckDB's value on the real query mix without touching the system of record.
Option 1 is the baseline; choosing it now leaves the question unanswered.

## 6. Recommendation

Authorize a four-week, read-only evaluation (section 7), then decide between
options 1–3 on the baseline. Do not start a migration now: the decisive facts
are missing, and the documented concurrency limit is unresolved for a shared
warehouse.

Strongest objection: a pilot can become an open-ended detour. Bound it: one
named owner, four weeks, the baseline list in section 4 as the deliverable, and
a decision review on the end date.

Revisit trigger: the evaluation ends, or any consumer reports that reporting
freshness or permissions changed.

## 7. Action and acceptance

| Action | Owner | Deadline | Completion condition |
| --- | --- | --- | --- |
| Decide whether to authorize the evaluation | Decision owner (proposed: technical owner, Platform Engineering) | Now | A recorded decision or a deferral with the missing fact named |
| If authorized: collect the baseline in section 4 and run one DuckDB read-layer trial on the real query mix | Task lead (to be named) | 4 weeks from authorization | Baseline recorded in the work record with source and date; trial result showing latency, one-writer limit if any, and uncovered cases |
| Decide option 1, 2 or 3 at the decision review | Decision owner | End of the 4 weeks | Decision recorded with its reason, trade-off, revisit condition and date |

Acceptance: the decision owner confirms the review against the recorded
baseline. The work stays **Deferred** until the baseline exists and **Planned**
once the evaluation is authorized.

## 8. Guidelines applied

Release v11.1.0 (signed tag, commit 0d873cf7), read 2026-12-19 from the clone.
Sections applied: charter.md "Form Follows Risk", "Stop and Escalate",
"Two Kinds of Authority", "Name the owner"; decide.md "Frame the Right
Problem", "Keep Six Meanings Distinct", "Use the Smallest Sufficient Model",
"Make the Choice Comparable and Actionable", "Decision Readiness";
communicate.md "Structure a Decision Document", "Write for Fidelity, Clarity,
and Elegance"; data.md "Ownership and Change Boundaries", "Assign Modeling and
Lifecycle Decisions", "Change Shared or Production Data"; deliver.md "Before
Acting".

Not read: grow.md, evolve.md, and the parts of data.md, deliver.md,
human-agent.md and charter.md outside these sections; the decisions/ folder.
