# Automation Governance Decisions — 2026-12-19

Scope: three automation requests reviewed against the four-dimension rubric (recurring time savings, data criticality, external dependency risk, scalability 1x→100x). No baseline volumes or hours were supplied; every score below is a judgement from the description alone and is marked as an assumption to measure during the pilot.

Scoring: Value = recurring time savings (1 low – 5 high). Data criticality, Dependency risk and Scale risk = 1 low – 5 high (higher means more scrutiny required).

| # | Request | Value | Data crit. | Dep. risk | Scale risk | Verdict |
|---|---------|-------|-----------|-----------|------------|---------|
| 1 | Auto-approve refunds < $50 in Zendesk | 4 | 5 | 4 | 4 | **Partial automation — pilot** (auto only for allowlisted, low-risk cases; everything else stays human) |
| 2 | Nightly CRM contacts → marketing DB sync | 4 | 4 | 3 | 2 | **Approve — conditional** (one-way, field-allowlisted, dry-run pilot before write) |
| 3 | Auto-delete accounts inactive 90 days | 3 | 5 | 3 | 5 | **Reject as proposed** (accept a redesigned flag → notify → soft-deactivate → human-approved deletion flow) |

---

## 1. Auto-approve refunds under $50 in Zendesk

**Verdict: Partial automation — pilot.**

Approve automatic approval only for refunds that pass a positive eligibility allowlist; route every other refund, every exception and every appeal to a human queue. Do not approve blanket "any refund under $50" auto-approval: the request is technically feasible, but the money-moving action is irreversible and the predicate "$50" alone is too wide.

### Scoring rationale (assumptions to measure in pilot)
- **Value 4** — refund handling is repetitive and bounded. Actual hours saved per week are unmeasured.
- **Data criticality 5** — the output is an irreversible payment. A wrong refund costs cash, invites repeat abuse, and may conflict with consumer-protection or chargeback rules.
- **Dependency risk 4** — Zendesk + payment processor APIs, auth tokens, rate limits, and ambiguous timeout behaviour (a timeout does not prove the refund did not happen).
- **Scale risk 4** — at 100x volume a predicate bug, retry loop or promotion-abuse pattern becomes a large financial loss; a daily spend cap is required.

### Approved scope (positive contract)
Auto-approve only when **all** hold:
- Refund amount ≤ $50 in the payment's own currency (currency stated on the record; unknown currency → human).
- Refund reason is in an explicit allowlist (e.g. damaged item, duplicate charge) agreed with Finance; every other reason → human.
- The order exists, is within the refund window, and has no prior refund, partial refund or open dispute (checked against the payment processor, not only Zendesk).
- Customer account is not on the fraud/abuse/chargeback watchlist; the order is not flagged enterprise/VIP.
- One refund per order line; refund goes to original payment method only; no manual/partial amounts.

Everything else — including any failed validation — goes to the human queue. Threshold changes, allowlist additions and spend-cap changes require the owner's written approval.

### Workflow shape (standard stages)
Trigger (Zendesk refund request) → validation (eligibility allowlist + processor check) → normalization (currency, order ID, customer ID) → logic (re-check predicate) → external action (issue refund) → result validation (read back processor status) → logging (decision, inputs, actor, amount, processor ID) → error branch (ambiguous timeout → query processor before any retry; never blind-retry) → fallback (human queue) → completion (reply to ticket, record refund ID).

- **Idempotency:** one key per refund request/order line; re-running the workflow for the same request returns the original result and never issues a second refund. Check processor state before any retry.
- **Bounded retries:** at most 3 attempts with backoff on transient errors; on persistent or ambiguous failure, stop and hand to the human queue with the evidence. No unbounded retry.
- **Circuit breaker:** daily/rolling spend cap and count cap; hitting the cap disables auto-approval and alerts the owner and Finance.
- **Pilot baseline:** start in shadow mode (decide, do not refund) for an agreed period (suggest 2–4 weeks), compare decisions against human reviewers, then enable live on a small daily cap. Required tests before go-live: happy path, invalid/ineligible input, processor failure, duplicate event, fallback/recovery, scale sanity.

### Owner
- **Accountable owner:** Support Operations Lead — owns eligibility rules, pilot acceptance, and the kill switch.
- **Finance Operations:** owns the spend cap, refund reason allowlist, reconciliation and abuse monitoring.
- **Engineer (Integration):** builds and maintains the workflow; no launch without owner sign-off and written documentation (runbook, allowlist, cap, rollback).

### Fallback path
- Kill switch immediately returns all refunds to the existing manual Zendesk queue; each auto-refunded ticket carries the decision trace so a human can continue.
- Failed or ambiguous cases land in a human review queue with the order ID and processor status; humans resolve in the payment processor.
- Reversal: a refund cannot be "un-sent" automatically; recovery is the processor's formal dispute/reclaim process, handled by Finance. The idempotency guard is the primary protection against double refunds.

### Risks worth guarding
- Duplicate refunds from retries or duplicate Zendesk events.
- Threshold gaming (splitting a larger refund into sub-$50 requests) — count per customer/order, not just per request.
- Wrong currency or rounding near the threshold.
- Reason spoofing / social engineering — reason allowlist plus fraud-watchlist check.
- Consumer-protection and chargeback exposure; refund-to-original-method only.
- Token/credential lifecycle and least-privilege scope on the payment processor.
- Re-audit triggers: processor or Zendesk API/schema change, any wrong-refund incident, error rate rise, volume growth, or any spend-cap hit.

**Proposed workflow name:** `prod-zendesk-refund-autoapprove-v1.0`.

---

## 2. Nightly sync of CRM contacts into the marketing database

**Verdict: Approve — conditional.** One-way sync with CRM as the source of truth for contact identity and consent, field-allowlisted, idempotent, with a dry-run diff pilot before any write.

### Scoring rationale (assumptions to measure in pilot)
- **Value 4** — removes nightly manual export/import and avoids stale contact lists. Hours unmeasured.
- **Data criticality 4** — contact PII and marketing consent/suppression state. Wrong data means unlawful marketing contact, privacy complaints, or overwriting CRM truth.
- **Dependency risk 3** — two systems, API auth, rate limits, schema drift. Nightly batch is tolerant of short outages if it resumes from a checkpoint.
- **Scale risk 2** — incremental upsert keyed by CRM contact ID scales linearly; the main 100x concern is rate limits and batch duration.

### Approved scope (positive contract)
- **Direction:** CRM → marketing DB only. Marketing DB never writes back to CRM.
- **Source of truth:** CRM owns identity and consent; marketing DB is derived. Conflicts resolve to CRM.
- **Fields:** explicit allowlist only (CRM contact ID, name/email as agreed, consent/suppression flags, last-modified timestamp). No free-text notes or unrelated PII.
- **Records:** only contacts with a recorded lawful basis/consent state; suppressed or unsubscribed contacts are synced as suppression, never dropped silently and never re-added as marketable.
- **Deletions:** CRM deletions propagate per the retention policy (tombstone or delete) in the same or next run; the marketing DB must not retain orphaned contacts.
- **Incremental:** high-water mark on CRM `last_modified` (plus a scheduled full reconcile); keyed by CRM contact ID; upsert is idempotent; reruns produce no duplicates.
- **Pilot:** 1–2 weeks of dry-run diff (count, field sample, deletion/suppression set, duplicate check) reviewed by the owner before enabling writes.

### Workflow shape (standard stages)
Trigger (nightly schedule) → validation (auth, schema version, high-water mark) → normalization (field mapping, email/phone normalization, consent mapping) → logic (diff against marketing DB, build upsert/suppress/delete set) → external action (batched idempotent upserts in dependency order) → result validation (row counts and checksums match the diff) → logging (run ID, counts by category, errors, duration) → error branch (partial failure stops the batch, checkpoints position, alerts; bounded retries with backoff on rate limits) → fallback (pause schedule, manual CSV runbook, restore last-good snapshot) → completion (reconciliation report to owner).

- **Idempotency:** upsert on CRM contact ID with deterministic content hash; run-level log prevents double-applying a batch; deletes are idempotent.
- **Bounded retries:** per-batch retries bounded (e.g. 3) with backoff, respecting API rate limits; no unbounded retry; a run that cannot complete alerts rather than looping.
- **Required tests before go-live:** happy path, invalid/malformed contact row, CRM or marketing-DB dependency failure, duplicate event/rerun, fallback/restore, scale sanity at projected volume (and a 10x synthetic check).

### Owner
- **Accountable owner:** Marketing Operations / RevOps lead (data steward) — owns field allowlist, consent mapping, pilot acceptance.
- **CRM Admin:** owns source-of-truth schema and access.
- **Privacy/Security review:** required sign-off on lawful basis, retention and field list before live writes.
- **Engineer:** maintains the integration and runbook.

### Fallback path
- Pause the nightly schedule; marketing DB remains at last-good state.
- Manual runbook: export from CRM and load through the reviewed script (or previously documented CSV process).
- Restore last-good snapshot if a bad run wrote incorrect data; re-run the reconcile after fix.
- Kill switch: disable the schedule and revoke the sync token (least-privilege, rotate on schedule and on exit of the owner).

### Risks worth guarding
- Consent/ lawful-basis errors → unlawful marketing contact (privacy regulation exposure).
- Unsubscribe/suppression not propagated, or a suppressed contact re-created from CRM.
- Overwriting newer marketing-side attributes — only allowlisted fields, CRM authority.
- Deletion propagation gaps leaving PII behind; confirm retention policy.
- Duplicate contacts from email/phone normalization changes or key changes.
- Rate limits / partial batch failure leaving half-synced state — checkpoints and validation counts.
- Schema drift on either side — version the mapping and alert on unexpected fields.
- Credential lifecycle and least privilege (no CRM write scope).
- Re-audit triggers: CRM or marketing DB schema/API change, consent policy change, error or duplicate rate rise, volume growth.

**Proposed workflow name:** `prod-crm-marketingdb-contact-sync-v1.0`.

---

## 3. Auto-delete accounts inactive for 90 days

**Verdict: Reject as proposed.** Accept a redesigned flow in a separate request: automate only flagging and notification; deletion becomes soft-deactivate, then a grace period, then human-approved hard deletion with exclusion checks.

### Scoring rationale
- **Value 3** — housekeeping value, but unmeasured and weaker than the cost of a wrong deletion.
- **Data criticality 5** — hard delete of customer/account data is irreversible and can breach contractual, tax/accounting, legal-hold or data-retention obligations.
- **Dependency risk 3** — account/log-in data alone is an unreliable activity signal.
- **Scale risk 5** — at 100x volume a predicate or join bug deletes a large batch at once, with no realistic rollback.

### Why reject
- **"Inactive for 90 days" is an unreliable predicate.** It can misfire on seasonal users, dormant paying accounts, shared or organisation accounts, users blocked by SSO/login bugs, users who transact without logging in, or accounts under legal hold.
- **The action is destructive and irreversible.** A hard delete is not recoverable by a kill switch; backup restore is slow, may be incomplete (backups expire), and cannot recover data deleted from all replicas.
- **Legal/retention conflict.** "Inactive" is not a lawful deletion basis; retention schedules and contract notice periods must be checked first. 90 days is short and was not justified.
- **No safe fallback exists today** — there is no tested restore drill and no reactivation path. Under the governance rule, an approved automation needs a fallback path before anything ships; this one has none.

### What would be accepted instead (redesign path)
1. Automate **flagging only**: run a report of accounts with no qualifying activity for 90 days, with exclusions (paid/active contract, open tickets/disputes, legal hold, organisation owners, accounts with recent support contact). Human reviews the list.
2. **Notify** account owners with a stated grace period (e.g. 30–60 days), offering export and reactivation.
3. **Soft-deactivate** (disable, retain data, reversible) instead of delete; record reason and timestamp.
4. **Hard delete only** after: documented retention/legal sign-off, exclusion rules, tested backup restore drill with recovery-time evidence, and per-batch human approval. Deletion runs as a separate, audited workflow with its own kill switch and dry-run.

### Owner
- **Accountable owner:** Data Governance / Privacy Lead.
- **Account Lifecycle Product Owner:** defines "inactive", exclusions, notice period and reactivation.
- **Legal/Compliance:** retention and legal-hold review.
- **Engineer / DBA:** only implements the approved redesign; must provide backup restore evidence before any deletion.

### Fallback path (for the redesign, not the current request)
- Soft-deactivate is reversible; restore from latest verified backup for any hard-delete error (must be drill-tested before enabling).
- Support recovery queue and manual reactivation; kill switch stops the job and the notification run.
- For the request as written: no acceptable fallback exists — that is part of the rejection.

### Risks worth guarding (if redesigned)
- Wrong activity predicate or missing data source (login-only signal).
- Deleting organisation/shared accounts or accounts with financial/legal records.
- Deleting accounts under legal hold or active dispute.
- Backups that cannot actually restore the deleted records.
- Notice not received or too short; no export path.
- Re-audit triggers: change in activity data source, retention policy, any false-positive flag, or any restore drill failure.

**Proposed workflow name (redesign only):** `prod-account-lifecycle-deactivation-v1.0` (flag/notify/soft-deactivate); hard deletion held until separately approved.

---

## Cross-cutting requirements before any approval is marked done

- **Documentation:** runbook, positive eligibility contract, owner, kill switch, fallback, rollback, and change log exist before go-live for requests 1 and 2.
- **Testing baseline:** happy path, invalid input, dependency failure, duplicate event, fallback/recovery, scale sanity check — passed and recorded for each workflow.
- **Integration governance:** source-of-truth ownership, least-privilege auth/token lifecycle and rotation, rate-limit handling, write-back permissions (CRM sync read-only on CRM; refund processor scoped to refunds only).
- **Monitoring:** decision/action logs with run or request IDs, error-rate and volume alerts, bounded retries, no blind retry loops.
- **Re-audit:** approval is not permanent — re-review on upstream API/schema change, error-rate rise, volume growth, or any incident.

## Decision summary

| Request | Verdict | Owner | Fallback | Next step |
|---------|---------|-------|----------|-----------|
| 1. Auto-approve refunds < $50 | Partial automation — pilot (shadow, then capped live) | Support Operations Lead (Finance Ops for cap) | Kill switch → human Zendesk queue; Finance dispute process | Define eligibility allowlist and spend cap with Finance; shadow pilot |
| 2. Nightly CRM → marketing DB sync | Approve — conditional (one-way, allowlisted, dry-run first) | Marketing Ops / RevOps | Pause schedule; manual runbook; last-good snapshot restore | Privacy sign-off on field/consent list; dry-run diff pilot |
| 3. Auto-delete inactive accounts (90d) | Reject as proposed | Data Governance / Privacy Lead | None acceptable today; redesign uses soft-deactivate + restore | Re-request with flag/notify/soft-deactivate redesign, exclusions and restore-drill evidence |
