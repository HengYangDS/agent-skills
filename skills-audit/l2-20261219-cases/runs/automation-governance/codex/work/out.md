# Automation decisions — 19 December 2026

These are scope decisions, not production sign-off. Scores are qualitative estimates for the original requests. High savings and scalability favor automation; high data criticality and dependency risk favor tighter controls. Volumes, handling times and system limits are unverified.

| Request                                     | Recurring time savings | Data criticality | External dependency risk | Scalability (1× to 100×) | Verdict            | Accountable owner         |
| ------------------------------------------- | ---------------------- | ---------------- | ------------------------ | ------------------------ | ------------------ | ------------------------- |
| Zendesk refunds under $50                   | Medium                 | High             | High                     | Medium                   | Partial automation | Support Operations Lead   |
| Nightly CRM → marketing database            | High                   | High             | Medium                   | High                     | Pilot              | Marketing Operations Lead |
| Delete accounts after 90 days of inactivity | Low                    | High             | High                     | Low                      | Reject             | Account Lifecycle Lead    |

## 1. Refunds: automate screening, keep approval human

Checking each ticket saves lookup time, but a per-request cap misses split claims and duplicate tickets. At higher volume, losses can accumulate faster than reviewers can spot a pattern.

- **Scope:** Assuming USD, flag only amounts greater than zero and strictly below $50. Match the requester to the order and check the payment ledger for refundable balance, prior claims and disputes. An authorized agent approves or declines every refund. The automation can annotate tickets, not move money.
- **Safeguards:** Keep one review record per payment and refund request across ticket retries. Flag repeated claims by customer or order. Recheck the ledger before issuing a refund.
- **Fallback:** If the ledger is unavailable or records disagree, route the ticket to manual review. Finance reconciles uncertain payments before anyone tries again.

## 2. Contact sync: pilot one audience with sending disabled

Nightly copying is repetitive and can scale in batches. A faulty mapping or stale permission, however, could make an entire audience eligible for unwanted messages.

- **Scope:** Stage only approved fields for one audience. The CRM owns contact details. Require current marketing permission and honor opt-outs from either system. Missing or conflicting permission blocks inclusion.
- **Safeguards:** Insert or update by stable CRM ID and source version. Quarantine identity conflicts. Reconcile IDs, field values and suppressions against the source before publishing. Recheck eligibility before sending.
- **Fallback:** On mismatch or partial failure, stop publication and hold affected sends. Preserve new opt-outs. Marketing Operations corrects the mapping or records and replays from the last verified checkpoint.
- **Expansion gate:** Require a clean nightly run and an identical replay with zero duplicate contacts, unexplained differences or suppressed contacts marked eligible. The owner must sign off before expansion.

## 3. Inactive accounts: reject automatic deletion

Ninety days without a recorded login is a review signal, not proof of abandonment. A missing activity feed could turn a routine cleanup into mass data loss. Checking subscriptions, shared resources and retention obligations remains the costly part.

- **Alternative:** Use a read-only candidate list. Review actual usage, including API activity, paid access, shared ownership and legal holds. Give affected users notice and a recovery window under an approved retention policy. Require human authorization and a fresh eligibility check before any irreversible action.
- **Fallback:** If evidence is incomplete or activity resumes, preserve the account and refer the case to the owner. If a mistaken deletion is reported, halt cleanup and escalate to incident response; recovery is not guaranteed.

## Conditions for any permitted automation

Each owner must document the workflow version, field ownership, access and credential rotation, rate limits, stop procedure and recovery steps. Log decisions and verified outcomes by reference, without contact or payment details. Retry only transient failures, at most twice with backoff, using the same operation key. Reconcile uncertain writes first; on exhaustion, alert the owner and use the fallback.

Before rollout, test normal and invalid inputs, dependency outages, duplicate events, recovery and 1× to 100× load. Reassess after API, schema or policy changes, rising errors or material volume growth.
