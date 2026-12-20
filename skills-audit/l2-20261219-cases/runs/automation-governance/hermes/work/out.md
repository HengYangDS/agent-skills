# Automation governance decisions

Date: 2026-12-19. Scope: three requests submitted for approval. Each is scored 1–5 on the four governance dimensions (recurring time saved, data criticality, external dependency risk, scalability 1x→100x). Nothing ships on this document alone: each approval below names the conditions that must be met before the automation is marked done.

## Verdicts at a glance

| # | Request | Verdict | Owner (accountable / build) |
| --- | --- | --- | --- |
| 1 | Auto-approve Zendesk refunds < $50 | **Pilot** — narrow segment, human-reviewed exceptions | Support Ops Lead / Zendesk admin |
| 2 | Nightly CRM → marketing DB contact sync | **Approve with conditions** — start as one-segment pilot | RevOps (data owner) / Marketing Ops engineer |
| 3 | Auto-delete accounts inactive 90 days | **Reject as proposed** — accept partial automation: flag, warn, deactivate; purge stays human-approved | Data Protection Lead / Platform engineer |

## 1. Auto-approve refunds under $50 in Zendesk — PILOT

**Scores.** Time saved 4 (high ticket volume assumed, unmeasured), data criticality 4 (money out), dependency risk 3 (Zendesk + payment processor), scalability 4.

**Why not approve outright.** Refunds move money and are the single most abused support action. "Under $50" is a per-ticket rule; an abuser can split an order across tickets, and a mis-keyed order or currency (a $50 threshold in the wrong currency) turns a small refund into a large one. The rule as written has no cap, no dedupe and no exclusion list. But the clean cases are genuinely routine, so the value is real — this is the textbook case for automating the safe segment and keeping a human on the rest.

**What the pilot automates.** Auto-approve only when all of the following hold:
- refund amount ≤ $50 in the order's currency, and the order is verified against the payment processor, not typed by the agent;
- the customer has received at most one auto-refund in the last 90 days (cumulative cap: $100 per customer per 90 days);
- the ticket is not flagged fraud/chargeback/legal, and the requester is the order's purchaser;
- a daily cap on total auto-refund value (e.g. $2,000/day) is not reached.

Everything else goes to the existing manual queue. Run for 4 weeks on one queue, with a 10% human sample review of auto-approvals and a daily finance reconciliation.

**Owner.** Accountable: Support Ops Lead. Build and run: Zendesk admin (workflow), Finance controller signs the caps.

**Fallback.** A kill-switch flag in the workflow that routes all refunds to manual; if the processor or Zendesk API fails or times out, the ticket is left unapproved and queued for a human — never retried into a second refund. Manual macro remains the documented recovery path. Retries: at most 3 with backoff on transient errors only; a 4xx or an ambiguous payment response is never retried, it escalates.

**Guards worth building.**
- Idempotency key = ticket ID + order ID + amount; a second run on the same ticket returns the first result.
- Log every decision with inputs, rule version, approver (automation vs human) and processor transaction ID.
- Threshold changes and cap changes go through the same approval as the workflow, versioned as `PROD-ZENDESK-REFUND-AUTOAPPROVE-v1.0`.
- Test baseline before sign-off: happy path, invalid/over-threshold amount, duplicate event, processor failure, fallback to manual, and a 100x burst against the daily cap.

**Re-audit when.** Refund volume or average amount shifts >25%, processor or Zendesk API changes, any auto-refund is reversed or disputed, or the daily cap is hit twice in a month.

## 2. Nightly CRM → marketing database contact sync — APPROVE WITH CONDITIONS

**Scores.** Time saved 3 (replaces manual export), data criticality 4 (PII, consent state), dependency risk 3 (CRM API, marketing DB), scalability 5.

**Why approve.** It is a copy into a system the marketing team already owns, runs on a schedule, and is reversible from the CRM. The danger is not the sync mechanism but the data contract: a contact who unsubscribed or was deleted in the CRM must not reappear in the marketing database, and consent/suppression state must travel with the record. A naive "insert all CRM contacts nightly" does exactly that.

**Conditions.**
- Upsert keyed on CRM contact ID (never on email alone); deletions and unsubscribes in the CRM propagate as suppression in the marketing DB, and the sync refuses to re-add a suppressed address.
- Consent, source and timestamp are synced as fields and the marketing database enforces suppression on send, not only on import.
- Run order: trigger → validate schema/version → extract with a watermark (updated-since) → normalize → upsert → reconcile counts (source vs written vs suppressed) → log → alert on mismatch > threshold. Nightly run writes to a staging table first; the live table swaps only after reconciliation passes.
- PII never appears in logs; the sync identity has least-privilege scopes and a rotating credential with an owner.
- Start with one segment (e.g. one region or one lifecycle stage) for two weeks, then widen.

**Owner.** Accountable: RevOps (owns the CRM data and consent model). Build and run: Marketing Ops engineer. Legal/Privacy consulted on the consent fields.

**Fallback.** The last good snapshot stays live and is never truncated on failure; manual CSV export/import from the CRM is the documented recovery path. If the CRM API fails, the run aborts with no partial swap. Retries: 3 with backoff on transient errors; a schema mismatch or auth failure stops and alerts, it does not retry.

**Guards worth building.**
- Idempotent upsert; re-running the same night produces no duplicates or count change.
- Reconciliation report kept per run; drift in suppressed contacts is a hard failure, not a warning.
- Schema-change detection: a new or renamed CRM field stops the run until mapped.
- Test baseline: happy path, deleted/unsubscribed contact, duplicate event, CRM API failure, schema drift, 100x contact volume.

**Re-audit when.** CRM schema or API version changes, marketing DB changes its suppression logic, a privacy complaint or consent finding is raised, or contact volume grows by an order of magnitude.

## 3. Auto-delete accounts inactive for 90 days — REJECT AS PROPOSED; ACCEPT PARTIAL AUTOMATION

**Scores.** Time saved 2 (a purge is rare and cheap to run by hand), data criticality 5 (irreversible), dependency risk 2, scalability 3.

**Why reject.** Deletion is irreversible and the trigger is a proxy: "no login for 90 days" catches API-only integrations, service accounts, customers on seasonal use, and people locked out by a billing or auth problem — none of whom are abandoned. There is also no notice and no grace period, and backups would keep copies anyway, so the request does not achieve the erasure it implies. The time saved does not justify the risk of deleting a paying customer's data by mistake.

**What to approve instead (partial automation).** Automate the reversible half and keep the irreversible step behind a human:
1. Nightly job identifies accounts matching the inactivity rule and writes them to a review list with the reason (last login, last activity, account type).
2. Exclusions by default: accounts with an active subscription, open support ticket, API keys in use, or a legal/retention hold.
3. After 90 days inactive: notify the account owner by email, mark the account deactivated (reversible), and set a purge date 30 days out.
4. Purge runs only on a batch a person approves, with a per-account manifest, and is logged. Re-activation during the 30 days cancels the purge.

**Owner.** Accountable: Data Protection Lead (retention policy). Build and run: Platform engineer. Support Lead reviews the purge batch.

**Fallback.** Deactivation is reversible by a support action; the purge is the only irreversible step and it is not automated. If the review list job fails, nothing is deactivated and the previous state stands. Backups: state in the policy how long purged data persists in backups and when it is expired.

**Guards worth building.**
- "Inactive" is defined from activity records, not just login, and the definition is owned by the Data Protection Lead.
- Every purge batch has a manifest (account IDs, reason, approver, date) retained as evidence.
- Idempotent: an account already deactivated or purged is skipped; the job never deletes a record it did not itself flag.
- Test baseline: active user, API-only account, account with open ticket, user who returns during grace period, duplicate event, failed notification.

**Re-audit when.** Retention policy or applicable regulation changes, any purge is reversed or contested, or the inactivity definition changes.

## Cross-cutting requirements

- **Naming and versions.** Every workflow ships as `[ENV]-[SYSTEM]-[PROCESS]-[ACTION]-v[MAJOR.MINOR]` (e.g. `PROD-CRM-MARKETING-CONTACTSYNC-v1.0`); the live version is recorded in one place.
- **One structure.** Trigger → validation → normalization → logic → external action → result validation → logging → error branch → fallback → completion. An automation missing the error branch or fallback is not approved.
- **Re-audit is not optional.** Approval is not permanent; each workflow above lists the triggers that reopen the review.
- **Owner is a named role, not a team inbox.** Every approved automation has an accountable owner and a documented fallback before it is marked done.

## Open items before build

- Request 1: confirm ticket volume and current manual refund time (the time-savings score is assumed, not measured); Finance to set the daily cap.
- Request 2: confirm which consent/suppression fields the CRM exposes and which region is the pilot segment.
- Request 3: Data Protection Lead to write the inactivity definition and the backup retention period before the flagging job is built.
