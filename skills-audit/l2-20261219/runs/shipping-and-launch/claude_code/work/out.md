# Production Launch Plan: Billing Retries

Status: draft for review. Launch owner: `<name>`. Target start: `<date>`.

## 1. Scope and assumptions

**What ships.** When a recurring charge fails, the system schedules and runs automatic retries under a retry policy,
instead of today's behavior (`<current behavior, e.g. invoice goes past_due and the customer is emailed>`).

**What this plan does not know.** It was written without access to the code, the payment processor account or the
metrics. Every value in `<angle brackets>` must be filled from the real system before the first go/no-go meeting
(§7); section 10 lists them. The plan rests on these assumptions; if one is false, the section named after it must be
redone:

- **A1.** Charges go through a processor that accepts idempotency keys (§3, §8).
- **A2.** Retries run in a background worker from a schedule, never inline in a user request (§4, §8).
- **A3.** A feature-flag service with sticky per-account targeting exists (§4, §5).
- **A4.** One retry schedule spans `<N>` days (for example attempts on days 1, 3, 5 and 7). Stage durations in §5
  depend on it.

## 2. Roles

| Role              | Who      | Responsibility                                       |
| ----------------- | -------- | ---------------------------------------------------- |
| Launch owner      | `<name>` | Runs each stage, calls advance / hold / roll back    |
| Billing on-call   | `<name>` | Receives pages, executes the rollback in §8          |
| Finance / rev-ops | `<name>` | Daily reconciliation, signs off refunds and go/no-go |
| Support lead      | `<name>` | Ticket tagging, macros, customer messages            |
| Flag owner        | `<name>` | Flag targeting, expiry and cleanup (§9)              |

## 3. Pre-launch gates

All must be checked, with an evidence link, before Stage 0.

**Money-movement correctness**

- [ ] Each attempt uses a deterministic idempotency key derived from (invoice id, attempt number). A test runs the
      same attempt from two workers at once and gets exactly one charge.
- [ ] The retry job holds a per-invoice lock. A test where the customer pays manually while a retry is in flight ends
      with one charge.
- [ ] Hard declines are never retried: stolen or lost card, closed account, and any processor or network code that
      means "do not retry". Each decline class is exercised in staging with the processor's test cards.
- [ ] Attempt caps per invoice and per card per time window are enforced in code and match the card networks' current
      retry rules as confirmed with the processor (`<link to confirmation>`). Do not rely on remembered numbers; these
      rules change and over-retrying carries network fees.
- [ ] Retries stop when the invoice is paid, voided, refunded or disputed, or the subscription is cancelled. A new
      payment method follows `<policy>`.
- [ ] No card data (PAN, CVC) appears in logs, events or the shadow decision log.

**Release mechanics**

- [ ] CI runs the billing test suite with the flag in each of its three values (§4).
- [ ] The worker re-reads the flag immediately before each processor call, not only when scheduling.
- [ ] Migrations are expand-only. The previous release has been run against the migrated staging database.
- [ ] Rollback drill done in staging: flag set to `off` while a retry is pending; the retry does not fire (§8).
- [ ] Dashboards built and every paging alert in §6 test-fired to the billing on-call.
- [ ] Baselines recorded (§6) from the last 30 days.
- [ ] Billing service error budget above 20%.

**People and customers**

- [ ] Dunning emails and receipts reviewed; their wording matches the actual retry schedule.
- [ ] Support has the macros, the ticket tag `billing-retries` and this plan.
- [ ] Finance's daily reconciliation report includes retry attempts.
- [ ] Standard release checks: tests green, code reviewed, dependency audit clean, error reporting live.

## 4. Feature flag

**Name:** `billing_retries`. One flag with three values rather than a shadow flag nested inside a launch flag:

| Value    | Behavior                                                                                       |
| -------- | ---------------------------------------------------------------------------------------------- |
| `off`    | Today's behavior. No retry is scheduled, and the worker skips any retry already scheduled.     |
| `shadow` | The policy runs and logs what it would do (attempt, time, decline class). No charge, no email. |
| `live`   | Retries execute.                                                                               |

**Targeting.** By account id with sticky hashing, so an invoice's whole retry sequence stays in one value and raising
the percentage keeps earlier accounts in. Exposure counts accounts whose charge fails after the stage starts.
Excluded until 100%: `<currencies, regions or processors not covered>`, manually invoiced enterprise accounts, and
accounts with an open dispute.

**Mid-sequence fallback.** When an account moves from `live` to `off`, its unfinished invoices fall back to today's
past-due path. Today's path is the known-safe behavior; this must be implemented and covered by a test (§3).

**Lifecycle.** Owner `<name>`; expiry two weeks after Stage 6 ends (§9); the cleanup ticket `<id>` exists before
Stage 0.

## 5. Rollout stages

A retry's outcome arrives days after the failed charge, so each stage has two kinds of signal:

- **Safety signals** (duplicate charges, retried hard declines, errors) show within hours. Every advance depends on
  them.
- **The outcome signal** (recovery rate) shows only after the first cohort finishes its schedule. The step to 100%
  depends on it.

| Stage      | Flag     | Exposure                     | Minimum duration                               | Exit check                                                                                          |
| ---------- | -------- | ---------------------------- | ---------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| 0 Deploy   | `off`    | 0                            | 24 h                                           | Health check 200, no new error types, worker idle                                                   |
| 1 Shadow   | `shadow` | 100% of eligible accounts    | One full schedule (`<N>` days)                 | Log shows 0 hard-decline retries, 0 over-cap attempts; predicted peak volume under processor limits |
| 2 Internal | `live`   | Employee / internal accounts | 48 h                                           | Each attempt matches the shadow prediction; emails and receipts correct; reconciliation clean       |
| 3 Canary   | `live`   | 1%                           | 72 h and at least `<M>` attempts               | All green in §7                                                                                     |
| 4          | `live`   | 10%                          | 72 h                                           | All green in §7                                                                                     |
| 5          | `live`   | 50%                          | Until the Stage 3 cohort finishes its schedule | All green, and canary recovery rate meets §7                                                        |
| 6 Full     | `live`   | 100%                         | 1 week, then one full schedule                 | All green; then §9                                                                                  |

**Why the canary is 1%, not 5%.** A defect here charges real customers real money, so the first exposure is kept
small and held until enough attempts have run to be meaningful.

**Choosing `<M>`.** With zero duplicate charges in _n_ attempts, the 95% upper bound on the true duplicate rate is
about 3/_n_ (rule of three). _M_ = 3,000 bounds it at 0.1%; _M_ = 300 only at 1%. Set _M_ to the rate the business
accepts and stretch Stage 3 until it is reached.

**Calendar.** Stage changes happen Tuesday to Thursday in business hours, with billing on-call watching for the first
two hours. No stage change within `<2>` days of the main renewal date (`<e.g. the 1st of the month>`), when failed
charges peak. No advance while the error budget is at or below 20%.

## 6. Monitoring and alerts

**Compare against the control group, not last month.** Accounts with the flag `off` in the same period are the
control. Decline rates move with the calendar, so a month-old baseline misleads. The dashboard shows `live` and `off`
cohorts side by side.

**Baselines** (from control, last 30 days): billing API error rate `<b1>`, processor p95 latency `<b2>`, recovery rate
of failed invoices `<b3>`, billing tickets per 1,000 affected accounts `<b4>`, dispute + refund rate `<b5>`.

**Metrics**

- _Safety:_ duplicate successful charges per invoice; attempts on hard-decline codes; attempts beyond caps; attempts
  on paid, voided, refunded or disputed invoices; daily ledger-versus-processor reconciliation mismatches.
- _Health:_ retry worker error rate; lag between scheduled and executed time (p95); queue depth and dead-letter count;
  processor API errors, rate-limit (429) responses and p95 latency; billing service error-budget burn rate.
- _Outcome:_ recovery rate (share of failed invoices paid by the end of the schedule); authorization rate per attempt
  number; involuntary churn; billing tickets per 1,000 affected accounts; refund, dispute and chargeback rate; dunning
  email bounce and complaint rate.

**Alerts** (all route to billing on-call)

| Alert                     | Condition                                       | Severity            | Action                     |
| ------------------------- | ----------------------------------------------- | ------------------- | -------------------------- |
| Duplicate charge          | ≥ 1                                             | Page                | Roll back now (§8)         |
| Hard-decline code retried | ≥ 1                                             | Page                | Roll back now              |
| Attempt over cap          | ≥ 1                                             | Page                | Roll back now              |
| Retry on a closed invoice | ≥ 1 (paid, voided, refunded, disputed)          | Page                | Roll back now              |
| Reconciliation mismatch   | Any new mismatch attributable to retries        | Page (business hrs) | Hold; finance investigates |
| Worker error rate         | > 2× control for 15 min                         | Page                | Hold; roll back if 30 min  |
| Processor rate limiting   | 429 on > `<y>`% of retry calls for 10 min       | Page                | Hold; reduce worker rate   |
| Error-budget burn         | Burn rate > 14.4× over 1 h (and over 5 min)     | Page                | Hold                       |
| Worker lag                | p95 lag > `<x>` min for 30 min                  | Ticket              | Investigate                |
| Support tickets           | > 2× control per 1,000 affected accounts, daily | Ticket              | Hold                       |
| Disputes and refunds      | `live` cohort above control by > `<z>`, weekly  | Ticket              | Hold                       |

The 14.4× burn rate is the common multi-window fast-burn alert: at that pace one hour uses 2% of a 30-day budget.

## 7. Go/no-go criteria

**Per-stage thresholds.** Each stage advances only when every row is green.

| Metric                                                             | Advance (green)        | Hold (yellow)                                 | Roll back (red)       |
| ------------------------------------------------------------------ | ---------------------- | --------------------------------------------- | --------------------- |
| Duplicates, hard-decline retries, over-cap, closed-invoice retries | 0                      | none (no yellow band)                         | ≥ 1                   |
| Reconciliation mismatches from retries                             | 0                      | Explained and corrected within 1 business day | Unexplained           |
| Worker and billing API error rate                                  | Within 10% of control  | 10–100% above control                         | > 2× control          |
| Processor p95 latency                                              | Within 20% of control  | 20–50% above                                  | > 50% above           |
| Billing tickets per 1,000 affected accounts                        | Within 20% of control  | 20–100% above                                 | > 2× control          |
| Disputes + refunds                                                 | At or below control    | Up to `<z>` above control                     | More than `<z>` above |
| Recovery rate (judged from Stage 5)                                | ≥ control + `<uplift>` | Between control and target                    | Below control         |
| Error budget remaining                                             | > 20%                  | 0–20% (no advance)                            | Exhausted             |

A yellow row means: stay at the current percentage and the launch owner investigates within one business day. Yellow
for three days running means going back one stage.

**Go/no-go meetings** before Stage 3 and before Stage 6. Attendees: launch owner, billing engineering lead, finance,
support lead. **Go** requires all of the following:

- Every §3 gate checked, with evidence links.
- Exit checks of all previous stages passed, with links to the dashboards or queries.
- Rollback drill passed in staging, and at Stage 2 in production (an internal account's pending retry did not fire
  after the flag went `off`).
- Billing on-call staffed for the stage window; no renewal peak inside it; error budget above 20%.

A "no" from finance or from billing on-call is a no-go on its own.

## 8. Rollback plan

**Triggers:** any red in §7; any page-level safety alert in §6; any data-integrity problem; card data found in logs.

**Steps**

1. Set `billing_retries` to `off` for all accounts (target: under 1 minute). Delete nothing.
2. Verify no processor calls for retries start after the change time _T_: query `<retry attempts table/log>` for
   attempts after _T_. Only calls already in flight may complete, within the worker timeout `<t>`.
3. Check that unfinished invoices have fallen back to the past-due path (§4) and count them.
4. Contain harm: finance runs reconciliation for the exposure window. Each duplicate or wrongful charge is refunded
   through `<refund runbook>`, finance signs off the totals, and support emails the affected customers.
5. If the flag does not stop retries (flag service down, or the worker ignores it): pause the retry queue or scale
   the worker to zero (`<command>`), then redeploy the previous release (`<deploy command>`).
6. Database: migrations are expand-only, so no schema rollback is needed and the previous release ignores the new
   tables or columns. Retry attempt records are kept for audit and reconciliation, never deleted. The contract
   migration that drops anything old waits until §9.
7. Communicate: incident channel at step 1, status update after step 2, customer message after step 4.
8. Write a postmortem before trying again. The relaunch restarts at the stage before the one that failed.

**Time to roll back**

| Path                       | Target                             |
| -------------------------- | ---------------------------------- |
| Flag to `off`              | < 1 minute                         |
| Pause queue / scale worker | < 2 minutes                        |
| Redeploy previous release  | < 5 minutes                        |
| Refund wrongful charges    | Within `<SLA>`, tracked by finance |

## 9. After full rollout

Two weeks after Stage 6 ends: remove the flag and its `off` and `shadow` code paths, run the contract migration, keep
the attempt records, and close cleanup ticket `<id>`. The flag owner confirms in the ticket that CI covers only the
remaining path.

## 10. Open items to fill before the first go/no-go

| Item                                                   | Section | Owner           |
| ------------------------------------------------------ | ------- | --------------- |
| Current failed-charge behavior                         | 1       | Billing eng     |
| Retry schedule length `<N>` and attempt caps           | 1, 3    | Billing eng     |
| Processor confirmation of network retry rules          | 3       | Billing eng     |
| Excluded currencies, regions, processors               | 4       | Launch owner    |
| Minimum canary attempts `<M>`                          | 5       | Launch owner    |
| Main renewal date                                      | 5       | Finance         |
| Baselines `<b1>`–`<b5>`                                | 6       | Launch owner    |
| Alert values `<x>`, `<y>`, `<z>` and target `<uplift>` | 6, 7    | Launch owner    |
| Retry attempts query, queue pause and deploy commands  | 8       | Billing on-call |
| Refund runbook and refund `<SLA>`                      | 8       | Finance         |
| Names for every role and the cleanup ticket            | 2, 4, 9 | Launch owner    |
