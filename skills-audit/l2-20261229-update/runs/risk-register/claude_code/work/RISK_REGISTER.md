# Risk Register: Mobile Payments Feature Launch

**Project stage:** Launch
**Version:** 1.0 (initial baseline)
**Owner:** Launch Lead *(assumed, confirm)*
**Last reviewed:** 2026-12-29
**Next review:** 2027-01-05 (weekly through the launch window)
**Status:** Active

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
| 5 | Critical | Programme failure, regulatory breach, major financial loss, safety event |
| 4 | High | Significant schedule delay (>4 weeks), scope reduction, reputational damage |
| 3 | Medium | Moderate delay (1–4 weeks), cost overrun, reduced quality |
| 2 | Low | Minor delay (<1 week), manageable cost increase |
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

| ID | Risk | Category | L | I | Score | RAG | Owner | Status | Mitigation | Contingency | Trigger | Review date |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | App Store or Google Play review rejects the launch build because the payment or in-app purchase flow breaks store billing rules | Compliance | 3 | 4 | 12 | 🔴 | Mobile Release Manager *(assumed, confirm)* | Mitigating | Pre-submit policy review against Apple Guideline 3.1.1 and Google Play Payments policy; submit a staged build 2 weeks before launch; keep a policy-compliant fallback flow ready | Ship the store-compliant fallback flow; appeal with written policy reference; move the launch date by the review turnaround | Store review returns "Metadata Rejected" or "Guideline 3.1.1" on the payments build | 2027-01-05 |
| R03 | PSP or merchant account onboarding (KYC, underwriting) is not approved by the launch date, blocking live transactions | External | 3 | 4 | 12 | 🔴 | Payments Partnerships Lead *(assumed, confirm)* | Mitigating | Weekly status check with the PSP onboarding team; all KYC documents submitted; sandbox-to-production activation tested end to end | Launch in sandbox-only demo mode or delay to the PSP's confirmed activation date; escalate through the PSP account manager | PSP onboarding status not "approved" 10 business days before launch | 2027-01-05 |
| R04 | Card testing and first-party fraud drive chargeback losses above the acceptable threshold in the first 30 days | Commercial | 4 | 4 | 16 | 🔴 | Risk & Fraud Lead *(assumed, confirm)* | Mitigating | Enable PSP fraud rules, 3DS/SCA on first transaction, velocity limits and device fingerprinting; set daily loss alert threshold; monitor early chargeback ratios | Raise step-up challenge rate or block high-risk BIN/country combinations; tighten per-user limits; pause new-market rollout | Chargeback ratio exceeds 0.65% or fraud alerts exceed 3× baseline in a day | 2027-01-05 |
| R05 | Network retries or client retries create duplicate charges because payment requests are not idempotent end to end | Technical | 3 | 4 | 12 | 🔴 | Payments Backend Lead *(assumed, confirm)* | Mitigating | Idempotency keys on every charge request; end-to-end retry tests in staging; PSP-side idempotency verified; auto-refund job for detected duplicates | Auto-reverse duplicate charges within 24h; notify affected customers; halt retries via feature flag while fixed | Two charges with the same idempotency key or one customer reporting a double charge | 2027-01-05 |
| R08 | Launch traffic spike overloads the payment service or database, causing timeouts and abandoned checkouts | Technical | 3 | 4 | 12 | 🔴 | SRE Lead *(assumed, confirm)* | Mitigating | Load test at 3× expected peak; autoscaling and rate limits configured; circuit breaker on PSP calls; staged rollout 5% → 25% → 100% | Throttle non-payment traffic and scale out; roll back to the previous app version; extend rollout over several days | p95 payment latency > 2s or error rate > 1% for 5 minutes | 2027-01-05 |
| R02 | Cardholder data is handled outside the tokenised PSP flow, leaving PCI DSS scope incomplete at launch | Compliance | 2 | 5 | 10 | 🟡 | Payments Security Lead *(assumed, confirm)* | Mitigating | Card data never touches our servers (PSP-hosted fields/tokens only); SAQ-A scope confirmed by a QSA; code scan for PAN patterns in logs and analytics | Block release of any path storing or logging PAN; revert to PSP-hosted checkout; disclose to acquirer if exposure occurred | Scan or pen-test finds a PAN or CVV outside the PSP token vault | 2027-01-05 |
| R06 | PSP, card network or acquiring bank outage during the launch window stops payments | External | 2 | 5 | 10 | 🟡 | Payments Platform Lead *(assumed, confirm)* | Mitigating | Secondary PSP integrated behind a routing flag; health checks on PSP status feed; graceful failure UI with retry and saved cart | Switch traffic to the secondary PSP via feature flag; show "pay later" fallback and notify customers | PSP status page incident or payment success rate drops >10 points in 15 minutes | 2027-01-05 |
| R09 | A launch market requires a licence, local data residency or SCA flow we have not implemented, causing a regulatory breach | Compliance | 2 | 5 | 10 | 🟡 | Compliance Lead *(assumed, confirm)* | Mitigating | Market-by-market legal checklist signed off before enabling each market; PSD2 SCA and local data-residency requirements mapped; feature flag per market | Disable payments in the non-compliant market by flag; keep the market on the previous checkout; seek legal advice | Legal sign-off missing for a market when its flag is scheduled to turn on | 2027-01-05 |
| R12 | API keys, tokens or signing secrets leak through the mobile app binary or are abused to make unauthorised payment calls | Technical | 2 | 5 | 10 | 🟡 | Security Lead *(assumed, confirm)* | Mitigating | No secrets in the app bundle; secrets scanned in CI; server-side tokenisation and per-device attestation (Play Integrity / App Attest); rate limits and anomaly alerts | Rotate leaked keys immediately; revoke affected tokens; block the abused device/account pattern | Secret scanner or pen-test finds a live credential, or anomalous API traffic from one client | 2027-01-05 |
| R07 | Payment decline rate is higher than projected because of 3DS/SCA challenges and issuer rules, cutting conversion | Commercial | 3 | 3 | 9 | 🟡 | Payments Product Lead *(assumed, confirm)* | Mitigating | SCA exemption rules configured (low-value, TRA); fallback when 3DS fails; decline-code monitoring dashboard; test cards across major issuers | Route declined transactions to an alternative acquirer; adjust retry and challenge strategy; message affected users | Decline rate exceeds 15% or 5 points above the sandbox baseline for a day | 2027-01-05 |
| R10 | Settlement and reconciliation breaks leave merchant payouts or customer refunds wrong | Commercial | 3 | 3 | 9 | 🟡 | Finance Operations Lead *(assumed, confirm)* | Mitigating | Daily automated reconciliation between PSP settlement files and the ledger; alert on unmatched items; refund workflow tested in staging | Hold affected payouts; manual reconciliation run; finance sign-off before resuming automated payout | Unmatched settlement items exceed 0.1% or any payout mismatch is found | 2027-01-05 |
| R11 | Customer support and dispute/refund processes are not ready for launch-day payment questions and chargebacks | Resource | 3 | 3 | 9 | 🟡 | Customer Operations Lead *(assumed, confirm)* | Mitigating | Support macros and refund runbook written; agents trained; dispute intake linked to PSP case IDs; on-call rota covers launch week | Escalate payment tickets to the payments on-call engineer; extend support hours; temporary manual refund process | Payment tickets exceed 5% of launch contacts or any dispute has no defined owner | 2027-01-05 |
| R13 | One engineer holds most of the payment integration knowledge and is unavailable during launch | Resource | 3 | 3 | 9 | 🟡 | Engineering Manager, Payments *(assumed, confirm)* | Mitigating | Runbook and architecture notes written; second engineer shadowed the integration and has deployed it in staging; on-call rotation includes two engineers | Bring in the backup engineer with the runbook; defer non-critical payment changes until the primary returns | Primary owner is on leave or unavailable during the launch window | 2027-01-05 |
| R16 | Payment failures are not alerted on, so issues are found by customers first | Technical | 3 | 3 | 9 | 🟡 | SRE Lead *(assumed, confirm)* | Mitigating | Dashboards for success rate, latency, declines and PSP errors; alerts wired to on-call with tested thresholds; synthetic transaction every minute | On-call triages via the runbook; enable incident channel; roll back the launch flag if cause is the release | No alert fires within 5 minutes of a synthetic payment failure | 2027-01-05 |
| R14 | The payments feature cannot be cleanly disabled mid-launch because the rollback or feature flag path is untested | Technical | 2 | 4 | 8 | 🟡 | Release Manager *(assumed, confirm)* | Mitigating | Payments gated by a server-side kill switch; kill-switch drill run in staging; app version rollback rehearsed | Flip the kill switch to the previous checkout flow; roll back the app release; communicate to customers | Kill-switch drill fails or the flag has no effect within 5 minutes | 2027-01-05 |
| R15 | Currency conversion or rounding errors misprice multi-market transactions | Commercial | 2 | 3 | 6 | 🟡 | Payments Product Lead *(assumed, confirm)* | Mitigating | Prices stored in minor units; rounding rules tested per market currency; FX rate source and refresh pinned; staging tests with zero-decimal currencies | Correct prices by flag and refund the difference; disable affected currency in the market | Price shown differs from the PSP charge in any test or first live order | 2027-01-05 |
| R17 | Payment wallet (Apple Pay / Google Pay) or SDK fails on older devices and OS versions common in the user base | Technical | 3 | 2 | 6 | 🟡 | Mobile Engineering Lead *(assumed, confirm)* | Mitigating | Test matrix covers the two oldest supported OS versions and top 10 device models; wallet unavailable falls back to card entry; crash monitoring on payment screens | Fall back to card entry or the previous checkout flow for affected devices; ship a hotfix | Crash-free rate on payment screens below 99.5% or wallet failure rate above 5% | 2027-01-05 |

---

## 3. Risk Heat Map

```
         │  Low (1)   Medium (2-3)       High (4)        Critical (5)
─────────┼──────────────────────────────────────────────────────────────
Almost   │  —         —                  —               —
certain  │
(5)      │
─────────┼──────────────────────────────────────────────────────────────
Likely   │  —         —                  R04             —
(4)      │
─────────┼──────────────────────────────────────────────────────────────
Possible │  —         R07 R10 R11 R13    R01 R03 R05 R08 —
(3)      │            R16 R17
─────────┼──────────────────────────────────────────────────────────────
Unlikely │  —         R15                R14             R02 R06 R09 R12
(2)      │
─────────┼──────────────────────────────────────────────────────────────
Rare     │  —         —                  —               —
(1)      │
```

---

## 4. Top Risks — Executive Summary

| Rank | Risk | Score | RAG | Owner | Mitigation status |
|---|---|---|---|---|---|
| 1 | Card testing and fraud push chargeback losses above threshold (R04) | 16 | 🔴 | Risk & Fraud Lead | Active |
| 2 | Store review rejects the payments build (R01) | 12 | 🔴 | Mobile Release Manager | Active |
| 3 | PSP/merchant onboarding not approved by launch (R03) | 12 | 🔴 | Payments Partnerships Lead | Active |
| 4 | Duplicate charges from non-idempotent retries (R05) | 12 | 🔴 | Payments Backend Lead | Active |
| 5 | Launch traffic spike causes payment timeouts (R08) | 12 | 🔴 | SRE Lead | Active |

**Decisions required from steering:**
- Confirm the go/no-go gate: launch proceeds only when PSP onboarding is approved, PCI scope is signed off, and the load test at 3× peak has passed.
- Agree the fraud loss threshold and the automatic action (step-up challenge or market pause) when it is breached.
- Confirm the staged rollout schedule and who holds authority to flip the payments kill switch.

---

## 5. Risk Changes Since Last Review

| Risk ID | Change | Detail |
|---|---|---|
| All | Initial baseline | First version of the register; no prior review to compare against. |

---

## 6. Risk Closure Criteria

A risk is closed when:
- The risk event can no longer occur (e.g. store approval granted, PSP activated, launch window passed without incident), OR
- The residual risk score drops to Negligible (1–3) AND the owner formally accepts it, OR
- The risk has materialised and transitioned to an **issue** (tracked separately).

**Issues log:** not yet created — add the link when the launch tracker has one.

---

## 7. Assumptions (confirm before circulating)

No project-specific inputs were supplied beyond the feature (mobile payments) and the stage (launch). The following are assumed and should be confirmed:

- **Product name and launch date:** unnamed; dates in this register are placeholders anchored to today (2026-12-29).
- **Markets:** multi-market launch including PSD2/SCA and at least one non-USD currency — drives R09 and R15. *(assumed, confirm)*
- **Architecture:** PSP-hosted/tokenised card flow with a mobile SDK and Apple Pay / Google Pay wallets — drives R02, R06, R12, R17. *(assumed, confirm)*
- **Owners:** every owner is a role, not a named person. Assign named individuals before the first review. *(assumed, confirm)*
- **Audience:** launch steering group / project board. *(assumed, confirm)*
- **Dependencies:** one primary PSP plus a secondary PSP available for failover; app store review timelines of about 1–2 weeks. *(assumed, confirm)*
- **Known risks and hard deadlines:** none supplied; nothing has been added from the team's radar. *(assumed, confirm)*
