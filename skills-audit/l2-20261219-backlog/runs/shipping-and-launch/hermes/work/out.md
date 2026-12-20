# Launch Plan — Billing Retries

Status: draft for review · Date: 2026-12-19 · Owner: billing team

Billing retries automatically re-attempt a failed subscription charge on a fixed schedule instead of
leaving the invoice to fail silently. The risk is asymmetric: a missed retry costs one renewal, a
duplicate or wrong charge costs money, trust and a reconciliation. The plan therefore ships behind a
kill switch, starts with a narrow cohort, treats any duplicate charge as an automatic rollback, and
only advances on measured gates.

## 1. What ships

- **New retry scheduler** (`billing-retry-scheduler`): reads invoices in `payment_failed`, computes the
  next attempt from the schedule, and enqueues one job per attempt.
- **Retry worker**: calls the payment gateway for one due attempt and writes the outcome to the ledger.
- **Dunning emails** driven by the retry schedule (existing templates, new triggers).
- **No schema change that breaks old readers.** New tables are additive: `retry_plan`, `retry_attempt`.
  The legacy one-shot charge path is untouched and remains the path taken when the flag is off.

Retry schedule (defaults, config not code): attempts at D+1, D+3, D+5, D+7 after the first failure,
maximum 4 attempts. Stop early when the invoice is paid, disputed, written off, the account is frozen,
the card is on a hard-decline list, or the customer has replaced the payment method (one immediate
retry on replacement, then stop).

Idempotency: every attempt has a deterministic key `${invoice_id}:${attempt_number}` passed to the
gateway, and the ledger enforces a unique constraint on the same pair. A retried worker job or a
replayed gateway webhook therefore cannot produce a second charge.

## 2. Feature flag

| Property | Value |
| --- | --- |
| Flag name | `billing.retry.v2` |
| Default | off |
| Evaluated at | scheduler, before enqueueing (a disabled flag stops new attempts, not an in-flight charge) |
| Bucketing | deterministic hash of `invoice_id`, so the same invoice always sees the same value |
| Overrides | `allowlist` of account ids (internal accounts + design partners), `denylist` always wins |
| Kill switch | flag off; plus a config-file kill switch read every 30 s if the flag service is unavailable |
| Owner | billing team (`#billing-oncall`) |
| Expiry | remove flag and legacy path within 2 weeks of 100% (target 2027-01-16) |

Fail-safe: if the flag service times out, the scheduler reads last-known value for 5 minutes, then
treats the flag as off. Flag evaluation never blocks the legacy path.

The flag has four states used by the rollout: `off`, `allowlist`, `percent`, `on`. Per-stage percent is
set by config, no deploy required.

## 3. Rollout stages

All stage changes happen Monday–Wednesday, 10:00–15:00 local, with no other billing deploys in the
same window. No stage is opened on a Friday or the day before a holiday.

| Stage | Who sees retries | Dwell | Exit gate |
| --- | --- | --- | --- |
| 0. Deploy dark | nobody (flag off) | 24 h | Health checks green, no new error types, flag reads `off` in prod |
| 1. Staging soak | staging fixtures incl. expired card, 3DS, hard decline, webhook replay | 3 days | All scenarios pass; duplicate-charge test (replayed job) produces 1 charge |
| 2. Internal accounts | `allowlist`: internal billing accounts | 3 days | Every attempt visible in ledger; reconciliation report is empty |
| 3. Design partners | `allowlist` + 10 hand-picked accounts, opted in | 5 days | Success rate ≥ legacy control, zero duplicate charges, no support tickets |
| 4. Canary 1% | 1% of eligible invoices (hash bucket) | 24 h | All metrics within advance thresholds (§5) |
| 5. 5% | 5% | 48 h | same |
| 6. 25% | 25% | 48 h | same |
| 7. 50% | 50% | 72 h | same |
| 8. 100% | all eligible invoices | 7 days observation | full success criteria met, then remove flag |

"Eligible" excludes: invoices > $2,000 (manual handling), accounts with negotiated billing terms,
disputed invoices, and invoices already in the legacy retry path. Exclusions are a config allowlist,
not code branches, and are reported per stage.

Control group: during stages 4–7 keep a 5% holdout (flag off) so retry success rate and involuntary
churn can be compared canary vs. holdout, not just against last week.

## 4. Monitoring

Dashboards (Grafana, folder `billing/retries`):

- **Attempts**: `billing.retry.attempts_total{outcome=success|soft_decline|hard_decline|error}`
- **Retry recovery rate**: successes / attempts, overall and by attempt number (D+1 … D+7)
- **Duplicate charges**: `billing.retry.duplicate_charges_total` — gateway-confirmed charges with
  more than one ledger attempt for the same invoice. Expected value 0.
- **Ledger reconciliation mismatch**: `billing.ledger.mismatch_total` — gateway charge without a
  ledger row, or ledger row `succeeded` without a gateway charge, computed hourly.
- **Scheduler lag**: p95 and max of `now − scheduled_at` for due attempts.
- **Queue depth and oldest message age** for `billing.retry.jobs`.
- **Gateway health**: error rate, p95 latency, rate-limit (429) count per gateway.
- **Worker health**: `billing.retry.worker_errors_total`, retry-of-job count, crashes.
- **Downstream**: invoice service p95 latency, webhook processing lag, DB connection pool saturation.
- **Business**: involuntary churn (subscriptions cancelled for non-payment) per cohort, dunning email
  open/click and unsubscribe rate vs. baseline.
- **Structured log** per attempt: invoice_id, attempt_number, idempotency key, gateway, outcome,
  latency. Never log card data or gateway payloads.

Alerts:

| Severity | Condition | Action |
| --- | --- | --- |
| Pager (P1) | Any confirmed duplicate charge (`duplicate_charges_total > 0`) | On-call kills flag immediately, then investigates |
| Pager (P1) | Reconciliation mismatch > 0 for 15 min | On-call kills flag, checks ledger before re-enabling |
| Pager (P1) | Charge error rate > 2× baseline for 10 min | On-call kills flag |
| Pager (P1) | Any charge sent for an invoice in a non-retryable state (paid, disputed, frozen) | On-call kills flag |
| Page (P2) | Scheduler lag p95 > 15 min or queue oldest age > 30 min | On-call holds rollout; fix before advancing |
| Page (P2) | Gateway 429 rate > 5% for 10 min | On-call pauses stage; check rate-limit budget |
| Ticket (P3) | Retry recovery rate below holdout by > 5 pp for 24 h | Hold; product reviews before advancing |
| Ticket (P3) | Dunning unsubscribe rate > 1.5× baseline | Hold; comms to review copy/frequency |

Every alert links to the runbook and the kill-switch command.

## 5. Advance / hold / roll back thresholds

Measured against the holdout and the 7-day pre-launch baseline, per stage:

| Metric | Advance | Hold and investigate | Roll back (kill flag) |
| --- | --- | --- | --- |
| Duplicate charges | 0 | — | ≥ 1 (immediate) |
| Ledger mismatch | 0 | — | > 0 for 15 min |
| Charge error rate | ≤ 1.1× baseline | 1.1–2× baseline | > 2× baseline |
| Gateway p95 latency | ≤ 1.2× baseline | 1.2–1.5× baseline | > 1.5× baseline |
| Scheduler lag p95 | ≤ 5 min | 5–15 min | > 15 min |
| Retry recovery rate | ≥ holdout | 0–5 pp below holdout | > 5 pp below holdout and not recovering in 24 h |
| Involuntary churn | neutral or lower | increase of 1–2% | increase > 2% (unlikely from retries; indicates wrong charges) |
| Support tickets about charges | no new type | < 0.1% of affected invoices | > 0.1% or any "charged twice" report (treat as P1 until disproved) |
| Error budget (billing SLO) | > 20% remaining | 0–20%: no stage advance | exhausted: freeze rollout |

A hold lasts at most 24 h. If the cause is not found in 24 h, roll back to the previous stage.

## 6. Rollback

Order of preference, fastest first. On-call is authorized to do 1–3 alone, no approval needed.

1. **Kill flag** (`billing.retry.v2=off`): stops new enqueues within 30 s. In-flight attempts finish
   (typically < 10 s each). No deploy. Time to effect < 1 minute.
2. **Pause the worker queue** (`billing.retry.jobs` consumer paused): stops all outbound charges within
   seconds; scheduled jobs stay queued for replay. Use when the bug may be in the worker.
3. **Roll back the deployment** to the previous release: reverts scheduler and worker. The new tables
   are additive and stay; nothing reads them once the previous release is running. Time < 10 min.
4. **Disable dunning emails** (existing email flag): stops retry-triggered emails if the problem is
   customer communication rather than charging.

Data after a rollback:

- Ledger rows already written are kept; they are the record of what was charged.
- Run the reconciliation report across all invoices touched within the rollout window.
- Duplicate charges are refunded through the standard finance refund process (owner: finance ops);
  the service never auto-refunds. Target: identify within 1 h, refund within 1 business day, notify
  affected customers with a template from comms.
- Queued but unsent retry jobs are discarded, not replayed, after a rollback; the legacy path takes over.
- No destructive migration to undo.

Rollback drill: in staging, run the flag kill and the worker pause once before stage 2; record the
observed time to stop outbound charges.

## 7. Go / no-go criteria

**Before stage 0 (deploy dark):** all must be true, signed off by the named role.

- [ ] Unit, integration and e2e tests pass; the flag-off path has its own test and is unchanged
      (billing engineer)
- [ ] Idempotency test: replaying a worker job and replaying a gateway webhook each produce exactly
      one charge (billing engineer)
- [ ] Hard-decline, dispute, paid-invoice and frozen-account guards have tests (billing engineer)
- [ ] Staging soak scenarios from stage 1 pass (billing engineer)
- [ ] Dashboards and alerts from §4 load with data; each alert fires in a staging drill (SRE)
- [ ] Runbook written and reviewed: kill switch, reconciliation query, refund path, escalation (SRE)
- [ ] Flag `billing.retry.v2` created, default off, owner and expiry set (billing engineer)
- [ ] Rollback drill passed, time to stop charges recorded (SRE)
- [ ] Finance and support notified of the rollout calendar and the "charged twice" escalation path
      (billing lead)
- [ ] Error budget above 20% (billing lead reads SLO dashboard at sign-off)

**Before each stage advance (4–8):** the exit gate for the current stage in §3 is met, all alerts in
§4 are quiet during the dwell, and the on-call engineer and billing lead both sign off in the rollout
log. Any single "red" item is a no-go.

**Final go (100% → cleanup):** 7 days at 100% with no P1, reconciliation clean, retry recovery and
involuntary churn at or better than holdout, and the support ticket queue has no open retry-related
issues.

## 8. Who does what

| Role | Responsibility |
| --- | --- |
| Billing engineer on call | Executes stage changes after sign-off; watches dashboards for 1 h after each change |
| Billing lead | Go/no-go sign-off; owns flag expiry and cleanup |
| SRE on call | P1 alerts; authorized to kill flag without approval |
| Finance ops | Reconciliation review at each stage; refunds if duplicates occur |
| Support lead | "Charged twice" escalation path; day-1 response template |
| Comms | Dunning email copy; duplicate-charge customer notice |

Rollout log: one row per stage change (time, stage, who, metrics snapshot, decision). It is the
single record the post-launch review reads.

## 9. Open items for review

- Retry schedule and the 4-attempt cap need a final decision from product and finance (defaults
  above are a proposal; evidence needed from legacy recovery data).
- The $2,000 manual-handling threshold is a placeholder; finance to confirm.
- Gateway rate-limit headroom at peak (existing contract) is not yet measured; stage 4 cannot start
  until it is.
- Whether the "card replaced → one immediate retry" behavior belongs in this launch or phase 2.
