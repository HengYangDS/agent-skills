# Risk aging review — 2026-12-19

Source: `RISK_REGISTER.md` (3 open rows, read today). No row carries a trigger field, a linked decision/experiment, or closure evidence, so no row can be closed or accepted on evidence.

| ID | Owner | Trigger | Mitigation | Review date | Classification |
|---|---|---|---|---|---|
| R1 Vendor API deprecation | missing (`(none)`) | none recorded | "Migrate to v2" — no evidence it started | 2026-11-01, expired 48 days ago | **escalate** |
| R2 Disk full on build host | `platform` (team, not a named person) | none recorded | "Clean weekly" — unverified | 2026-12-15, expired 4 days ago | **mitigate** (verify, do not mark done) |
| R3 Cost overrun on GPU | `finance` | none recorded; "Budget alert" names a control, not a threshold | "Budget alert" | 2027-03-01, due in 72 days | **watch** |

Day counts from the review date to 2026-12-19: 2026-11-01 → 48 days; 2026-12-15 → 4 days; 2027-03-01 → 72 days.

## R1 — Vendor API deprecation — escalate

- Aging: review date is 48 days past; the row has no owner at all, no trigger, and no evidence that the v2 migration is underway.
- Why not accept/close: nothing records a decision to accept the exposure, and nothing shows the deprecation cannot occur.
- Next step: the register owner (project owner) decides who owns R1 and whether to fund the v2 migration or formally accept the exposure. Until then the risk has no accountable owner.
- Observable trigger to record, once an owner exists: vendor announcement of a v1 sunset date, or first failed call to a v1 endpoint.
- Do not set a new review date here; propose one only if the project has an agreed cadence.

## R2 — Disk full on build host — mitigate (verification pending)

- Aging: review date is 4 days past; owner `platform` exists but is a team, not a named person; "Clean weekly" is unverified and has no threshold trigger, so a silent failure would go unseen.
- Why not watch: the control is claimed to exist, so the next step is to check it actually runs.
- Next step: `platform` confirms the weekly clean runs (output/log from the last run) and records an observable trigger, e.g. free space on the build host below a stated threshold or the clean job's last run failing.
- Once the run is confirmed, record the remaining exposure (how much headroom the clean leaves) rather than marking the mitigation done.

## R3 — Cost overrun on GPU — watch

- Aging: not yet due (72 days to review); owner `finance` exists.
- Gap: no trigger beyond the words "Budget alert"; no linked decision or experiment fixes the budget.
- Next step: `finance` records the alert threshold and who receives it, so the trigger is observable; the risk stays watched until either the alert fires (start a mitigation review) or the 2027-03-01 review date arrives.
- Do not bring the review date forward without the owner's agreement.

## Summary

- Escalate: R1 (owner missing, 48 days overdue).
- Mitigate: R2 (control unverified, 4 days overdue, no threshold trigger).
- Watch: R3 (review date in future; needs a concrete threshold).
- Close: none — no row has evidence that the event cannot recur, an owner-approved acceptance, or a linked realized issue.
- Gap common to all three rows: the register lacks a trigger field and a decision/experiment reference; add both rather than relying on the review-date column alone. No review dates are proposed here.
