# Billing retries: production launch plan

**Decision: NO-GO for live retries until the readiness checks pass.** Recover more failed invoices without collecting twice, charging an ineligible customer, or disrupting first attempts. This is a proposed runbook, not a record of deployment. The provider, current collection policy, traffic and service objectives are unverified. Approve the values below against them before rollout.

**Authority:** The Billing release lead records each decision. Billing on-call can stop retries immediately without approval. Reliability owns service health and alert delivery; Finance owns reconciliation and corrections; Support owns customer communication.

## Feature flag and payment boundaries

- **`billing_retries_v1`** is a server-side rollout flag owned by the Billing lead. Default, missing or stale configuration means **OFF**. Check it at scheduling and immediately before every provider submission, including replays. OFF preserves existing collection for unenrolled invoices and parks enrolled work for reconciliation. First attempts and payment confirmations stay active.
- Assign a stable bucket by billing account. At the first eligible failure, persist the invoice's cohort, policy version and sole retry owner. Expand cumulatively for new failures only. Keep earlier assignments fixed; exclude historical debt and prevent overlap with provider-managed or legacy retries. A global stop overrides every assignment.
- **Proposed policy:** at most three retries, at 1, 24 and 72 hours after the original failure, with bounded jitter and provider rate limits. Skip expired slots rather than catching up in a burst. After exhaustion, use the approved unpaid-invoice workflow once.
- Require a confirmed retryable decline on the provider's approved list, valid authorization, an active account and an open invoice with unchanged balance and currency. Recheck under the same invoice-level claim used for manual payments. Stop on payment, cancellation, revoked consent, hard decline or required customer action.
- Persist one logical attempt per invoice and retry number before sending. Reuse its provider idempotency key and identical parameters for safe redelivery within the provider's validity window. A timeout is **unknown**, not a decline: block further collection until provider lookup or verified payment events resolve it. Deduplicate late or repeated events, ledger entries and customer notices.

## Readiness before production

- [ ] **Billing + Finance:** approve eligible methods, decline codes, timing, total attempt limits across systems, customer notices and maximum daily exposure by currency. Prove exclusive ownership and enforce the caps before dispatch.
- [ ] **Engineering:** attach reviewed build, passing lint, type, unit, integration and end-to-end checks for both flag states; verify production config, webhook authentication, restricted flag access and backward-compatible schema and job formats.
- [ ] **Reliability:** load-test a peak billing batch plus provider throttling. Validate thresholds against the last 28 days, record the billing service objective and remaining error budget, and test-fire each alert to its actual recipient with a dashboard and rollback link.
- [ ] **Release lead:** record named responders, staffed change window, flag and worker controls, prior deployable artifact, tested restore steps and escalation contacts in the release ticket. Notify Finance and Support; prepare duplicate-charge and missed-payment responses. Defer during a billing or processor incident.

## Rollout stages

Percentages cover eligible external accounts, not individual requests. Times are minimums. Require the stage evidence and the decision gates below; never advance on time alone.

| Stage              | Minimum observation           | Evidence to advance                                                                                                                                                                                                                                    |
| ------------------ | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Staging            | One accelerated full cycle    | In the provider sandbox, prove recovery exactly once, exhaustion, hard decline, cancellation, simultaneous manual payment, worker crash after submission, delayed and duplicate events. Drill OFF with queued and in-flight work and time the restore. |
| Production, OFF    | 1 hour and one scheduler pass | Health check returns 200, existing billing works, flag reads OFF on every worker, and new retry submissions equal zero.                                                                                                                                |
| Internal allowlist | 24 hours                      | Use authorized house accounts only. Trace a recovery and a suppressed retry to the ledger and notices. Demonstrate the stop without touching customer accounts.                                                                                        |
| 5% canary          | 48 hours                      | Finance matches every canary submission to a provider outcome and ledger state. Compare 24-hour recovery with control.                                                                                                                                 |
| 25%                | 48 hours                      | Repeat the 24-hour comparison across a peak batch; check queue drain, provider limits and Support cases.                                                                                                                                               |
| 50%                | 7 days                        | Observe all retry slots and exhaustion. Require positive seven-day recovery lift with a 95% confidence interval entirely above zero, clustered by account, before giving up the control group.                                                         |
| 100%               | 7 days                        | Reconcile daily, review refunds, disputes and support volume, and compare seven-day results with the frozen prelaunch baseline. Close only after Finance and Reliability sign off.                                                                     |

For the first hour after every production change, Billing and Reliability watch live. Check health, error types, latency, flag reach and fresh logs; trace an authorized invoice through scheduling, provider result, ledger and notice as events arrive. Record time, version, exposure, counts, dashboard snapshot, decision and approver at each gate.

## Monitoring and alerts

**Are more invoices paid?** At each horizon, divide distinct eligible invoices paid in full by that age by **all** eligible invoices old enough to observe, including those never retried. Count from first failure, not last attempt. Compare newly enrolled accounts with concurrent unexposed accounts under existing policy, matched by provider, method and billing period. Freeze a weekday-matched 28-day prelaunch reference for 100%. Report recovered value net of refunds and fees by currency, separately from invoice counts.

**Is collection safe and timely?** Split the dashboard by cohort, provider, attempt and outcome. Chart first-attempt success, technical errors, provider p50/p95/p99 latency, throttling, scheduled versus executed jobs, oldest overdue job, dead letters, unknown outcomes, exhausted invoices and duplicate suppressions. Correlate restricted logs and traces with opaque invoice and attempt references; exclude payment details, secrets and personal data.

| Signal                                                                              | HOLD: notify Billing in the launch channel and open a ticket      | STOP: page Billing and Reliability; start rollback                                                                                         |
| ----------------------------------------------------------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Payment integrity                                                                   | Any unresolved provider outcome: isolate that invoice immediately | One suspected duplicate collection, unauthorized or out-of-policy submission, confirmed ledger mismatch, or outcome unknown for 15 minutes |
| Technical errors: timeouts or service failures / provider calls, excluding declines | Above 1% for 5 minutes                                            | Above 2% for 5 minutes                                                                                                                     |
| Provider p95 latency vs. matched prelaunch level                                    | More than 20% higher for 10 minutes                               | More than 50% higher for 5 minutes                                                                                                         |
| Oldest overdue retry or missing safety telemetry heartbeat                          | Over 5 minutes                                                    | Over 15 minutes, or immediately if dispatch safety cannot be established                                                                   |
| Recovery difference vs. reference at the stage horizon                              | Below zero by less than 5 percentage points                       | Down at least 5 percentage points                                                                                                          |
| Retry-related Support reports                                                       | 2 distinct accounts in 1 hour                                     | 5 distinct accounts in 1 hour; suspected duplicates use the immediate integrity rule                                                       |

Evaluate operational alerts every minute, recovery daily and at each gate. Require 100 calls for rate and latency comparisons; at lower volume inspect individual failures and hold promotion until enough data accumulates. For recovery require at least 200 mature invoices per group per stage; this is a floor, not proof of lift. Integrity alerts have **no sample minimum**. On alert, compare affected and control traffic, then trace the oldest affected attempt against provider records. Escalate unacknowledged pages to the incident lead after 5 minutes.

## Go / no-go

- **STOP overrides all other signals.** Roll back on any STOP, exposure cap breach, security incident affecting payments or exhausted billing error budget. Before activation, any such condition means NO-GO.
- **HOLD** if evidence is missing, a warning is open, budget burn exceeds the sustainable rate over the last hour, or at most 20% of the budget remains. Freeze expansion; isolate affected work. Resolve the cause and repeat the affected observation window. For low sample size alone, extend the window.
- **GO one stage** only when all applicable checks pass, the budget is above 20%, no alerts remain, and the Billing lead and Reliability record approval. Apply customer sample gates from 5% onward. A flat or inconclusive seven-day lift at 50% means HOLD, not full release.

## Rollback and recovery

1. **Stop dispatch.** Billing on-call sets the flag OFF globally and records the cutoff and last submitted attempt. Target: all workers acknowledge OFF within 60 seconds. If any worker fails to acknowledge, pause the dedicated retry consumers and scheduler at the infrastructure layer. Keep first payments, webhooks and reconciliation running.
2. **Contain and communicate.** Quarantine queued and delayed jobs, including dead letters. Preserve attempts and keys. Announce scope, cutoff and next update in the incident channel; brief Finance and Support immediately, then every 30 minutes until contained.
3. **Restore service.** If OFF does not restore normal billing, Reliability redeploys the last tested compatible artifact with retries disabled (target: 5 minutes). Retain additive schema and payment history. Use a reviewed forward repair for incompatible data; never restore an old ledger over live payments.
4. **Reconcile money.** OFF cannot undo a submitted charge. Finance matches every affected attempt, including in-flight requests, against provider, ledger and invoice by reference, amount and currency. Keep uncertain invoices blocked. Use approved corrections or refunds for confirmed duplicates; Support contacts affected customers. Release a parked invoice to one collection owner only after reconciliation and a fresh eligibility check.
5. **Verify and restart.** Confirm zero new retry submissions after stop acknowledgment across two scheduler passes, normal first payments, fresh confirmations and healthy metrics for 30 minutes. Close the incident only after Finance accounts for every attempt. Require a tested fix, repeat the staging drill and restart at internal exposure with fresh approval. Never bulk-replay parked jobs.

**Flag retirement:** Set an expiry review at creation. Within 14 days of reaching 100%, the Billing lead removes percentage targeting and the obsolete path once prior cohorts are settled and an independent dispatch stop is tested. If blocked, document the owner, reason and next review date; expiry must never enable charges.
