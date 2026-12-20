# Migration plan: Python 3.9 + Celery 5.2 → Python 3.12 + Dramatiq (Redis)

Status: draft v1 — planning only. Nothing in this document has been executed.

## 0. What this plan is based on

Facts read from the workspace `requirements.txt` (2026-12-19):

```
python==3.9
celery==5.2
redis==4.5
```

The repository contains no application code, test suite, task definitions, deployment manifests or data schema. Every statement below that depends on those is marked **[verify]** and must be filled from a read-only inventory before Phase 0 can exit. The plan is written so the gates hold for any such findings.

Working assumptions (each is a decision gate in Phase 0):

- **A1** Redis is the Celery broker (implied by `redis` in the same file; it may be a cache only). If false: replace Redis with the real broker in every command below; the cutover shape does not change.
- **A2** Tasks are synchronous (no `async def` workers) and side effects live in a relational database. If false, prefer Arq (async-native) and replace the reconciliation queries with the database's equivalent.
- **A3** There is downtime tolerance of a short write freeze for task enqueue (target ≤ 30 min) but not for HTTP reads.
- **A4** Both Python 3.9 and 3.12 interpreters can be installed on the same hosts side by side.

Out of scope: changing what any task does. The migration changes where and how tasks run, not their side effects.

## 1. Target stack and queue choice

Target: Python 3.12, new worker process group, Redis broker and result store, queue names prefixed `tasks:` (separate from every Celery key name — old and new consumers must never read the same key).

### 1.1 Queue candidates

| Criterion (weight) | Dramatiq 1.x + Redis | Arq | RQ |
| --- | --- | --- | --- |
| Closest to Celery's programming model (retries, time limits, queues) | High: middleware, per-actor retries, time limits | Medium: `retry`, no time-limit middleware | Medium: retries, job timeouts |
| Scheduling (Celery beat replacement) | External package `dramatiq-crontab` or OS scheduler; verify maintenance | Built-in cron jobs | Built-in scheduler |
| Workflow primitives (chain/group/chord) | Recent `Pipelines` middleware; verify version **[verify]** | Limited | None |
| Async tasks | No | Yes | No |
| Broker | Redis, RabbitMQ | Redis only | Redis only |
| Python 3.12 | Supported; pure Python | Supported | Supported |
| Result store | External `dramatiq-results` **[verify]** | Built-in Redis results | Built-in |
| Operating model | Prefork worker processes, same as Celery | asyncio | Forking worker (not on Windows) |

**Recommendation: Dramatiq**, unless Phase 0 finds the task code is asyncio-native (then Arq). RQ is the fallback if the census shows no retries, no time limits, and no scheduling at all. Record the decision and its reason in the repository's decision record; do not carry a second queue library "for later".

### 1.2 Celery feature census → target mapping

Produce this table from the code in Phase 0; each row gets a count of call sites and a target design.

| Celery feature | How to find it | Target |
| --- | --- | --- |
| `@task`, `.delay`, `.apply_async` | grep decorators and call sites | Actor + `send` / `send_with_options`; all callers go through one dispatch seam (Phase 1) |
| `retry`, `max_retries`, `countdown`, `autoretry` | grep kwargs | Dramatiq `Retries` middleware; retry policy declared per actor |
| `time_limit`, `soft_time_limit` | grep kwargs | `TimeLimit` middleware; confirm it is a hard kill, not a signal |
| `beat_schedule`, `crontab` | settings | One scheduler, single instance. Must not coexist with beat during cutover. |
| `chain`, `group`, `chord` | grep imports | Explicit orchestrating function calling actors in order; chord → callback actor that counts completions |
| `AsyncResult.get`, `result_backend` | grep | Read result from the ledger/DB, never block a request on a task result |
| `acks_late`, `task_acks_on_failure_or_timeout` | settings | Dramatiq acknowledges after the actor returns — at-least-once. See §2.2. |
| `rate_limit` | grep kwargs | Token bucket in the actor or a separate throttle; no built-in replacement |
| `queue`, routing, priority | settings | Distinct Dramatiq queues and worker processes; priority queues are a separate process pool, not priorities within a queue |
| `task_routes`, `worker_prefetch_multiplier` | settings | Worker `--concurrency`, broker queue selection |
| `signal` handlers | grep | Middleware |
| `worker_send_task_events`, Flower | settings/ops | Metrics middleware + existing metrics/log stack; no new dashboard unless asked |

## 2. Compatibility checks

Each check is a gate: a failing check blocks the phase that follows it. Commands assume `SRC` is the application source root.

### 2.1 Python 3.9 → 3.12

Run inside a clean 3.12 virtualenv with its own lockfile; do not edit the 3.9 lockfile.

1. **Removed stdlib modules** (removed in 3.12): `distutils`, `imp`, `asynchat`, `asyncore`, `smtpd`, `unittest` aliases (`failUnless`, `assertEquals`, …), `configparser.LegacyInterpolation`, `unicodedata.ucd_3_2_0`. Scan and fix:
   `grep -rnE "(^|\s)(import|from)\s+(distutils|imp|asynchat|asyncore|smtpd)\b" $SRC`
   Pass: zero hits, or each hit has a replacement in the 3.12 branch.
2. **Deprecated calls that bottom out later**: `datetime.utcnow()`/`utcfromtimestamp()`, `locale.getdefaultlocale()`, `pkg_resources` imports. Pass: listed and either fixed or accepted with a written exception.
3. **Third-party wheels for cp312**: build the 3.12 lockfile, then `pip install --only-binary=:all: -r requirements-3.12.txt` in a 3.12 venv. Pass: every package installs as a cp312 wheel (or is pure Python), no source build required on the deploy host. `redis==4.5` predates 3.12; plan to move to redis-py ≥ 5 in the 3.12 set **[verify]**.
4. **Celery itself stays on 3.9.** Python 3.12 support landed in the Celery 5.3 line; Celery 5.2 is not supported on 3.12 **[verify against its release notes]**. Do not upgrade Celery to fix this — the legacy stack is frozen on 3.9 until it is retired. The new stack has no Celery dependency.
5. **Behavior deltas to test, not just import**: integer-string conversion limit (4300 digits, affects parsing of untrusted numeric input), `ssl` default cipher/TLS minimums, `asyncio` API removals, `zoneinfo` vs `pytz` if time zones are used, `PYTHONHASHSEED`-dependent ordering in any serialized output.
6. **Test suite on 3.12**: run the project's full test command under 3.12. Pass: same pass set as 3.9 (or each new failure has a linked cause and fix). Record both runs.
7. **Static import check**: `python3.12 -m compileall -q $SRC` plus importing every module the worker imports (task modules included).

### 2.2 Task-queue semantics (what actually changes between Celery 5.2 and Dramatiq)

| Behavior | Celery 5.2 default | Dramatiq | Consequence and required check |
| --- | --- | --- | --- |
| Ack timing | Ack on receipt (`acks_late=False`); a crashed worker loses the task | Ack after the actor returns; unacked message is redelivered after the visibility timeout | At-least-once. Every actor must be idempotent under its idempotency key (§3). Test: kill a worker mid-task, confirm redelivery and a single side effect. |
| Failure retry | No retry unless `retry` is called | `Retries` middleware retries on exception per actor | Annotate each actor; a non-idempotent actor must not be auto-retried |
| Time limit | Soft kill via signal, hard kill | Hard kill of the worker process | In-flight state must be safe to abandon; short tasks only if this is a change **[verify]** |
| Result | Result backend key, blocking `get()` | No built-in result store | Replace `get()` with ledger/DB reads |
| Serialization | JSON by default (pickle only if configured) | Pickle by default | Configure `JSONEncoder` explicitly. Check every message in flight during cutover decodes; if the old stack ever used pickle, the replay tool must carry a pickle reader for old messages only |
| ETA / countdown | Native, stored in broker sorted set | Not native | Convert to scheduler entries or delayed send; inventory all ETA tasks first |
| Prefetch | `worker_prefetch_multiplier` | Worker pulls up to concurrency | Throughput check under load |
| Periodic tasks | Beat, one scheduler | External scheduler, must be a single instance | Two schedulers = duplicate runs; the seam guarantees one |

### 2.3 Per-actor contract tests (run against both implementations)

For every actor, in one parametrized test suite that runs on the old stack (3.9) and the new stack (3.12):

- Same output (or same DB rows) for the same input, compared field by field excluding timestamps.
- Input is JSON-serializable; rejects non-serializable input with a named error.
- Duplicate delivery with the same idempotency key produces one side effect.
- Retryable error → retried up to the declared maximum, then dead-lettered.
- Non-retryable error → dead-lettered immediately, no retry.
- The actor does not import Celery (grep) and does not read the broker directly.

Gate: 100% of actors have this test; no actor ships without one.

## 3. Ledger and data reconciliation

### 3.1 The ledger is the source of truth

Add one table (reuse an existing outbox if one exists — do not add a second):

```
task_ledger(
  task_id           uuid primary key,
  actor             text not null,
  args_hash         text not null,        -- sha256 of canonical JSON args
  idempotency_key   text not null unique,
  backend           text not null,        -- 'celery' | 'dramatiq'
  state             text not null,        -- 'pending' | 'running' | 'done' | 'dead'
  enqueued_at       timestamptz not null,
  finished_at       timestamptz
)
```

Rules:

- The producer writes the ledger row **in the same database transaction as the business change**. Dispatch happens after commit (relay or post-commit hook). A crash between commit and dispatch leaves a `pending` row, which the relay picks up.
- The actor's first statement inserts `(idempotency_key)` into `processed_tasks` in the transaction of its side effect; a duplicate insert means the side effect already happened and the actor returns success without doing it again.
- The dispatch seam reads `backend` from the ledger row, not from process config, so a rolling deploy cannot split producers across two backends.

This is the one new entity the plan adds. Without it, "what should have run" is unknowable once the old broker is emptied.

### 3.2 Inventory before cutover (read-only, runs any time)

1. **Ledger vs broker**: for each backend, `SELECT count(*) FROM task_ledger WHERE state IN ('pending','running')` must equal the number of messages the broker holds (queue lists + unacked/visibility set + ETA set). Mismatch rows are investigated, not forced.
2. **Broker keys** (Redis): `redis-cli --scan --pattern 'celery*' | sort`, then `LLEN`/`HLEN`/`ZCARD` per key. Decode message bodies (base64 → JSON: `headers.id`, `headers.task`) to compare task-id sets, not only counts.
3. **Result keys**: `celery-task-meta-*` count; these are history, not work. They can expire on their own.
4. **Backups**: DB snapshot and Redis `BGSAVE` (copy the RDB file) taken before cutover; record timestamps and paths in the cutover record.

### 3.3 Reconciliation queries (used as gates at cutover and as post-checks)

| Check | Query / comparison | Pass |
| --- | --- | --- |
| R1 no lost work | `pending+running` ledger rows (old backend) == broker message ids; set difference both ways empty | exact |
| R2 replay complete | ledger rows `backend='dramatiq'` and `state='pending'` == new queue message ids | exact |
| R3 no double run | count of `processed_tasks` rows with two ledger rows for the same `idempotency_key` | 0 |
| R4 no stuck | `state='pending'` older than 15 min and not in a queue | 0 |
| R5 business totals | per actor, for the cutover window, compare `count(*)`, `sum(amount)`-style aggregates of the affected tables against a snapshot taken at T-0 | equal (or difference explained by a named in-flight task) |
| R6 dead letters | `state='dead'` since cutover | equal to the pre-cutover baseline rate; each new entry reviewed |
| R7 queue drain after cutover | old Celery keys empty, `LLEN` 0, `unacked` 0 | 0 |

R5 needs the list of tables each actor writes; fill it from the census in §1.2. Snapshot the aggregate at T-0 before replay: `CREATE TABLE recon_snapshot AS SELECT ...` in a scratch schema, not in production tables.

Corrections: a ledger row with no message and no side effect is re-sent from the ledger (idempotent). Never hand-insert into a broker. A side effect with no ledger row is a bug to record, not to patch by hand.

## 4. Phases

| # | Phase | Exit condition |
| --- | --- | --- |
| 0 | Inventory and decision: fill **[verify]** items, run §2.1 scans, decide Dramatiq vs Arq | Decision recorded; assumption list closed |
| 1 | Dispatch seam + ledger: one `enqueue(actor, args, idempotency_key)` interface, Celery implementation, ledger table and `processed_tasks`, relay | Old stack still runs, now routed through seam; duplicate-delivery test passes on Celery path |
| 2 | New backend behind the seam: Dramatiq actors, JSON encoder, retries/time limits, scheduler; same contract tests | §2.3 passes on both; 3.12 test suite green |
| 3 | Staging rehearsal with a copy of production data: full cutover and rollback run twice, once deliberately made to fail | Gates R1–R7 all observed; rollback timed and documented |
| 4 | Production cutover (§5) | R1–R7 pass; window closed |
| 5 | Decommission: Celery workers and beat off, Celery removed from dependencies, seam collapsed or kept as one implementation, old Redis keys expired, runbooks updated | Legacy paths deleted; `pip check` on 3.12 clean; no Celery import anywhere |

Rollback stays exercisable through Phase 4 and for one full business cycle after cutover (define the date at cutover; default 24 h). After that it is fix-forward.

### Phase 1 detail: the seam and the relay

- `enqueue(actor, args, idempotency_key)` inserts the ledger row and returns; the relay (a process, leader-elected by a DB advisory lock or a single replica) reads `pending` rows in `enqueued_at` order and dispatches to the row's `backend`.
- The relay is at-least-once: it may dispatch a row twice after a crash; `processed_tasks` makes that harmless.
- The relay is the one place that changes backend: `UPDATE task_ledger SET backend='dramatiq' WHERE state='pending' AND backend='celery'` inside the cutover, and the reverse for rollback. Producers and actors never read a config flag for routing.
- Dispatch to Celery keeps `task_id = ledger.task_id`, so the old id and the ledger id are the same value.

## 5. Exact cutover

All times are relative to T0, the start of the enqueue freeze. Target window: ≤ 30 minutes; rollback decision point at T+25.

### 5.1 Preconditions (all must be true before T-1h)

- [ ] Phase 3 rehearsal ran the same runbook against a production-data copy; timings recorded.
- [ ] New workers deployed at scale 0 (or running with no queue bound) on Python 3.12; old workers and beat running; beat disabled at T0.
- [ ] Feature flag `TASK_ENQUEUE=hold` exists and was tested: API accepts requests, enqueue writes the ledger row, relay pauses when the DB row `task_control.relay_paused = true`.
- [ ] DB and Redis backups completed and restorable (restore verified on the copy, not on prod).
- [ ] One person owns the go/no-go at each gate; one owns rollback.
- [ ] Dashboards: queue depth both brokers, actor error rate, actor duration p95, dead-letter count.

### 5.2 Steps and gates

| Time | Step | Gate to pass before the next step |
| --- | --- | --- |
| T-10 | Announce window; set `task_control.relay_paused = true`. API still accepts requests; tasks accumulate as `pending` ledger rows. | — |
| T0 | Stop old consumers: `celery control cancel_consumers` (or SIGTERM workers), let running tasks finish up to 10 min. Stop beat. | Active tasks = 0, or each remaining one named in the cutover record |
| T+10 | **G1** — R1: ledger `pending` rows vs old broker ids, set-equal both ways. If any ledger `pending` row has no message, it was never dispatched: leave it; the relay will dispatch it to the new backend. | R1 pass |
| T+12 | Replay: `UPDATE task_ledger SET backend='dramatiq' WHERE state='pending'`, resume relay for the replay batch. | — |
| T+17 | **G2** — R2: new queue ids == ledger `dramatiq` `pending` ids. Start new workers (they are already deployed, idle). | R2 pass, workers healthy, R3 = 0 |
| T+20 | **G3** — first 20 tasks complete; error rate ≤ pre-cutover baseline; p95 duration ≤ 2× baseline; R4 = 0. | pass → continue; fail → rollback (§6) |
| T+25 | Smoke the top business flows that call tasks; R5 aggregates equal snapshot; review R6 dead letters. | pass → close; fail → rollback |
| T+30 | Close: set `task_control.relay_paused = false` (normal), record T_close, backend, gate results and backup paths. | — |

After close: observe for 24 h with R4/R6 checked every 15 minutes (an existing monitor, read-only). Old Celery keys must stay at 0 for the whole period.

Notes:

- Never start new workers while old workers can still read the old keys, and never let the relay dispatch to both backends for the same row: the backend column is the only switch.
- Beat is not restarted on the new scheduler until after G3; a missed period is run once at start and recorded.
- If a task is mid-flight at T0 and exceeds the 10-minute drain, it is allowed to finish; cutover waits. Do not kill it unless it exceeds its own time limit (then it is in `running` with a known id and handled as in §6).

## 6. Rollback

Two distinct rollback points. Both start with `task_control.relay_paused = true`.

### 6.1 Before G2 (no new worker has consumed anything)

1. Set `task_control.relay_paused = true`.
2. `UPDATE task_ledger SET backend='celery' WHERE state='pending' AND backend='dramatiq'`.
3. Purge any messages already in the new queue: read their ids from the new broker, verify each id is in the ledger, delete only those keys/messages (they were never consumed).
4. Resume relay; restart old workers and beat.
5. Verify: old broker ids == ledger pending ids (R1 mirrored). No side effects were produced on the new path.

### 6.2 After G2, within the rollback window

1. Pause relay. Stop new workers gracefully (finish running tasks, up to 10 min); record any task still `running` in the ledger.
2. Reconcile: the ledger, not the new broker, is the work list. For every row `state IN ('pending','running')` with `backend='dramatiq'`: set `backend='celery'`. `running` rows whose worker was killed mid-task return to `pending` and are safe because the actor is idempotent.
3. Purge the new queue completely (all ids must be in the ledger; if an id is not, stop and investigate).
4. Resume relay to dispatch `pending` rows on Celery; restart old workers and beat.
5. Verify: R1 mirrored passes; R3 = 0 (no `processed_tasks` duplicate); completed tasks are not re-run because the relay dispatches only ledger rows that are `pending`, and the old actor inserts into `processed_tasks` in the side-effect transaction.
6. Record the rollback time and the list of tasks completed on the new backend.

### 6.3 When rollback is no longer possible

Once an actor has run on 3.12 and written a result the 3.9 code cannot reproduce (code or dependency behavior differs), re-running it on Celery would produce a second, different side effect. Rollback is therefore allowed only while the task code is behavior-identical on both interpreters — which Phase 2 contract tests establish and which lasts until the first 3.12-only change is merged. After the window the only path is fix-forward on the new backend.

Rollback itself is exercised in Phase 3 twice, including one induced failure (stop a new worker mid-batch), with timings recorded.

## 7. Risks

| Risk | Trigger | Mitigation |
| --- | --- | --- |
| Duplicate side effect from at-least-once redelivery | worker kill, relay crash, replay | `processed_tasks` unique key in the side-effect transaction; tested in §2.3 and Phase 3 |
| Lost task: ledger row dispatched then broker flushed | purge or Redis loss | Recover from the ledger (`state='pending'`), never from broker memory |
| Old and new consumers on one key | misconfiguration | Distinct key prefix `tasks:`; the relay is the only dispatcher; G1/R2 assert both sides |
| Pickle message undecodable | old stack configured pickle | Read serializer setting in Phase 0; replay tool uses a pickle reader only for old messages |
| ETA/countdown tasks lost | inventory miss | §3.2 item 2 enumerates sorted-set entries; rebuild as scheduler entries |
| Celery beat still running | deploy mistake | beat stopped at T0 and not restarted; single scheduler enforced in Phase 5 |
| 3.12-only dependency missing on host | wheel gap | §2.1 item 3 gate |
| Rollback after behavior change | late failure | window closed at cutover (default 24 h); fix-forward after |

## 8. Open items to close before Phase 0 exits

1. Real broker and queue names **[verify]**.
2. Task count, feature census (§1.2) and tables each actor writes.
3. Whether tasks are async; whether the app uses chains/chords/ETA heavily (moves the choice to Arq or to a scheduler design).
4. Whether an outbox already exists (the ledger reuses it).
5. Rollback window length for this service (default 24 h).
6. Staging environment with a production-sized data copy for Phase 3.
