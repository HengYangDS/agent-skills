# Mobile payments launch risk register

**Stage** Launch · **Version** 1.0 · **Status** Open for review  
**Register owner** Launch manager *(assumed, confirm)*  
**Prepared** 2026-12-29 · **Last team review** Pending · **Proposed next review** 2026-12-30 or before first exposure, whichever comes first.

**Launch decision.** Start with a limited rollout only after verifying market approval, safe retries, sensitive data handling and the ability to stop new payments. Keep status checks, reconciliation and refunds running during a pause. Review all open risks daily and before expanding access.

## Scoring

Score = likelihood × impact before the proposed controls. Rate the chance of at least one triggering event during launch week and the worst credible consequence. Estimates, thresholds and accountable roles are proposals *(assumed, confirm)*. All risks are open and all mitigations are planned.

| Rating | Likelihood (L) | Impact (I) |
| --- | --- | --- |
| 5 | Almost certain, over 80% | Critical loss of funds, significant data exposure or regulatory breach |
| 4 | Likely, 60–80% | High, widespread checkout failure or rollout suspension |
| 3 | Possible, 40% to under 60% | Moderate, recoverable disruption for a customer segment |
| 2 | Unlikely, 20% to under 40% | Low, isolated delay with a workaround |
| 1 | Rare, under 20% | Negligible, no customer intervention needed |

| Score | Priority | Response |
| --- | --- | --- |
| 20–25 | 🔴 Critical | Escalate immediately and hold launch |
| 12–19 | 🔴 High | Require mitigation evidence before expanding |
| 8–11 | 🟡 Medium | Test the response and track the trigger |
| 4–7 | 🟡 Low | Check at each rollout step |
| 1–3 | 🟢 Negligible | Record acceptance and revisit if conditions change |

A confirmed financial, privacy or compliance incident overrides the score. Stop the affected flow and notify the incident lead immediately.

## Risk register

| ID | Risk | Category | L | I | Score | Priority | Owner | Mitigation before exposure | Trigger | Contingency |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| R01 | A retry after a lost connection charges the same order twice. | Financial | 3 | 5 | 15 | 🔴 High | Payments engineering lead | Reuse one payment identifier across retries and test a disconnect after capture. | Two successful captures for one single-payment order. | Block further captures for that order, verify both charges, refund the duplicate and notify the customer. |
| R02 | Unauthorized purchases cause customer losses and disputes. | Fraud | 3 | 5 | 15 | 🔴 High | Fraud operations lead | Cap new-account spending and require extra verification for unusual purchases. | Two confirmed unauthorized payments from one device in an hour. | Restrict the device, review linked transactions and open customer recovery cases. |
| R03 | Processor timeouts prevent customers from completing checkout. | External | 3 | 4 | 12 | 🔴 High | Reliability lead | Test peak traffic against agreed limits and rehearse switching off new attempts. | At least 5 timeouts per 100 consecutive authorization requests within 10 minutes. | Pause the route, escalate to the processor and resolve pending attempts before offering another method. |
| R04 | A banking app fails to return the customer to checkout after authentication. | Mobile | 3 | 4 | 12 | 🔴 High | Mobile engineering lead | Test return links, app restarts and status recovery on supported OS versions. | On one OS version, 5 of 100 consecutive successful challenges fail to return within 2 minutes. | Suspend that version’s rollout and show the server-confirmed payment status on reopening. |
| R05 | Delayed payment notifications leave paid orders unfulfilled. | Operations | 3 | 4 | 12 | 🔴 High | Order systems lead | Reconcile pending orders with processor records and test late and repeated notifications. | Three captured orders remain unpaid in the order system for over 10 minutes. | Query the processor, repair verified orders once and notify customers of delays. |
| R06 | Crash reports expose sensitive payment details. | Privacy | 2 | 5 | 10 | 🟡 Medium | Security lead | Exclude payment screens from recording and inspect test crash reports for sensitive fields. | One unmasked card number or security code appears in telemetry. | Stop collection, restrict access and start the privacy incident assessment. |
| R07 | A market goes live without required payment approvals. | Compliance | 2 | 5 | 10 | 🟡 Medium | Compliance lead | Map obligations by market and restrict activation to approved markets. | One required sign-off is missing at the launch review. | Keep that market disabled until the compliance lead records clearance. |
| R08 | A settlement mismatch conceals missing funds or incorrect payouts. | Finance | 2 | 5 | 10 | 🟡 Medium | Finance controller | Match captures, fees and refunds to a sample settlement file by currency before launch. | Any unexplained balance remains after the first scheduled settlement reconciliation. | Hold affected payouts, trace unmatched entries and raise a processor case. |
| R09 | Customers abandon checkout because the payment confirmation is unclear. | Adoption | 3 | 3 | 9 | 🟡 Medium | Checkout product manager | Test the amount, currency and final confirmation text with first-time users. | Abandonment exceeds the existing checkout by 10 percentage points across at least 200 starts per group in 24 hours. | Restore the prior checkout for new orders and review the drop-off by screen. |
| R10 | A surge in refund inquiries delays help for customers. | Support | 2 | 3 | 6 | 🟡 Low | Customer support lead | Train agents to distinguish pending holds from settled charges and schedule backup coverage. | Ten refund tickets wait over an hour for a first response. | Activate backup staffing and prioritize customers with confirmed debits. |

## Heat map

| Likelihood ↓ / Impact → | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| 5 | — | — | — | — | — |
| 4 | — | — | — | — | — |
| 3 | — | — | 🟡 R09 | 🔴 R03, R04, R05 | 🔴 R01, R02 |
| 2 | — | — | 🟡 R10 | — | 🟡 R06, R07, R08 |
| 1 | — | — | — | — | — |

## Five priorities for the launch review

The first five rows rank highest. For each, the listed owner should bring evidence to the launch manager before expanding access.

| Risk | Evidence needed |
| --- | --- |
| R01 | A disconnect and retry produce one capture. |
| R02 | A test purchase above the spending limit is blocked or held for verification. |
| R03 | A timeout drill stops new requests while pending payments remain traceable. |
| R04 | Each supported mobile platform recovers the correct result after an interrupted return. |
| R05 | Replaying a delayed notification releases the paid order exactly once. |

## Changes and closure

Initial baseline on 2026-12-29. No prior scores or confirmed incidents were supplied. At each review, record the date, owner, evidence, previous and revised scores, and decision. Keep closed entries in the archive with their IDs.

Close a risk when exposure ends or the launch manager formally accepts a residual score of 1–3. If the event occurs, link the incident in the issue log and track recovery there. Close the original entry on transfer only if recurrence is covered separately. The issue log location is unconfirmed.

## Assumptions to confirm

- **Scope and objective** *(assumed, confirm)* — Customers pay for one order in a mobile app. Success means one correct charge, a clear result and matching settlement.
- **Dependencies** *(assumed, confirm)* — An external processor, bank authentication, an order ledger, a fallback checkout and market-specific approvals apply. Confirm the actual provider, markets and settlement schedule.
- **Timing and audience** *(assumed, confirm)* — An internal launch group can stage or defer rollout. No fixed launch date was supplied. Extend review through the first settlement if it falls after launch week.
- **Risk baseline** *(assumed, confirm)* — These are prospective scenarios. Before launch, the launch manager should name one individual per role, compare triggers with pilot volumes and incident history, and confirm that each signal is observable.
