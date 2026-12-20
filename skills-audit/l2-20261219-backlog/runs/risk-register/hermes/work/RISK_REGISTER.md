# Risk Register: Mobile Payments Feature — Launch

**Project stage:** Launch
**Version:** 1.0
**Owner:** Payments Programme Manager
**Last reviewed:** 2026-12-19
**Next review:** 2026-12-26 (weekly through launch and the first four weeks live)
**Status:** Active

> First issue of this register. No prior review to compare against; all entries are baseline.

---

## 1. Risk Scoring Framework

**Likelihood (L)**

| Score | Label | Definition |
|---|---|---|
| 5 | Almost certain | >80% probability of occurring |
| 4 | Likely | 60–80% probability |
| 3 | Possible | 40–60% probability |
| 2 | Unlikely | 20–40% probability |
| 1 | Rare | <20% probability |

**Impact (I)**

| Score | Label | Definition |
|---|---|---|
| 5 | Critical | Feature withdrawn or payments halted, regulatory breach, major financial loss |
| 4 | High | Launch delayed >4 weeks, material customer financial impact, reputational damage |
| 3 | Medium | Launch delayed 1–4 weeks, cost overrun, reduced quality |
| 2 | Low | Delay <1 week, manageable cost increase |
| 1 | Negligible | Minimal impact, easily absorbed |

**Risk Score = L × I**

| Score | RAG | Action |
|---|---|---|
| 20–25 | 🔴 Critical | Immediate escalation; active management required |
| 12–19 | 🔴 High | Owner-assigned mitigation; weekly review |
| 8–11 | 🟡 Medium | Mitigation planned; fortnightly review |
| 4–7 | 🟡 Low | Monitor; monthly review |
| 1–3 | 🟢 Negligible | Accept; review if context changes |

---

## 2. Risk Register

| ID | Risk | Category | L | I | Score | RAG | Owner | Status | Mitigation | Trigger (early warning) | Contingency | Review date |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | Payment service provider (PSP) API cannot sustain launch peak or times out during authorisation, so checkouts fail | Technical / External | 3 | 5 | 15 | 🔴 High | Payments Platform Lead | Mitigating | Load-test to 2× forecast peak against PSP sandbox; set client timeouts and retry with idempotency keys; agree PSP scale-up plan and on-call contact before launch | PSP auth p95 > 2 s for 10 min, or auth error rate > 1% of attempts | Route traffic to secondary PSP via feature flag; pause rollout; publish in-app "try again later" state | 2026-12-26 |
| R02 | Fraud and chargebacks rise above plan because launch traffic is new to the fraud model, causing losses and scheme fines | Commercial / Security | 3 | 5 | 15 | 🔴 High | Risk & Fraud Lead | Mitigating | Tune velocity and amount limits for launch cohort; mandate 3-D Secure for high-risk and first-time payers; daily fraud and chargeback review for the first 30 days | Fraud rate > 0.3% of transactions, or early chargeback alerts above scheme threshold | Tighten limits and step-up authentication for the cohort; block high-risk BIN/device segments; escalate to card scheme | 2026-12-26 |
| R03 | PCI DSS scope or PSD2 SCA requirements are not fully met at launch, exposing the company to regulatory action | Compliance | 2 | 5 | 10 | 🟡 Medium | Compliance Lead | Mitigating | Confirm SAQ scope with QSA; tokenise card data so PAN never enters our systems; evidence SCA/3-DS flow in the launch build | QSA open finding, missing SCA evidence, or regulator enquiry | Delay launch of affected flow; disable card-not-present path until compliant | 2026-12-26 |
| R04 | App store review rejects or delays the build because of payment-rule or metadata violations | Schedule / External | 2 | 4 | 8 | 🟡 Medium | Mobile Release Manager | Mitigating | Pre-check against Apple and Google payment guidelines; submit two weeks ahead with a buffer; keep feature behind remote flag for staged rollout | Submission rejected, or review pending > 7 days | Launch on web checkout only; ship approved build without the feature flag and enable remotely once cleared | 2026-12-26 |
| R05 | Duplicate charges, refund failures or settlement breaks leave customer funds mis-stated | Technical / Financial | 3 | 4 | 12 | 🔴 High | Payments Operations Lead | Mitigating | Idempotency keys on all charge/refund calls; daily reconciliation of PSP settlement against internal ledger; shadow ledger run in parallel for 30 days | Reconciliation variance > 0.1%, or any duplicate-charge ticket | Freeze affected merchant/flow; issue manual refunds from the settlement account; root-cause before re-enabling | 2026-12-26 |
| R06 | Launch-day traffic spike or a rollout defect causes checkout outage or severe latency | Technical | 3 | 4 | 12 | 🔴 High | SRE Lead | Mitigating | Capacity plan sized to 2× peak; autoscaling load test; staged rollout 5% → 25% → 100% with error-budget gate and rollback rehearsed | Error-budget burn > 2× normal, CPU saturation > 80%, or payment queue depth rising for 10 min | Roll back to previous app config via flag; shed to read-only checkout; incident bridge and comms | 2026-12-26 |
| R07 | Vulnerability in the payment flow or token leakage allows theft of credentials or funds | Security | 2 | 5 | 10 | 🟡 Medium | Security Lead | Mitigating | External penetration test and threat model before launch; tokenisation, key rotation, secrets in managed store; high findings closed before go-live | Any open high/critical pen-test finding, or anomalous access alert on payment endpoints | Disable affected endpoint; rotate keys and tokens; invoke incident response and notify regulator if required | 2026-12-26 |
| R08 | PSP or card-network outage, or an unplanned API contract change, takes payments down | External | 2 | 4 | 8 | 🟡 Medium | Vendor Manager | Open | Signed SLA and change-notification clause; standing secondary PSP contract; failover runbook tested in staging | Vendor incident notice, SLA breach, or deprecation notice for a used endpoint | Switch to secondary PSP; hold transactions and replay from queue; notify customers | 2026-12-26 |
| R09 | Users do not adopt mobile payments, or drop off at the payment step due to confusion or friction | Commercial / Adoption | 3 | 3 | 9 | 🟡 Medium | Product Manager, Payments | Mitigating | Usability testing on the launch flow; in-app help and clear error copy; funnel analytics from day one; staged cohort rollout | Checkout completion < 80% of baseline, or drop-off at the payment step > 15% over 2 weeks | Simplify flow and retune copy; onboard affected cohort by support outreach; re-test with users | 2026-12-26 |
| R10 | Customer support is overwhelmed by payment questions and disputes, increasing resolution time | Resource | 3 | 3 | 9 | 🟡 Medium | Customer Support Lead | Mitigating | FAQ, macros and agent training before launch; dedicated payments queue and escalation path; extra staffing for launch week | Ticket volume > 2× baseline, or first-response time > 4 h | Add temporary agents and self-serve refund tooling; publish status notice | 2026-12-26 |
| R11 | Payment page fails WCAG 2.2 AA, blocking users with accessibility needs | Compliance / UX | 2 | 3 | 6 | 🟡 Low | Design Lead | Mitigating | Accessibility audit of the checkout flow; screen-reader and keyboard testing before release | Audit failures unresolved at release code freeze, or an accessibility complaint | Fix before rollout to 100%; hold the cohort at current percentage | 2026-12-31 |
| R12 | Personal or card data leaks into logs, analytics or error telemetry | Compliance / Privacy | 2 | 4 | 8 | 🟡 Medium | Privacy Lead | Mitigating | DPIA completed; log scrubbing and redaction rules; telemetry schema review; automated scan of logs for PAN/PII | Any scan hit of PAN/PII in logs or analytics | Purge affected telemetry; rotate exposed identifiers; assess breach notification | 2026-12-26 |
| R13 | Launch depends on one payments engineer for build, rollout and on-call | Resource | 2 | 3 | 6 | 🟡 Low | Engineering Manager, Payments | Open | Pair second engineer on the payment flow; write runbooks for rollout, rollback and reconciliation; cross-train on-call | Unplanned absence, or only one reviewer/approver on payment changes | Freeze non-critical changes; pull the paired engineer on-call; defer rollout | 2026-12-31 |

---

## 3. Risk Heat Map

Rows: likelihood (5 highest), columns: impact.

Score-derived RAG by cell (Impact 2–3 shown at I3, the worse case):

```
         │ I1    I2-3        I4          I5
─────────┼────────────────────────────────────────────
L5       │ 🟢    🔴          🔴          🔴
─────────┼────────────────────────────────────────────
L4       │ 🟡    🔴          🔴          🔴
─────────┼────────────────────────────────────────────
L3       │ 🟢    🟡 R09,R10  🔴 R05,R06  🔴 R01,R02
─────────┼────────────────────────────────────────────
L2       │ 🟢    🟡 R11,R13  🟡 R04,R08  🟡 R03,R07
         │                   🟡 R12
─────────┼────────────────────────────────────────────
L1       │ 🟢    🟢          🟡          🟡
```

Plotted risks: L3/I5 → R01, R02; L3/I4 → R05, R06; L3/I3 → R09, R10; L2/I5 → R03, R07; L2/I4 → R04, R08, R12; L2/I3 → R11, R13.

---

## 4. Top Risks — Executive Summary

| Rank | Risk | Score | RAG | Owner | Mitigation status |
|---|---|---|---|---|---|
| 1 | PSP cannot sustain launch peak or times out (R01) | 15 | 🔴 | Payments Platform Lead | Active |
| 2 | Fraud and chargebacks exceed plan (R02) | 15 | 🔴 | Risk & Fraud Lead | Active |
| 3 | Duplicate charges or settlement breaks mis-state customer funds (R05) | 12 | 🔴 | Payments Operations Lead | Active |
| 4 | Launch-day traffic or rollout defect causes checkout outage (R06) | 12 | 🔴 | SRE Lead | Active |
| 5 | PCI DSS / PSD2 SCA gap triggers regulatory action (R03) | 10 | 🟡 | Compliance Lead | Active |
| 6 | Payment vulnerability or token leakage (R07) | 10 | 🟡 | Security Lead | Active |

**Decisions required from steering:**
- Approve the secondary PSP standing contract and its minimum monthly commitment (R08, R01) before launch.
- Confirm 30 days of launch-window fraud-team and support staffing (R02, R10).

---

## 5. Risk Changes Since Last Review

| Risk ID | Change | Detail |
|---|---|---|
| — | Baseline | First issue; no previous review |

---

## 6. Risk Closure Criteria

A risk is closed when:
- The risk event can no longer occur (e.g. milestone passed, contract signed), OR
- The residual risk score drops to Negligible (1–3) and the team formally accepts it, OR
- The risk has materialised and transitioned to an **issue** (tracked separately).

**Issues log:** see project issue tracker (payments launch epic).

---

## 7. Assumptions

Filled from the request alone; confirm each.

- *(assumed, confirm)* No project brief, objectives, known risks, dependencies or hard dates were supplied. Objectives taken as: launch mobile payments to a defined user cohort without payment failure, fraud loss, or compliance breach.
- *(assumed, confirm)* Owners are accountable role holders; no individual names were given. Replace with named individuals on confirmation.
- *(assumed, confirm)* Card payments via a PSP with tokenisation; PSD2 SCA and PCI DSS apply (EU/UK market assumed).
- *(assumed, confirm)* Launch is a staged rollout to a small cohort with remote feature flags, not an all-users switch-on.
- *(assumed, confirm)* Scores are the facilitator's baseline judgement, not yet validated with risk owners.

---

## Quality Checks

- [x] Every risk has a specific owner role (named individual to confirm — see assumption 2)
- [x] Mitigations describe active steps, not "monitor and review"
- [x] Contingency plans exist for all High and Critical risks
- [x] Risk descriptions name the mechanism and consequence
- [x] Risks distinguished from issues
- [x] Register dated; next review set weekly for launch
