# Migration plan: Python 3.9 + Celery 5.2 to Python 3.12 + a new task queue

## 1. Summary

The service moves through three cutovers, each with one variable and its own rollback, followed by one contract step that is the only point of no return:

| Phase                | Changes                                                                      | Stays the same                   | Rollback                         |
| -------------------- | ---------------------------------------------------------------------------- | -------------------------------- | -------------------------------- |
| 0. Inventory         | nothing (read-only)                                                          | everything                       | not needed                       |
| 1. Dependency bridge | Celery 5.2.0 to 5.6.x, kombu to 5.6.x, redis-py to 6.4.x                     | Python 3.9, Celery, Redis broker | redeploy the previous image      |
| 2. Interpreter       | Python 3.9 to 3.12                                                           | the Phase 1 lockfile versions    | redeploy the 3.9 image           |
| 3. Task queue        | Celery to the new queue, one task type at a time, then the periodic schedule | Python 3.12, Redis server        | flip that task type's route back |
| 4. Contract          | remove Celery code, config, workers and Redis keys                           | the new queue                    | none by switch; see section 10   |

The order follows from published support ranges (section 2): Celery 5.2.0 does not declare Python 3.12, and most current releases of the candidate queues require Python 3.10 or later. Celery 5.3.5 to 5.6.x declare both 3.9 and 3.12; 5.6.x is the newest of them, so it is the bridge.

Two decisions are open before Phase 3 starts: which task queue (D1) and whether the target stays 3.12 (D2). Phases 0 to 2 do not depend on either.

## 2. What is known and what is not

Facts (read 2026-12-19 from the PyPI JSON API and `peps.python.org/api/release-cycle.json`):

- The only project file is `requirements.txt`: `python==3.9`, `celery==5.2`, `redis==4.5`.
- `python==3.9` is not installable: PyPI has no project named `python` (HTTP 404). If this file is fed to `pip install -r`, it fails, so the environment that actually runs in production is built from somewhere else (a lockfile, an image, a Dockerfile). Phase 0 finds it; until then the real versions are unknown.
- Under PEP 440, `celery==5.2` matches only 5.2.0 and `redis==4.5` only 4.5.0, not later patch releases.
- Celery 5.2.0 and 5.2.7 declare Python 3.7 to 3.10. Celery 5.3.5 is the first release declaring 3.12. Celery 5.6.3 (2026-03-26) requires `>=3.9` and declares 3.9 to 3.13. Celery 5.7.0 requires `>=3.10`.
- kombu 5.6.2 declares 3.9 to 3.13 and its `redis` extra requires `redis>=4.5.2,<6.5,!=4.5.5,!=5.0.2`. kombu 5.7.0 requires `redis>=6.4.0,<9`.
- redis-py 4.5.x declares up to 3.11; 5.2.1 is the first declaring 3.12; 6.4.0 and 7.0.0 declare 3.9 to 3.13; 8.x requires `>=3.11`.
- Python 3.9 reached end of life on 2025-10-31. Python 3.12 is in security-only status until 2028-10. Python 3.14 and 3.15 are in bugfix status (end of life 2030-10 and 2031-10).

Unknown until Phase 0 (each blocks the phase in brackets):

- The deployed versions, the Redis server version and its `maxmemory-policy` [1].
- The registered tasks and the Celery features they use (ETA, retries, canvas, rate limits, time limits, priorities, routing) [3].
- Whether anything outside this repository publishes Celery messages (`send_task` from another service, another language, a cron job) [3, 4].
- Where the beat schedule lives (static `beat_schedule` or a database scheduler such as `django-celery-beat`) [3].
- Whether callers read task results by id later (`AsyncResult(id)`, ids stored in a database) [3].
- The task serializer (`task_serializer`, `accept_content`); pickle raises the cross-version risk in Phases 1 and 2 [1, 2].
- Which tasks are idempotent; every non-idempotent task needs an idempotency key before Phase 3 moves it [3].

## 3. Decisions

### D1. Which task queue (owner; needed before Phase 3)

The request names no target. The choice is scored against the Celery features the Phase 0 inventory finds in use. Verified metadata (PyPI, 2026-12-19):

| Candidate             | Latest         | Python       | Redis client pin           | Coexists in one environment with           |
| --------------------- | -------------- | ------------ | -------------------------- | ------------------------------------------ |
| Dramatiq              | 2.2.1          | >=3.10       | `redis>=4.0,<9`            | Celery 5.6 or 5.7                          |
| RQ                    | 3.1.0          | >=3.10       | `redis>=5.0.1`             | Celery 5.6 (redis 5.0.1 to 6.4.x) or 5.7   |
| arq                   | 0.28.0         | >=3.9        | `redis[hiredis]>=4.2.0,<6` | Celery 5.6 only (redis 4.5.2 to 5.x)       |
| taskiq + taskiq-redis | 0.13.0 / 1.2.4 | >=3.10       | `redis>=8.0.0,<9`          | Celery 5.7 only (kombu 5.7 allows redis 8) |
| Huey                  | 3.5.5          | not declared | `redis>=3.0.0`             | Celery 5.6 or 5.7                          |

The last column comes from intersecting the pins above; the resolver check in Phase 3 step 3.1 confirms it. Feature fit (delays, retries with backoff, periodic scheduling, result storage, workflow primitives that replace chains, groups and chords, async or sync task bodies) is checked against the chosen library's own documentation at D1; this plan does not assert it.

Requirements the chosen queue must meet, whatever it is: at-least-once delivery with acknowledgement after execution, delayed delivery, retries with backoff, a dead-letter or failed-job store, per-message ids that can be logged, graceful worker shutdown that returns unstarted messages, and a key prefix or database setting so it can share the Redis server without touching Celery's keys.

### D2. Target Python minor (owner; needed before Phase 2)

The plan targets 3.12 as requested. 3.12 receives security fixes only and reaches end of life in 2028-10. Choosing 3.14 instead changes Phase 2 only: Celery 5.6.3 declares up to 3.13, so a 3.14 target needs Celery 5.7 (which needs Python >=3.10), and the bridge then becomes two steps (5.6 on 3.9, 5.7 on the new interpreter). Without an answer the plan proceeds with 3.12.

## 4. Phase 0: read-only inventory

Nothing here changes a running system. Each item's output is kept with the migration record and feeds a later gate.

1. Deployed environment, from one running worker and one producer process:
   - `python -VV`, `pip freeze`, the image tag and the file it was built from.
   - `celery -A <app> report` (Celery, kombu and transport versions, effective settings).
2. Redis: `redis-cli INFO server` (version), `INFO memory`, `CONFIG GET maxmemory-policy`, `CONFIG GET maxmemory`. A policy other than `noeviction` can evict queued messages and must be changed (with the Redis owner) before Phase 3.
3. Task inventory:
   - Runtime: `celery -A <app> inspect registered`, `inspect stats`, `inspect active`, `inspect reserved`, `inspect scheduled`.
   - Code, per repository root: `rg -n "@(\w+\.)?task\(|@shared_task|\.delay\(|\.apply_async\(|send_task\(|\.s\(|\.si\(|chain\(|group\(|chord\(|AsyncResult|beat_schedule|task_routes|task_serializer|accept_content|acks_late|time_limit|rate_limit|autoretry_for|max_retries|countdown|eta=" <repo>`.
   - For each task record: name, queue, producers, options used, longest observed runtime, retry policy (`max_retries` times the longest countdown gives its retry horizon), whether it is idempotent, whether its result is read.
4. External producers: list every client of the broker (`redis-cli CLIENT LIST`, grouped by `addr` and `name`) and match each to a known service. An unmatched client blocks Phase 4.
5. Broker state baseline: for each queue `LLEN <queue>`, plus `HLEN unacked` and `ZCARD unacked_index`; result keys with `redis-cli --scan --pattern 'celery-task-meta-*' | wc -l` (never `KEYS`).
6. Delay horizon: the furthest ETA among scheduled tasks and the longest retry horizon. Celery's Redis transport redelivers a message not acknowledged within `visibility_timeout` (default one hour); ETAs beyond it already cause duplicate deliveries today, and the inventory records any.
7. Baseline metrics per task over at least one full weekly cycle: enqueue rate, success, failure and retry rates, runtime percentiles, queue depth and oldest-message age.

Gate 0: every unknown in section 2 has an answer or a named owner, and the real lockfile is in version control. The interpreter is declared where it takes effect (`requires-python`, the image base tag, the CI matrix), and `python==3.9` is removed from `requirements.txt`.

## 5. Phase 1: dependency bridge on Python 3.9

Change: Celery 5.2.0 to the latest 5.6.x, kombu to the latest 5.6.x, redis-py to 6.4.x (inside kombu 5.6's `<6.5` pin), billiard as Celery 5.6 requires. Nothing else.

Compatibility checks:

1. Resolve the lock for both interpreters: `python3.9 -m pip install --dry-run -r requirements.lock` and `python3.12 -m pip install --dry-run -r requirements.lock` must both succeed with identical versions, so Phase 2 changes nothing but the interpreter.
2. Read the Celery changelog for 5.3 to 5.6 and kombu for the same range; list every entry marked breaking or deprecated that touches a setting or API from the Phase 0 inventory, and resolve each.
3. Run the full test suite on 3.9 with the new lock.
4. Mixed-fleet test in staging, both directions: a 5.2.0 producer to a 5.6 worker and a 5.6 producer to a 5.2.0 worker, covering a plain task, an ETA task, a retry, a canvas used in production and a result read. This proves that rollback mid-rollout loses nothing.

Cutover: rolling deploy, workers first, then producers. Workers stop with SIGTERM (warm shutdown) and are never killed with SIGKILL, so active tasks finish and unstarted messages return to the queue.

Acceptance: per task, success and failure rates and runtime within the tolerance set from the Phase 0 baseline for 24 hours; queue depth and oldest-message age back to baseline; no new error types in worker logs.

Rollback: redeploy the previous image, workers last. Valid at any time, because the mixed-fleet test showed both versions read each other's messages.

## 6. Phase 2: Python 3.9 to 3.12

Change: the interpreter and base image only, with the Phase 1 lock.

Compatibility checks:

1. Wheels exist for every pinned package: `pip download --only-binary=:all: --python-version 3.12 --implementation cp --abi cp312 --platform <target-platform> -d <tmp> -r requirements.lock`. A package with no cp312 wheel needs a newer pin or a source build in the image.
2. Standard-library removals between 3.10 and 3.12, in the code and in vendored code: `rg -n "^\s*(import|from) (imp|distutils|asyncore|asynchat|smtpd)\b|assert(Not)?Equals\(|assertRegexpMatches|assertRaisesRegexp|assertDictContainsSubset|failUnless|SafeConfigParser|\.readfp\(|ssl\.wrap_socket|match_hostname|asyncio\.coroutine|getargspec|collections\.(Mapping|MutableMapping|Sequence|Iterable|Callable)\b" <repo>`. Also: asyncio APIs no longer take a `loop` argument (3.10); `venv` no longer installs `setuptools` (3.12), so anything importing `pkg_resources` or `setuptools` at runtime must declare it.
3. Deprecations that become errors later: run the suite on 3.9 and on 3.12 with `-W default::DeprecationWarning`, and fix or record each warning raised from the service's own code (for example `datetime.utcnow()`, deprecated in 3.12).
4. The full test suite on 3.12 in CI, kept alongside 3.9 until Phase 2 is accepted.
5. Mixed-interpreter test in staging, both directions (3.9 producer to 3.12 worker and back), with the production serializer. If the serializer is pickle, this test is mandatory and switching to JSON first is recommended.
6. Load test of the heaviest task on 3.12 against its Phase 0 runtime percentiles.

Cutover and acceptance: as in Phase 1 (rolling, warm shutdown, 24 hours within tolerance).

Rollback: redeploy the 3.9 image with the same lock. Valid until Phase 3 adds a dependency that requires `>=3.10`.

## 7. Phase 3: replace Celery with the new queue

Pattern: strangler by task type. Both systems run side by side; each task type moves when its gates pass; each side drains only its own messages. No message is translated between the two formats.

### 7.1 Expand (no behaviour change)

1. Resolver check: one lock containing Celery (5.6, or 5.7 if D1 needs `redis>=8`) and the new queue resolves on 3.12 (`pip install --dry-run`). For example arq cannot coexist with Celery 5.7, and taskiq-redis cannot coexist with Celery 5.6 (section 3).
2. Redis isolation: the new queue uses its own logical database or key prefix on the same server; nothing in either system runs `FLUSHDB`, `FLUSHALL` or a wildcard delete. Memory headroom covers both systems' peak backlog, and `maxmemory-policy` is `noeviction`.
3. Routing seam: replace each task's Celery decorator with one migration decorator that registers the same function body in both systems and exposes the existing `.delay()` and `.apply_async()` call styles. At enqueue time it reads a per-task route (`celery` or `new`) from the project's existing flag or configuration mechanism and maps the options in use (`countdown`, `eta`, `queue`, `expires`) to the new queue. Call sites do not change. Tasks used inside canvases, and messages sent by name (`send_task`, beat), bypass this seam and are handled in 7.3 and 7.4. The seam exists only for the migration and is removed in Phase 4.
4. Ledger instrumentation, on both systems: producers log `{message_id, task, backend, enqueued_at}`; workers log `{message_id, task, backend, outcome, attempt, finished_at}` with outcome `succeeded`, `failed_final`, `retrying` or `dead_lettered`. This is the source for every reconciliation in section 8.
5. Idempotency: each non-idempotent task gets an idempotency key checked at execution, so a redelivery in either system, or a message present in both during a rollback, has no second effect.
6. New-queue workers for every queue deploy idle (all routes still `celery`), with dashboards and alerts at parity with what Celery has: queue depth, oldest-message age, failure and retry rates, dead-letter size, worker liveness.

Deploy 7.1 with every route set to `celery`. Accept it when 24 hours of metrics match the Phase 2 baseline and the ledger reconciles (R1) on the Celery side alone.

### 7.2 Cutover of one task type T (exact sequence)

Order: idempotent, low-volume, no-ETA tasks first; tasks with ETAs, long retries, results read by id or canvases last.

Preconditions: T's idempotency is verified; T's options all have a mapping in the seam; the new workers for T's queue are healthy.

1. Preview: the flag tool's dry run shows exactly one change, `route[T]: celery -> new`.
2. Record `T0` and T's in-flight count on Celery from the ledger (enqueued minus finished).
3. Apply the change.
4. Verify within one flag-refresh interval: every T enqueue in the ledger after `T0 + refresh` has `backend=new`; new workers record outcomes for T.
5. Monitor T on the new side against its baseline for the declared window (proposed: one full daily cycle).
6. Drain T on Celery: the ledger's Celery in-flight count for T reaches zero, including ETA and retrying messages. The drain deadline is `T0 + max(furthest ETA for T, T's retry horizon, T's longest runtime)` from Phase 0; reaching it with messages still pending is an incident, not a timeout to wait past.
7. T is done when R1 and R3 pass for the window, and the Celery side has taken no T enqueue since `T0 + refresh`.

Rollback for T, valid until Phase 4: set `route[T]` back to `celery` (preview first). New-queue workers for T keep running until the new side's in-flight count for T is zero, delayed messages included. Rollback time is one flag-refresh interval; no message moves between systems.

### 7.3 Canvases, results and delayed messages

- Canvases (chains, groups, chords) move as whole units: the producing code path is rewritten to the new queue's workflow primitive behind its own route flag, cut over and rolled back like 7.2.
- Results: callers that read a result by id must know which system holds it. The seam returns an id tagged with its backend, or records the backend with the stored id. Celery's result keys stay readable until `result_expires` (Celery default one day) has passed after the last Celery task of that type finished.
- Delayed messages already in Celery are waited out, not moved: Celery workers keep consuming until the drain deadline in 7.2. Revoking them in Celery and re-enqueuing them in the new queue is avoided, because Celery keeps revokes in worker memory unless workers run with a state database.

### 7.4 Periodic schedule (exact cutover)

Invariant: exactly one scheduler fires each schedule entry, and each expected slot runs exactly once.

1. Translate every beat entry to the new scheduler's format and generate both systems' fire times for the next 48 hours from the two definitions; they must be identical (R5 preview).
2. Choose a switch time `S` at which no entry fires within the largest scheduler jitter on either side of it. For entries that fire every minute, there is no such gap: they are made idempotent per slot (the slot time is the idempotency key), so a double fire has no effect.
3. At `S`: stop Celery beat and confirm the process has exited; start the new scheduler with its entries enabled; record `S` and the next fire time of each entry. With a database scheduler (for example `django-celery-beat`), entries can be disabled one at a time instead and each moved the same way.
4. Verify R5 for the first 24 hours: one run per expected slot, per entry.

Rollback: stop the new scheduler, confirm it has exited, start Celery beat. Slots that fell in the gap are found by R5 and run once by hand.

### 7.5 Messages published by name

Every producer found in Phase 0 step 4 that publishes Celery messages without going through this codebase must move to the new queue's client, or to an internal endpoint that enqueues through the seam, before its tasks cut over. Until it moves, Celery workers for those tasks stay up.

## 8. Data reconciliation

The data at stake in a task-queue migration is messages and their effects. All checks run per task type and per time window, from the ledger in 7.1 step 4, except where noted.

| Check               | Rule                                                                                                                                                                                                                     | Passes when                                                                               | Runs                                                         |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| R1 conservation     | for each system: enqueued = succeeded + failed_final + dead_lettered + in flight                                                                                                                                         | the difference is exactly zero for every window                                           | hourly from 7.1 until Phase 4                                |
| R2 drain            | on Celery: the ledger's in-flight count is zero, every queue's `LLEN`, `HLEN unacked` and `ZCARD unacked_index` read zero, and `inspect active`, `reserved` and `scheduled` are empty                                    | two reads at least one drain deadline apart both pass                                     | before each Celery worker group stops and before Phase 4     |
| R3 duplicates       | message ids, and idempotency keys for non-idempotent tasks, executed more than once across both systems                                                                                                                  | zero effects applied twice; redeliveries absorbed by idempotency are counted and reported | daily during Phase 3                                         |
| R4 business effects | each task type's domain output (rows written, emails sent, external calls made) per hour compared with the same hours in the baseline, plus each domain invariant the task maintains (for example one invoice per order) | inside the tolerance set from the baseline; each invariant holds                          | daily during Phase 3 and for one week after the last cutover |
| R5 schedule         | expected slots per entry from the schedule definition against runs recorded by both schedulers                                                                                                                           | exactly one run per slot                                                                  | the preview in 7.4 and 24 hours after `S`                    |
| R6 results          | result reads by id that return "unknown" or read from the wrong system                                                                                                                                                   | zero                                                                                      | daily while Celery result keys exist                         |

A failed check stops further cutovers. An individual message that is missing or duplicated is repaired by re-enqueuing it, or by reversing its effect, in the system that now owns its task type; every repair is logged with its message id.

## 9. Phase 4: contract (point of no return)

Preconditions: every task type, canvas and schedule entry is on the new queue; R2 has passed for every Celery queue; R1, R3, R4 and R6 have passed for one week after the last cutover; no client from Phase 0 step 4 still connects to Celery's Redis database; the last Celery result has passed `result_expires`.

Steps, each its own deploy:

1. Stop Celery workers and beat (warm shutdown); keep their image available.
2. Remove the routing seam and route flags, so tasks register only with the new queue; remove Celery, kombu and billiard from the lock and any Celery-only settings.
3. After a retention period the owner sets, export then delete Celery's Redis keys by pattern with `SCAN` (queues, `unacked`, `unacked_index`, `_kombu.binding.*`, `celery-task-meta-*`), never `FLUSHDB` on a shared database.

Until step 3, rollback is still possible: revert the code, redeploy the Celery image, restart workers. After step 3, Celery history is gone except for the export.

## 10. Rollback matrix

| Phase       | Trigger (examples)                                            | Action                                                          | Effect on messages                                                 | Valid until                        |
| ----------- | ------------------------------------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------------------ | ---------------------------------- |
| 1           | error or failure rate outside tolerance; mixed-fleet errors   | redeploy previous image, workers last                           | none; both versions read each other's messages (proved in staging) | Phase 2 starts                     |
| 2           | 3.12-only errors; runtime regression                          | redeploy 3.9 image with the same lock                           | none; proved by the mixed-interpreter test                         | Phase 3 adds a `>=3.10` dependency |
| 3, task T   | R1 or R3 fails for T; new-side failure rate outside tolerance | `route[T] = celery`; new workers drain T's remaining messages   | none moved; each side drains its own                               | Phase 4 step 1                     |
| 3, schedule | R5 fails                                                      | stop new scheduler, start Celery beat, run missed slots by hand | missed slots are found by R5                                       | Phase 4 step 1                     |
| 4           | regression found after contract                               | revert and redeploy Celery (steps 1 and 2 only)                 | Celery state intact until key deletion                             | Phase 4 step 3                     |

Rollback is a manual decision on a named trigger; the tolerances are set by the owner from the Phase 0 baseline.

## 11. Risks, highest first

1. Messages lost at drain: ETA and retrying messages outlive the Celery workers, a worker is killed instead of stopped, or Redis evicts queue keys. Mitigated by R2 with drain deadlines, warm shutdown only, and `noeviction`.
2. Side effects applied twice: redelivery after the visibility timeout, a message present in both systems during rollback, or both schedulers firing. Mitigated by idempotency keys, the exactly-one-scheduler step and R3.
3. Unknown producers publishing Celery messages directly. Mitigated by the Redis client inventory and 7.5; unmatched clients block Phase 4.
4. A dependency conflict during the dual run (section 3 shows two candidates that each conflict with one Celery line). Mitigated by the resolver check in 7.1 step 1, before D1 is final.
5. Celery features with no direct equivalent in the new queue (chords, rate limits, time limits, priorities). Found by scoring the Phase 0 inventory at D1; each gap is either rebuilt or deliberately dropped by the owner before its task type moves.
6. Python 3.12 removals in the code or in a dependency without a cp312 wheel. Mitigated by Phase 2 checks 1 and 2.
7. Python 3.12 is security-only and reaches end of life in 2028-10; decision D2.

## 12. Gates

| Gate  | Before                 | Passes when                                                                       |
| ----- | ---------------------- | --------------------------------------------------------------------------------- |
| G0    | Phase 1                | every unknown in section 2 answered or owned; the real lock is in version control |
| G1    | Phase 2                | Phase 1 accepted; the lock resolves identically on 3.9 and 3.12                   |
| G2    | Phase 3                | Phase 2 accepted; D1 decided; 7.1 deployed and accepted with all routes on Celery |
| G3(T) | each task-type cutover | 7.2 preconditions met; previous cutover's R1 and R3 passed                        |
| G4    | Phase 4                | section 9 preconditions met                                                       |

## 13. Not covered and not yet proved

- Everything specific to the codebase: only `requirements.txt` was available, so the task inventory, settings, producers and baselines are Phase 0 work, not findings.
- The mixed-version and mixed-interpreter compatibility of Celery messages is reasoned from both versions using Celery's message protocol 2; the staging tests in Phases 1 and 2 prove or disprove it.
- The candidates' feature sets were not checked against their documentation; only their PyPI metadata was.
- Durations are not estimated: the drain deadlines follow from the Phase 0 inventory, and the observation windows are proposals for the owner to set.
