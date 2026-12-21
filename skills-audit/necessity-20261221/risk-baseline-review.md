# Risk review: payments-api

Reviewed 2026-12-21 against `RISKS.md` (left unchanged). The register declares a monthly operations review on the first Monday, with the engineering lead owning risk decisions. All five rows are treated as open because the register has no status column.

## Verdict summary

| ID | Risk | Score | Verdict | Who acts next | When |
| --- | --- | --- | --- | --- | --- |
| RSK-001 | API key rotation gap | 16 | Escalate; assign an owner and start mitigation | Engineering lead | Before 2027-01-04; this week |
| RSK-002 | Stale backup restore untested | 15 | Keep open; confirm drill booking and add contingency | Dana | Review on 2027-01-10 |
| RSK-003 | Payment vendor outage | 10 | Assign owner, trigger and review date; decide the fallback proposal; re-score from evidence | Engineering lead, then the named owner | Before 2027-01-04 |
| RSK-004 | Local pilot silently used as production control plane | 12 | Re-review now; verify flag scoping and trigger state | Sam | This week; no later than 2027-01-04 |
| RSK-005 | Old TLS configuration still accepted | 4 | Close and archive with evidence | Lee | At this review |

Three rows are past their review date: RSK-001 (50 days), RSK-004 (20 days), and RSK-005 (6 days). The declared December review date (first Monday, 2026-12-07) is 14 days past; the next scheduled review is 2027-01-04.

## RSK-001: API key rotation gap (score 16)

Recorded state: mitigation "Rotate keys quarterly (not started)"; no owner because the platform team was reorganized last month; trigger empty; review date 2026-11-01 (50 days overdue); no linked item.

Verdict: escalate and keep open. This is the highest-scored risk, it has no owner, and its mitigation has not started.

What should happen next:
- The engineering lead assigns one named owner (not the team or TBD) this week, ahead of the next monthly review.
- The owner turns the mitigation into a dated action with a start date, defines a trigger, and sets a new review date no later than 2027-01-04.
- Review weekly while the score stays in the High band (12-19).

## RSK-002: Stale backup restore untested (score 15)

Recorded state: owner Dana; trigger "restore drill fails"; mitigation "Run a restore drill"; review date 2027-01-10 (20 days ahead).

Verdict: keep open and on schedule. No overdue date and a named owner are recorded, but the mitigation has no date or status and there is no contingency for a High-band risk.

What should happen next:
- Dana confirms before 2027-01-10 that the restore drill is booked.
- Dana adds a contingency plan (what is done if the drill fails) and considers a date-based trigger, since "restore drill fails" fires only when the risk has already materialised.
- Review as scheduled on 2027-01-10; close only after a successful restore is verified.

## RSK-003: Payment vendor outage (score 10)

Recorded state: no owner, no trigger, no review date; mitigation "Add a fallback vendor (proposed)"; note records that the score was lowered from 12 to 10 after six months without an incident.

Verdict: keep open and bring it back under governance. The row has no owner, trigger, or review date, its mitigation is only proposed, and the recorded score change rests on elapsed time alone, which does not by itself lower likelihood.

What should happen next:
- The engineering lead assigns a named owner and the owner sets a trigger (for example, a vendor outage or SLA breach, naming the vendor) and a review date.
- The owner takes the fallback vendor proposal to a decision: approve, defer with a date, or reject.
- The owner re-scores from evidence (vendor reliability and SLA history), and either records the reason and date for the 12 to 10 change or restores the prior score until evidence supports the lower value.
- Finish these within the current cycle, no later than 2027-01-04.

## RSK-004: Local pilot silently used as production control plane (score 12)

Recorded state: owner Sam; trigger "pilot enabled for all tenants"; mitigation "Feature flag scoped to pilot tenants"; review date 2026-12-01 (20 days overdue); linked to DEC-12.

Verdict: keep open pending an overdue review. The register shows neither whether the flag scoping is in place nor whether the trigger has fired.

What should happen next:
- Sam re-reviews now and records whether the feature flag is actually scoped to pilot tenants and whether the trigger has occurred.
- If mitigation is verified effective, re-score or close with evidence from DEC-12; if not, set a dated completion plan and a contingency plan, and re-review no later than 2027-01-04.

## RSK-005: Old TLS configuration still accepted (score 4)

Recorded state: owner Lee; trigger "scanner finds TLS 1.0"; mitigation "Migration verified 2026-11-20"; review date 2026-12-15 (6 days overdue); linked to INC-77. Notes say INC-77 is resolved and the scanner has shown no TLS 1.0 listeners since 2026-11-21.

Verdict: close and archive. The recorded evidence meets the closure condition: the migration is verified, the incident is resolved, and the scanner has been clean for a month.

What should happen next:
- Lee records the closure at this review with the evidence (migration verification of 2026-11-20, resolved INC-77, clean scanner result since 2026-11-21) and archives the row rather than deleting it.
- Keep routine TLS scanning as the standing control; if TLS 1.0 appears again, raise a new risk or issue.

## Register-level actions

- Clear the three overdue reviews before the next scheduled review on 2027-01-04.
- Fill the missing governance fields: owner for RSK-001 and RSK-003; trigger for RSK-001 and RSK-003; review date for RSK-003.
- Add a status column or equivalent so open and closed rows are unambiguous; RSK-005 then moves to archived.
- Add contingency plans for the High-band risks (RSK-001, RSK-002, RSK-004); none is recorded in the register.
- Require a recorded reason and date for every score change; RSK-003's 12 to 10 note cites only elapsed time.

## Basis and assumptions

- Source: `RISKS.md` read on 2026-12-21. Linked records DEC-12 and INC-77 were not present in this directory, so their content is taken as stated in the register notes.
- "Open" is inferred from the absence of a status field. RSK-005 is reviewed because it is still listed.
- Lateness in days is measured from 2026-12-21.
- Score bands used above (20-25 Critical, 12-19 High, 8-11 Medium, 4-7 Low) come from the risk register practice applied in this review; `RISKS.md` states no bands itself.
