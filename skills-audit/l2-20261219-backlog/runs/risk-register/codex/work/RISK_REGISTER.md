# Risk Register: Mobile Payments

**Project stage:** Launch  
**Version:** 1.0 · **Status:** Active draft; not launch approval  
**Register owner:** Alex, launch manager _(assumed, confirm)_  
**Last reviewed:** 2026-12-19 (initial desk review only)  
**Next review:** 2026-12-20 or before enabling payments, whichever comes first _(assumed, confirm)_

**Launch decision:** Can customers pay once, see the correct outcome and recover their money if something goes wrong? Start with a limited rollout. Before enabling payments, verify that the team can stop new payments without losing track of payments already in progress.

Only the feature and launch stage are confirmed. The first names below are fictional labels for individual roles, not staff assignments. Scores, thresholds and actions are planning proposals, not measured rates, observed incidents or evidence that controls work. See [assumptions](#assumptions-to-confirm).

## 1. Scoring and review

**Score = likelihood (L) × impact (I)** before the proposed controls. Rate the chance of at least one occurrence across the launch window, not the failure rate of a single transaction. Use the highest credible impact on customers, funds, compliance or delivery.

| Rating | Likelihood                 | Impact                                                                                             |
| ------ | -------------------------- | -------------------------------------------------------------------------------------------------- |
| 5      | Almost certain: above 80%  | Critical: major loss, widespread incorrect charges, sensitive data exposure or a regulatory breach |
| 4      | Likely: 60% to 80%         | High: a customer segment cannot pay, material refunds are delayed or trust is damaged              |
| 3      | Possible: 40% to below 60% | Medium: recoverable disruption, extra operating costs or a delay of 1–4 weeks                      |
| 2      | Unlikely: 20% to below 40% | Low: isolated inconvenience or a delay of less than a week                                         |
| 1      | Rare: below 20%            | Negligible: easily absorbed, with no material customer impact                                      |

| Score | Red / amber / green (RAG) | Minimum response                                                                    |
| ----- | ------------------------- | ----------------------------------------------------------------------------------- |
| 20–25 | 🔴 Critical               | Escalate immediately to the launch sponsor and hold the affected rollout.           |
| 12–19 | 🔴 High                   | Require a mitigation owner and evidence before expansion; review weekly at minimum. |
| 8–11  | 🟡 Medium                 | Schedule mitigation and review every two weeks.                                     |
| 4–7   | 🟡 Low                    | Monitor the trigger and review monthly.                                             |
| 1–3   | 🟢 Negligible             | Record acceptance and reassess if circumstances change.                             |

During launch, review every open risk daily and before each rollout increase. Act on a trigger immediately, regardless of score. **A low likelihood never waives a mandatory approval or a payment integrity check.**

## 2. Risk register

**Status for every row:** Open; mitigation proposed, execution unverified. **First review for every row:** the next review listed above. The owner checks the trigger and leads the response. A capture is a charge against an authorization; two temporary authorization holds alone do not prove a duplicate charge.

| ID  | Risk and consequence                                                                                          | Likelihood (L) | Impact (I) | Score | RAG       | Owner                        | Mitigation before exposure                                                                                                                  | Trigger                                                                                                                               | Contingency when triggered                                                                                                    |
| --- | ------------------------------------------------------------------------------------------------------------- | -------------: | ---------: | ----: | --------- | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| R01 | **Payment integrity:** A retry after a lost response charges one order twice.                                 |              3 |          5 |    15 | 🔴 High   | Sam, payments lead           | Reuse one payment reference and idempotency key per operation. Test double taps and lost responses.                                         | Two distinct successful captures appear for one single-charge order.                                                                  | Stop new charges on that path. Reconcile both references, reverse the confirmed excess once and notify the customer.          |
| R02 | **Fraud:** A compromised account makes unauthorized purchases with a saved payment method.                    |              3 |          5 |    15 | 🔴 High   | Jo, fraud lead               | Require additional verification for risky device changes. Test spending limits and the review queue.                                        | One confirmed unauthorized purchase, or three linked fraud alerts within 15 minutes.                                                  | Restrict the affected accounts, hold eligible unfulfilled orders and start fraud case review with the processor.              |
| R03 | **Availability:** Peak demand overwhelms the processor, leaving customers unsure whether they paid.           |              3 |          4 |    12 | 🔴 High   | Lee, reliability lead        | Confirm processor capacity, load-test forecast peak traffic and rehearse a timeout with status lookup.                                      | In 5 minutes, timeouts and processor errors affect at least 2% of 100 or more submissions, or 3 consecutive attempts at lower volume. | Pause new attempts on the affected route, show pending status for unknown outcomes and reconcile before allowing retries.     |
| R04 | **Mobile checkout:** The app loses the order after bank authentication, stranding returning customers.        |              3 |          4 |    12 | 🔴 High   | Inez, mobile lead            | Test bank return links after app termination, network changes and cancellation on each supported mobile OS. Restore status from the server. | A supported build fails a return test, or three bank-approved orders on one build remain pending in the app for over 5 minutes.       | Disable the affected build's payment entry point. Recover order status from the server and send confirmed receipts.           |
| R05 | **Fulfillment:** Late or repeated processor notifications cause a paid order to be missed or fulfilled twice. |              3 |          4 |    12 | 🔴 High   | Dev, order systems lead      | Verify notifications, deduplicate events and enforce one fulfillment per order. Replay delayed and reordered events in tests.               | One duplicate fulfillment, or a confirmed capture has no fulfillment record after 10 minutes.                                         | Pause automated fulfillment for affected orders, compare processor and order records, then release only missing fulfillments. |
| R06 | **Privacy:** Payment details enter mobile crash reports or analytics, exposing customer data.                 |              2 |          5 |    10 | 🟡 Medium | Noor, security lead          | Allow only approved telemetry fields. Inspect release-build crash and analytics payloads with synthetic payment data.                       | One full card number, security code or payment secret appears in a diagnostic payload.                                                | Stop the affected data flow, restrict access to collected data and invoke the privacy incident procedure.                     |
| R07 | **Compliance:** A market goes live without required payment, privacy or processor approval.                   |              2 |          5 |    10 | 🟡 Medium | Kai, compliance lead         | Map each market and method to required approvals, evidence and expiry dates. Enable only approved combinations.                             | Any required approval is missing, expired or outside the release scope at the launch review.                                          | Keep that combination disabled. If already live, pause new payments there and escalate to compliance counsel.                 |
| R08 | **Pricing:** A currency conversion or rounding error charges a different amount from the confirmed total.     |              2 |          5 |    10 | 🟡 Medium | Sam, payments lead           | Bind the confirmed total and currency to the order. Test currency precision and discounts against processor records.                        | One captured amount or currency differs from the customer's confirmed order.                                                          | Suspend that currency, identify affected orders and correct verified overcharges. Do not automatically collect a shortfall.   |
| R09 | **Support:** A surge of payment inquiries delays help for customers reporting missing funds.                  |              3 |          3 |     9 | 🟡 Medium | Pat, support lead            | Staff the launch queue, rehearse payment lookups and provide scripts for pending charges and refunds.                                       | The oldest unanswered missing-funds case exceeds 15 minutes during launch coverage.                                                   | Assign reserve agents, prioritize funds at risk and give affected customers a time for the next update.                       |
| R10 | **Settlement:** A missing processor payout or ledger entry leaves funds unaccounted for.                      |              2 |          4 |     8 | 🟡 Medium | Ren, finance operations lead | Rehearse matching captures, fees and refunds to the processor report and bank deposit by currency and batch.                                | A payout misses its agreed cutoff or a completed batch has a nonzero unexplained variance.                                            | Hold the affected batch open, trace unmatched references and escalate discrepancies to the processor.                         |
| R11 | **Refunds:** A failed refund request leaves a customer waiting for money the app says was returned.           |              2 |          4 |     8 | 🟡 Medium | Val, refund operations lead  | Test full, partial, failed and reversed refunds. Track each reference beyond initial acceptance.                                            | The processor reports a failed or reversed refund, the app marks an unconfirmed refund complete, or a refund misses its deadline.     | Correct the status and notify the customer. Reconcile the original refund with the processor before any reissue.              |
| R12 | **Release control:** An installed app version keeps accepting new payments after rollout is paused.           |              2 |          4 |     8 | 🟡 Medium | Eli, release lead            | Rehearse a server-side stop across supported versions while completing pending payments and refunds.                                        | A new payment is accepted more than 60 seconds after the stop command in rehearsal or production.                                     | Block new payment creation at the gateway, preserve status and refund traffic, and verify the stop again.                     |
| R13 | **Schedule:** Store review delays one platform while launch messages promise access to everyone.              |              2 |          3 |     6 | 🟡 Low    | Alex, launch manager         | Submit both builds early and tie each campaign to verified store availability for its audience.                                             | A required build is still unavailable 24 hours before the planned announcement.                                                       | Defer that platform's announcement and limit launch messaging to eligible customers.                                          |

## 3. Risk heat map

Rows show likelihood; columns show impact. Each open risk appears once. A dash means no risk is assigned to that cell.

| L ↓ / I →        | 1 Negligible | 2 Low | 3 Medium | 4 High           | 5 Critical       |
| ---------------- | ------------ | ----- | -------- | ---------------- | ---------------- |
| 5 Almost certain | —            | —     | —        | —                | —                |
| 4 Likely         | —            | —     | —        | —                | —                |
| 3 Possible       | —            | —     | 🟡 R09   | 🔴 R03, R04, R05 | 🔴 R01, R02      |
| 2 Unlikely       | —            | —     | 🟡 R13   | 🟡 R10, R11, R12 | 🟡 R06, R07, R08 |
| 1 Rare           | —            | —     | —        | —                | —                |

## 4. Top risks and launch decisions

Ranked by score, then ID for ties. Each item names the evidence the launch manager should request, not a test that has already passed.

| Rank | Risk                      | Score | RAG     | Owner | Mitigation status and evidence needed                                     |
| ---: | ------------------------- | ----: | ------- | ----- | ------------------------------------------------------------------------- |
|    1 | R01 Duplicate charge      |    15 | 🔴 High | Sam   | Proposed — a lost-response retry produces exactly one capture.            |
|    2 | R02 Unauthorized purchase |    15 | 🔴 High | Jo    | Proposed — a flagged purchase requires verification or enters review.     |
|    3 | R03 Processor overload    |    12 | 🔴 High | Lee   | Proposed — peak-load results and a reconciled timeout sample.             |
|    4 | R04 Lost bank return      |    12 | 🔴 High | Inez  | Proposed — each supported build restores the correct order after restart. |
|    5 | R05 Incorrect fulfillment |    12 | 🔴 High | Dev   | Proposed — replayed events yield one fulfillment per paid order.          |

**Proposed decisions for the launch sponsor:**

- **Before first exposure:** Confirm individual owners, escalation coverage and the initial audience. Require the five checks above, clean telemetry (R06), applicable approvals (R07), correct totals (R08) and a successful stop drill (R12). Defer any scope that fails a check.
- **Before expansion:** Require a matched first settlement batch (R10), a verified refund journey (R11) and no unresolved triggers. If the batch is not due yet, keep the pilot at its current size.
- **On a trigger:** The owner starts the contingency and alerts the launch manager. Freeze expansion of the affected scope. Resume only after the owner documents recovery, reconciles affected transactions and obtains the launch manager's sign-off plus any required specialist approval.

## 5. Changes since last review

2026-12-19 · Version 1.0 establishes R01–R13 as the initial baseline. No earlier register or incident history was supplied. Record future changes by date, risk ID, previous and revised rating or status, reason and supporting evidence.

## 6. Closure and issue handling

Close a risk when the event is no longer possible, when the sponsor formally accepts a reassessed residual score of 1–3, or when the event has occurred and responsibility has transferred to a linked issue. Record the date, evidence and approver or issue owner. Archive closed rows with their IDs intact.

**Issue log:** The launch manager must identify the incident tracker before rollout. If a trigger indicates actual harm, open an issue immediately and link its reference here. Keep any continuing risk of recurrence open. A warning threshold alone is not proof of an incident.

## Assumptions to confirm

Scenario references: Stripe, _The Payment Intents API_ and _Receive Stripe events in your webhook endpoint_ (R01, R05); Adyen, _Refund_ (R11). These are examples, not confirmed suppliers.

- **Objective and scope** _(assumed, confirm)_: In-app checkout for single-charge orders on iOS and Android, with saved methods, bank authentication, fulfillment, settlement and refunds. Reassess if the feature instead moves money between users or supports split payments.
- **Known risks and ratings** _(assumed, confirm)_: These are prospective scenarios. Owners should recalibrate likelihood, impact and trigger thresholds against test results, historical traffic, loss tolerance and support commitments. For low volumes, investigate individual failures rather than waiting for a rate threshold.
- **Dependencies** _(assumed, confirm)_: An external processor, banks, app stores, an order ledger and a server-side rollout control. Confirm the actual providers, markets, supported builds, approval scope and contractual deadlines.
- **Timing** _(assumed, confirm)_: Assess from the final readiness review through seven days after first exposure or the first settlement cycle, whichever ends later. No fixed launch date was supplied; assume individual markets or platforms can be deferred.
- **Audience and authority** _(assumed, confirm)_: Internal launch leads and the sponsor. Replace each alias with the accountable person's name, confirm their authority to pause service and record the issue tracker and on-call contacts before enabling payments.
