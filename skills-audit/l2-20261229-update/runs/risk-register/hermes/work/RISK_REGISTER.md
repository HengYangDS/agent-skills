# Risk Register: Mobile Payments Feature Launch

**Project stage:** Launch
**Version:** 1.0
**Owner:** Mobile Payments Launch Lead (assumed role; confirm named individual)
**Last reviewed:** 2026-12-29
**Next review:** 2027-01-05 (weekly during launch)
**Status:** Active

> Assumptions are listed at the end. Owners are accountable roles because no named individuals were supplied; assign one named person per role at the first review.

## 1. Risk Scoring Framework

**Likelihood (L)**

| Score | Label | Definition |
|---|---|---|
| 5 | Almost certain | >80% probability during launch or the first 30 days |
| 4 | Likely | 60–80% probability |
| 3 | Possible | 40–60% probability |
| 2 | Unlikely | 20–40% probability |
| 1 | Rare | <20% probability |

**Impact (I)**

| Score | Label | Definition |
|---|---|---|
| 5 | Critical | Regulatory breach, major financial loss, fund loss, or launch-blocking outage |
| 4 | High | Payments unavailable for a material group, significant financial loss, or reputational damage |
| 3 | Medium | Partial payment failure, refund/reconciliation backlog, or launch delay of 1–4 weeks |
| 2 | Low | Minor delay or inconvenience with a workaround |
| 1 | Negligible | Minimal impact, easily absorbed |

**Risk score = L × I**

| Score | RAG | Action |
|---|---|---|
| 20–25 | Critical | Immediate escalation; active management required |
| 12–19 | High | Owner-assigned mitigation; weekly review |
| 8–11 | Medium | Mitigation planned; fortnightly review |
| 4–7 | Low | Monitor; monthly review |
| 1–3 | Negligible | Accept; review if context changes |

## 2. Risk Register

| ID | Risk | Category | L | I | Score | RAG | Owner | Status | Mitigation | Trigger | Contingency |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | The payment service provider (PSP) has an authorization outage or degraded success rate during launch, blocking card and wallet payments. | Technical / External | 3 | 5 | 15 | High | Payments Engineering Lead | Mitigating | Run a launch load test against the PSP, enable retry with idempotency keys, configure PSP failover if contracted, and agree incident escalation contacts and service credits. | Authorization success rate falls below 95% for 5 minutes, or PSP publishes an incident affecting the launch region. | Switch to the contracted failover PSP or disable payments behind a feature flag; show a retry message and notify support. |
| R02 | Cardholder data is exposed or the PCI DSS scope/SAQ is incomplete at launch, causing a compliance breach. | Compliance | 2 | 5 | 10 | Medium | Security Lead | Mitigating | Confirm the SAQ and scope with the acquirer, tokenize card data at the PSP, verify no primary account numbers (PANs) or API secrets reach app logs, and complete a pre-launch third-party security test. | SAQ not accepted 5 business days before launch, or a scan/test finds cardholder data outside the approved scope. | Hold card payments behind a feature flag and launch wallet-only if permitted; activate the security incident plan. |
| R03 | Attacker abuse of payment credentials or client APIs enables fraudulent purchases or account takeover. | Security / Fraud | 3 | 5 | 15 | High | Security Lead | Mitigating | Use PSP-hosted tokenization, short-lived API credentials, server-side amount validation, device binding, rate limiting, and real-time fraud rules with a manual review queue. | Fraud rate exceeds [proposed threshold] 0.8% of transactions or a credential-stuffing spike is detected. | Tighten fraud rules or pause high-risk payment methods; rotate exposed keys and notify the PSP and incident team. |
| R04 | Apple App Store or Google Play rejects the payment flow for violating in-app purchase or wallet rules, delaying launch. | Compliance / Schedule | 3 | 3 | 9 | Medium | Mobile Release Manager | Mitigating | Confirm whether the purchase is physical goods/services or digital content, align the flow with each store's payment policy, and submit a pre-launch review build. | Store rejects the build citing payment policy, or review has no decision 3 days before the launch date. | Fall back to the approved web checkout where allowed, or move the launch date; resubmit with store feedback and legal review. |
| R05 | Payment status diverges among the mobile app, payment ledger, and PSP, producing double charges or missing settlements. | Technical | 3 | 4 | 12 | High | Payments Engineering Lead | Mitigating | Make the PSP webhook idempotent, reconcile daily PSP settlement files against the ledger, alert on unmatched transactions, and test retry/duplicate-submission paths. | Daily reconciliation variance exceeds 0.1% of transactions or any double-charge complaint is confirmed. | Freeze automated settlement posting, reconcile manually, and issue corrective refunds through the PSP. |
| R06 | Fraud or chargeback volume exceeds the acquirer's threshold, leading to holds, fines, or a merchant-account review. | Commercial / Fraud | 3 | 4 | 12 | High | Fraud Operations Lead | Mitigating | Set velocity limits, monitor chargeback ratios against acquirer thresholds, keep evidence for dispute responses, and agree a review process with the PSP. | Chargeback ratio exceeds 0.7% of transactions, or the PSP issues a risk warning. | Enable step-up verification, lower transaction limits, and escalate to the PSP relationship owner. |
| R07 | Wallet configuration (merchant ID, certificates, domain registration) is missing or expires, disabling Apple Pay or Google Pay. | Technical / External | 2 | 4 | 8 | Medium | Payments Engineering Lead | Mitigating | Track certificate expiry dates, verify merchant IDs and domain registration in the release checklist, and add expiry monitoring. | Certificate expires within 30 days, or a wallet availability check fails on the release build. | Disable the affected wallet and keep card entry available; renew or re-register the wallet configuration. |
| R08 | PSP merchant-account or KYC approval arrives late, leaving no approved path to process live payments on launch day. | Schedule / External | 2 | 5 | 10 | Medium | PSP Partnership Manager | Mitigating | Track merchant-account and KYC milestones weekly, submit complete documents early, and confirm a named PSP onboarding contact. | Approval is still pending 10 business days before launch, or the PSP requests additional documents. | Delay the launch date or limit launch to an already-approved payment method; escalate through the PSP account manager. |
| R09 | Customer support is overwhelmed by failed-payment and refund contacts, increasing resolution time and churn. | Operational | 3 | 3 | 9 | Medium | Customer Operations Manager | Mitigating | Publish failure/refund macros, add a status banner and in-app help path, and schedule extra launch-week coverage. | Contact volume exceeds the baseline by 50% in a day or the support queue exceeds the agreed SLA. | Open a surge rota, post a known-issue banner, and prioritize refunds and failed-payment tickets. |
| R10 | Network retries or double taps create duplicate payment submissions and double charges. | Technical | 2 | 4 | 8 | Medium | Mobile Engineering Lead | Mitigating | Disable the pay button while a request is in flight, use idempotency keys on every submission, and test offline/timeout retry paths. | Any confirmed duplicate charge, or the duplicate-submission rate exceeds 0.05%. | Trigger refunds, block the source of duplicate requests, and reconcile against PSP transaction IDs. |
| R11 | Refund, cancellation, or consumer-protection terms in the app do not match the PSP or legal policy, creating disputes. | Compliance / Legal | 2 | 3 | 6 | Low | Legal Counsel | Mitigating | Review the checkout, refund, and cancellation copy against the approved terms and PSP rules; obtain legal sign-off before launch. | Legal review finds a mismatch, or a regulator/customer complaint cites the payment terms. | Withdraw the affected copy or flow, publish corrected terms, and handle affected refunds manually. |
| R12 | Payment failures are invisible or diagnosed too slowly because logs, metrics, and alerts are missing. | Technical / Operational | 3 | 4 | 12 | High | Site Reliability Engineer | Mitigating | Instrument authorization success, latency, PSP errors, and refund failures; set launch-day alerts and a named on-call rotation; run a failure drill. | No alert fires within 10 minutes of a simulated PSP failure, or error-rate dashboard is unavailable during launch. | Escalate to the launch incident channel and route traffic to the fallback path; add manual monitoring until telemetry is restored. |
| R13 | Low user adoption of the new payment method due to payment failure or checkout friction, missing the launch target. | Adoption / Commercial | 3 | 2 | 6 | Low | Product Manager | Mitigating | Usability-test the checkout, instrument the funnel, and define a launch success metric and rollback threshold. | Checkout drop-off at the payment step exceeds 25% or adoption is below 50% of the launch target after 2 weeks. | Run a targeted UX fix or promotion; keep the existing payment path available and revisit the rollout plan. |

## 3. Risk Heat Map

Rows are likelihood, columns are impact; each cell holds the risk IDs at that position.

| Likelihood \ Impact | 1 Negligible | 2 Low | 3 Medium | 4 High | 5 Critical |
|---|---|---|---|---|---|
| 5 Almost certain | — | — | — | — | — |
| 4 Likely | — | — | — | — | — |
| 3 Possible | — | R13 | R04, R09 | R05, R06, R12 | R01, R03 |
| 2 Unlikely | — | — | R11 | R07, R10 | R02, R08 |
| 1 Rare | — | — | — | — | — |

## 4. Top Risks — Executive Summary

| Rank | Risk | Score | RAG | Owner | Mitigation status |
|---|---|---|---|---|---|
| 1 | PSP outage blocks payments at launch (R01) | 15 | High | Payments Engineering Lead | Active |
| 2 | Credential abuse enables fraudulent purchases (R03) | 15 | High | Security Lead | Active |
| 3 | App, ledger, and PSP payment states diverge (R05) | 12 | High | Payments Engineering Lead | Active |
| 4 | Fraud/chargeback spike triggers acquirer action (R06) | 12 | High | Fraud Operations Lead | Active |
| 5 | Payment failures go undetected due to observability gaps (R12) | 12 | High | Site Reliability Engineer | Active |

**Decisions required from steering:**
- Confirm the launch go/no-go thresholds and the rollback authority for payments.
- Confirm PSP failover is contracted and funded; if not, accept the residual risk for R01.
- Assign named individuals to each accountable owner role before the first launch review.

## 5. Risk Changes Since Last Review

| Risk ID | Change | Detail |
|---|---|---|
| — | Initial register | Baseline created for launch stage. |

## 6. Risk Closure Criteria

A risk is closed when:
- The risk event can no longer occur (for example, launch completed and PSP approval received), OR
- The residual risk score drops to Negligible (1–3) and the owner formally accepts it, OR
- The risk has materialised and moved to the issues log.

**Issues log:** Not yet created; link the launch incident/issue tracker here.

## 7. Assumptions

- *(assumed, confirm)* The feature is a consumer mobile payments flow on iOS and Android, supporting card payments and at least one wallet (Apple Pay or Google Pay).
- *(assumed, confirm)* A third-party PSP tokenizes card data and handles settlement; the app does not store PANs.
- *(assumed, confirm)* Launch is within the next 30 days and has a hard marketing or contractual date.
- *(assumed, confirm)* Acquirer/PSP onboarding, PCI scope, and app-store review are the principal external gates.
- *(assumed, confirm)* Thresholds in the Trigger column are proposed guardrails and need tuning against the team's baseline and contractual limits.
- *(assumed, confirm)* Owners are accountable roles; named individuals must be assigned before the launch go/no-go review.
