# Risk Register: Mobile Payments Feature Launch

**Project stage:** Launch
**Version:** 1.0
**Owner:** Launch Programme Manager _(assumed, confirm)_
**Drafted:** 2026-12-19 (not yet reviewed by the launch team)
**Next review:** 2026-12-26, then weekly until 30 days after launch
**Status:** Active

Scope _(assumed, confirm)_: card and wallet (Apple Pay, Google Pay) payments in the iOS and Android apps, processed through one third-party payment service provider (PSP) whose SDK tokenises card data, for customers in the UK and EEA. The full list of assumptions is in section 7.

## 1. Risk Scoring Framework

**Likelihood (L)**

| Score | Label          | Definition                    |
| ----- | -------------- | ----------------------------- |
| 5     | Almost certain | Above 80% chance of occurring |
| 4     | Likely         | 60–80%                        |
| 3     | Possible       | 40–60%                        |
| 2     | Unlikely       | 20–40%                        |
| 1     | Rare           | Below 20%                     |

**Impact (I)**

| Score | Label      | Definition                                                                                   |
| ----- | ---------- | -------------------------------------------------------------------------------------------- |
| 5     | Critical   | Regulatory breach, loss or exposure of customer funds or card data, launch cancelled         |
| 4     | High       | Launch delayed more than 4 weeks, feature withdrawn after launch, public reputational damage |
| 3     | Medium     | Launch delayed 1–4 weeks, conversion or cost materially worse than the business case         |
| 2     | Low        | Delay under 1 week, manageable cost increase                                                 |
| 1     | Negligible | Absorbed within normal operations                                                            |

**Score = L × I**

| Score | Band       | RAG   | Action                                                |
| ----- | ---------- | ----- | ----------------------------------------------------- |
| 20–25 | Critical   | Red   | Escalate to steering at once; active daily management |
| 12–19 | High       | Red   | Named owner runs the mitigation; weekly review        |
| 8–11  | Medium     | Amber | Mitigation planned; fortnightly review                |
| 4–7   | Low        | Amber | Monitor; monthly review                               |
| 1–3   | Negligible | Green | Accept; review if the context changes                 |

**Trigger** is the observable signal that a risk is materialising or about to. When a trigger fires, the owner starts the contingency and escalates according to the band. Scores below are current scores, before the listed mitigations take effect.

## 2. Risk Register

| ID  | Risk                                                                                                                                                                                                           | Category    | L   | I   | Score | RAG            | Owner                           | Status | Trigger                                                                                                                                                                     | Mitigation                                                                                                                                                                                                                                                             | Contingency                                                                                                                                                                          | Review date |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- | --- | --- | ----- | -------------- | ------------------------------- | ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------- |
| R01 | PCI DSS validation for the payment flow (Self-Assessment Questionnaire and Attestation of Compliance) is not signed before go-live, so the PSP will not enable live processing or we launch out of compliance. | Compliance  | 3   | 5   | 15    | Red (High)     | Head of Security and Compliance | Open   | Attestation not signed 10 business days before go/no-go; any finding that card data reaches our servers or logs.                                                            | Confirm in writing with the PSP which questionnaire applies to our integration; keep card entry inside the PSP's SDK so card numbers never touch our systems; book the assessor now and track gaps weekly.                                                             | Hold live mode; move the launch date; continue staff-only testing in the PSP sandbox.                                                                                                | 2026-12-26  |
| R02 | Mobile clients retry on unstable networks or when the app is backgrounded mid-payment, and payment calls are not idempotent end to end, so customers are charged twice or a charge is lost.                    | Technical   | 3   | 5   | 15    | Red (High)     | Payments Engineering Lead       | Open   | Any duplicate charge in fault-injection tests; any confirmed duplicate charge in production.                                                                                | Generate one idempotency key per payment attempt on the device and pass it through our API to the PSP; deduplicate on the server; run fault-injection tests (kill the app mid-payment, airplane mode, 30 s latency) before go/no-go.                                   | Stop rollout with the feature flag; refund detected duplicates automatically; contact affected customers the same day.                                                               | 2026-12-26  |
| R03 | Our payment service or the PSP integration slows or fails under launch-day peak load (marketing push), so checkouts time out or fail.                                                                          | Technical   | 3   | 4   | 12    | Red (High)     | SRE Lead                        | Open   | Load test at 3× forecast peak fails; in production, p95 payment latency above 3 s or payment error rate above 2% for 5 minutes.                                             | Load test at 3× forecast peak, including the PSP's rate limits confirmed in writing; set autoscaling limits; release by percentage rollout, not to all users at once.                                                                                                  | Reduce the rollout percentage; pause marketing sends; use the kill switch to hide the payment option.                                                                                | 2026-12-26  |
| R04 | The PSP has an outage or degraded authorisation during the launch window, outside our control.                                                                                                                 | External    | 2   | 4   | 8     | Amber (Medium) | Payments Product Manager        | Open   | PSP status page reports an incident; authorisation success rate 5 points below its 7-day baseline for 10 minutes.                                                           | Subscribe to PSP incident alerts; agree a named PSP escalation contact and launch-day support; avoid the PSP's announced maintenance windows.                                                                                                                          | Kill switch plus an in-app message; no second PSP at launch (steering decision 3).                                                                                                   | 2027-01-02  |
| R05 | Apple App Store or Google Play review rejects or delays the release (payment rules for the goods we sell, privacy labels, wallet entitlements), slipping the launch date.                                      | Schedule    | 3   | 4   | 12    | Red (High)     | Mobile Engineering Lead         | Open   | Rejection notice from either store; review not complete 5 business days before the launch date.                                                                             | Submit the launch build early, with reviewer notes and a demo account that shows the payment flow; have Legal confirm our goods and services may use non-store payments; complete privacy and data-safety labels before submission.                                    | Answer through the store's resolution channel and request expedited review; move the date, or launch on one platform first (steering decision 4).                                    | 2026-12-26  |
| R06 | Fraudsters use the new endpoint for card testing or stolen-card purchases at launch, causing losses, chargebacks, PSP fees and a possible PSP account review.                                                  | Commercial  | 3   | 4   | 12    | Red (High)     | Fraud and Risk Manager          | Open   | More than 5 failed authorisations per device or account per hour; decline rate twice its baseline; chargeback ratio reaches half the monitoring threshold the PSP gives us. | Turn on the PSP's fraud rules and risk-based 3-D Secure; add velocity limits per device, account and card; require app attestation (Apple App Attest, Google Play Integrity) on payment calls; review chargebacks daily for the first 30 days.                         | Tighten rules; require 3-D Secure on every payment; block attacking card ranges or devices; pause new-payer sign-up.                                                                 | 2026-12-26  |
| R07 | Strong Customer Authentication (3-D Secure 2) challenges fail or are abandoned in the app (web redirects, switching to the bank app), lowering conversion and raising declines for UK and EEA cards.           | Compliance  | 3   | 3   | 9     | Amber (Medium) | Payments Product Manager        | Open   | Challenge completion below 85%; UK and EEA authorisation rate 5 points below other cards.                                                                                   | Use the PSP's native 3-D Secure 2 SDK; test app-to-app bank authentication with the major issuers' test cards; ask the PSP to apply the exemptions it supports.                                                                                                        | Fall back to the in-app web challenge; change the PSP's exemption settings.                                                                                                          | 2027-01-02  |
| R08 | Our payment ledger and the PSP's settlement reports do not reconcile (fees, refunds, partial captures, currency), so Finance cannot close and errors go unnoticed.                                             | Commercial  | 3   | 3   | 9     | Amber (Medium) | Finance Operations Lead         | Open   | Any unreconciled transaction older than 2 business days; daily variance above 0.1% of volume.                                                                               | Run automated daily reconciliation from launch day; test it on sandbox settlement files; hold a month-end dry run before launch.                                                                                                                                       | Reconcile by hand; investigate and correct each break before the month-end close.                                                                                                    | 2027-01-02  |
| R09 | A security defect in the payment flow (tokens stored insecurely on the device, weak certificate validation, card data or tokens in logs, analytics or crash reports) exposes customer payment data.            | Security    | 2   | 5   | 10    | Amber (Medium) | Application Security Lead       | Open   | Any open high or critical penetration-test finding at go/no-go; a card-number pattern found in logs, analytics or crash reports.                                            | Commission an independent penetration test of the app and payment API and fix every high and critical finding before go/no-go; scan logs and crash reports for card-number patterns in CI and production; turn off analytics and session recording on payment screens. | Run the incident response plan; rotate keys and revoke tokens; notify the PSP, and regulators and customers within legal deadlines (72 hours to the regulator under UK and EU GDPR). | 2027-01-02  |
| R10 | The data protection impact assessment (DPIA) and privacy notice updates for payment data are not approved before launch.                                                                                       | Compliance  | 2   | 4   | 8     | Amber (Medium) | Data Protection Officer         | Open   | DPIA not approved 10 business days before go/no-go.                                                                                                                         | Draft the DPIA now from the data-flow map to the PSP; update the privacy notice; align it with the store privacy labels in R05.                                                                                                                                        | Delay launch until the DPIA is approved.                                                                                                                                             | 2027-01-02  |
| R11 | A defect in the released app cannot be pulled back, because installed versions stay in use for months and store fixes need review.                                                                             | Technical   | 3   | 4   | 12    | Red (High)     | Mobile Engineering Lead         | Open   | Crash-free sessions on the new version below 99.5%; any P1 payment defect.                                                                                                  | Build a server-side kill switch and percentage rollout flag and test both in production before launch; use App Store phased release and Google Play staged rollout; enforce a minimum supported app version.                                                           | Turn on the kill switch; halt the store rollout; ship a hotfix with expedited review.                                                                                                | 2026-12-26  |
| R12 | The launch window overlaps holiday leave and change freezes, and payments knowledge sits with one or two engineers, so a launch incident may lack cover.                                                       | Resource    | 4   | 3   | 12    | Red (High)     | Engineering Manager             | Open   | Any uncovered on-call shift in the 14 days after launch; fewer than 2 payments-trained engineers available.                                                                 | Publish an on-call rota with a payments-trained secondary; write runbooks for the five likeliest failures (R02, R03, R04, R06, R11); pair the second engineer on the integration now; do not go live on a Friday or the day before a holiday.                          | Move the launch date to the first window with full cover (steering decision 2).                                                                                                      | 2026-12-26  |
| R13 | Customer Support is not ready for payment contacts (failed payments, refunds, disputes), so cases are slow to resolve and complaints rise.                                                                     | Operational | 3   | 3   | 9     | Amber (Medium) | Customer Support Lead           | Open   | Payment ticket backlog above one day of capacity; first-response time over SLA two days running.                                                                            | Train agents before launch; give them refund authority and PSP dashboard access; write reply templates; set an escalation path to payments engineering.                                                                                                                | Add temporary staff; slow the rollout until the backlog clears.                                                                                                                      | 2027-01-02  |
| R14 | Adoption or payment conversion falls short of the business case (customers keep their current method, drop off during setup).                                                                                  | Adoption    | 3   | 3   | 9     | Amber (Medium) | Payments Product Manager        | Open   | Payment conversion below 70% of the business-case target 30 days after launch.                                                                                              | Instrument the full funnel before launch; usability-test the setup flow; agree the target and the decision point with steering.                                                                                                                                        | Iterate on onboarding; bring the business case back to steering.                                                                                                                     | 2027-01-02  |
| R15 | Wallet configuration (merchant IDs, payment processing certificates) is wrong in production or a certificate expires, breaking Apple Pay or Google Pay.                                                        | Technical   | 2   | 3   | 6     | Amber (Low)    | Payments Engineering Lead       | Open   | Any wallet certificate or merchant ID within 60 days of expiry; wallet payment failure rate above 2%.                                                                       | Use a production configuration checklist; put certificate expiry dates in the team calendar with a 60-day alert; have staff make real-card smoke-test payments in production before launch.                                                                            | Hide the wallet buttons and keep card entry; renew or fix the configuration.                                                                                                         | 2027-01-19  |

## 3. Risk Heat Map

Rows are likelihood, columns impact; each cell gives its band, its score and the risks in it.

| Likelihood \ Impact | 1 Negligible   | 2 Low          | 3 Medium                       | 4 High                        | 5 Critical          |
| ------------------- | -------------- | -------------- | ------------------------------ | ----------------------------- | ------------------- |
| 5 Almost certain    | Low (5)        | Medium (10)    | High (15)                      | Critical (20)                 | Critical (25)       |
| 4 Likely            | Low (4)        | Medium (8)     | High (12): R12                 | High (16)                     | Critical (20)       |
| 3 Possible          | Negligible (3) | Low (6)        | Medium (9): R07, R08, R13, R14 | High (12): R03, R05, R06, R11 | High (15): R01, R02 |
| 2 Unlikely          | Negligible (2) | Low (4)        | Low (6): R15                   | Medium (8): R04, R10          | Medium (10): R09    |
| 1 Rare              | Negligible (1) | Negligible (2) | Negligible (3)                 | Low (4)                       | Low (5)             |

Totals: 0 Critical, 7 High, 7 Medium, 1 Low.

## 4. Top Risks: Executive Summary

All seven High risks, ranked by score, then impact; equal scores are listed by ID.

| Rank | Risk                                                     | Score | RAG | Owner                           | Mitigation status            |
| ---- | -------------------------------------------------------- | ----- | --- | ------------------------------- | ---------------------------- |
| 1    | R01: PCI DSS attestation not signed before go-live       | 15    | Red | Head of Security and Compliance | Planned, start not confirmed |
| 2    | R02: Customers charged twice or a charge lost on retries | 15    | Red | Payments Engineering Lead       | Planned, start not confirmed |
| 3    | R03: Payments fail under launch-day load                 | 12    | Red | SRE Lead                        | Planned, start not confirmed |
| 4    | R05: App store review delays the launch                  | 12    | Red | Mobile Engineering Lead         | Planned, start not confirmed |
| 5    | R06: Fraud attack on the new payment endpoint            | 12    | Red | Fraud and Risk Manager          | Planned, start not confirmed |
| 6    | R11: Released app defect cannot be pulled back           | 12    | Red | Mobile Engineering Lead         | Planned, start not confirmed |
| 7    | R12: No experienced cover over the holiday launch window | 12    | Red | Engineering Manager             | Planned, start not confirmed |

**Decisions required from steering:**

1. Go/no-go gates: launch only when the PCI attestation is signed (R01), no high or critical penetration-test finding is open (R09), the DPIA is approved (R10), and the kill switch has been tested in production (R11).
2. Launch date: whether to move the date if on-call cover for the 14 days after launch is not in place (R12).
3. Single PSP: whether to accept one PSP at launch (R04), or fund a second one later.
4. One-platform launch: whether launching on Android or iOS alone is acceptable if one store's review blocks the date (R05).
5. Fraud appetite: the largest fraud and chargeback loss per month we accept (R06); the R06 triggers are set from this figure.

## 5. Risk Changes Since Last Review

Version 1.0 is the first issue; there is no earlier review to compare against.

## 6. Risk Closure Criteria

A risk is closed when:

- the risk event can no longer occur (for example, both stores have approved the launch build, so R05 closes); or
- its residual score drops to Negligible (1–3) and the owner and the Launch Programme Manager accept it in writing; or
- it has materialised, in which case it moves to the issues log and is managed there.

Closed risks stay in this register, marked Closed with the date and reason; they are not deleted.

**Issues log:** not yet set up _(assumed, confirm location)_.

## 7. Assumptions and Open Items

The brief gave the project and its stage only. Everything below was assumed so that the register could be complete; each item needs confirmation, and the scores that depend on it should be revisited once it is confirmed.

1. The feature adds card and wallet payments to existing iOS and Android apps for physical goods or services _(assumed, confirm)_. If it sells digital goods, store rules require in-app purchase, and R05 rises sharply.
2. One third-party PSP processes payments, and its SDK tokenises card data so that card numbers never reach our servers _(assumed, confirm)_. If card data touches our systems, R01 and R09 both rise.
3. Customers are in the UK and EEA, so Strong Customer Authentication applies _(assumed, confirm)_. If the launch is outside those markets, R07 is replaced by the local authentication rules, and the GDPR deadline in R09 by the local breach-notification rules.
4. The launch falls within the next few weeks, overlapping holiday leave _(assumed, confirm)_. A launch date outside the holidays lowers R12.
5. Owners are roles, not people _(assumed, confirm)_. Replace each with a named individual before this register goes to steering.
6. Every numeric trigger threshold (latencies, rates, percentages, days) is a starting proposal _(assumed, confirm)_. Reset them against the baseline measured in the first week of staged rollout.
7. No mitigation is confirmed as started, so every risk is Open _(assumed, confirm)_. Move a risk to Mitigating once its owner confirms work has begun.
8. The audience is the launch team and the steering committee _(assumed, confirm)_.
