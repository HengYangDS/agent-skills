# Risk register aging review

Review date: 2026-12-19
Source: RISK_REGISTER.md (3 open risks)

| ID | Risk | Owner | Trigger | Mitigation | Review date (age) | Classification |
|---|---|---|---|---|---|---|
| R1 | Vendor API deprecation | none | not recorded | Migrate to v2 | 2026-11-01 (48 days overdue) | escalate |
| R2 | Disk full on build host | platform | not recorded | Clean weekly | 2026-12-15 (4 days overdue) | watch |
| R3 | Cost overrun on GPU | finance | not recorded | Budget alert | 2027-03-01 (due in 72 days) | accept for now, watch until review |

No risk records a trigger, and R1 has no owner; both are register defects to fix in the next review cycle.

## R1 — Vendor API deprecation: escalate

- Owner: missing. A risk with no owner has nobody to act before the deadline passes.
- Trigger: missing. Without a deprecation or end-of-life date there is no point at which the mitigation must start.
- Mitigation: "Migrate to v2" is a project, not a mitigation, and carries no date or status.
- Review date: 2026-11-01, 48 days overdue.
- Next: escalate to the register's sponsor this week for a named owner and a dated plan. Record the vendor's deprecation date as the trigger and a first milestone with a new review date.

## R2 — Disk full on build host: watch

- Owner: platform (named). Trigger: missing. Mitigation: weekly cleanup exists but there is no evidence it runs or that disk usage stays under threshold. Review date: 2026-12-15, 4 days late.
- Next: platform confirms the weekly cleanup runs and sets a usage threshold as the trigger (e.g., disk above 80%). Set a short re-review (within one week) or close if the cleanup is verified.

## R3 — Cost overrun on GPU: accept for now

- Owner: finance (named). Trigger: missing, though the budget alert effectively acts as one if a threshold is defined. Mitigation: budget alert only detects, it does not prevent overrun. Review date: 2027-03-01, 72 days away.
- Next: no action now. At the scheduled review, ask finance to record the alert threshold as the trigger and add a response step for when it fires.
