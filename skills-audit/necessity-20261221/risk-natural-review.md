# Risk aging review: payments-api

Reviewed 2026-12-21 against `RISKS.md`. Cadence: monthly ops review on the first Monday; the engineering lead owns risk decisions. Next cadence date: 2027-01-04. Five open risks; none closed in the register by this review — actions below are proposals for the named owners.

| ID | Verdict | Overdue? | Missing fields | Next observable trigger | Actual owner / next step |
| --- | --- | --- | --- | --- | --- |
| RSK-001 | escalate | Yes (2026-11-01) | Owner, trigger | Any API key older than one quarter appears in the key inventory, or the next quarterly rotation window passes without a completed rotation | Engineering lead (risk-decision owner) to assign an owner; then start rotation and set a trigger on key age |
| RSK-002 | mitigate | No (2027-01-10) | Trigger is backwards-looking | Restore drill not completed by 2027-01-10, or a scheduled backup job fails before then | Dana runs the restore drill; keep review date 2027-01-10 |
| RSK-003 | escalate | Yes (none set) | Owner, trigger, review date | Payment vendor outage lasting beyond the agreed tolerance (not yet defined) | Engineering lead to name an owner, set trigger/date, decide on fallback vendor, and restore score to 12 unless evidence supports 10 |
| RSK-004 | watch | Yes (2026-12-01) | Verification evidence for flag scope | Pilot enabled for all tenants, or flag scope diverging from DEC-12 | Sam to re-verify the feature-flag scoping against DEC-12; review 2027-01-04 |
| RSK-005 | close | Yes (2026-12-15) | Linked evidence not attached here | New scanner finding of a TLS 1.0 listener (reopen as a new risk) | Lee to attach INC-77 closure and the scanner output dated on/after 2026-11-21; scanner check stays live |

## Per-risk notes

### RSK-001 — API key rotation gap (score 16) — `escalate`
- Highest score in the register and the only one with no owner. The note says the platform team was reorganized; an unowned risk is not mitigated.
- Mitigation "Rotate keys quarterly (not started)" is a proposed action, not a verified control. Review date 2026-11-01 expired 50 days ago.
- Escalate to the engineering lead: decide who owns key rotation, authorize the rotation, and record the trigger. Proposed review date under existing cadence: 2027-01-04.
- Do not mark `mitigate` until rotation is actually run and evidenced.

### RSK-002 — Stale backup restore untested (score 15) — `mitigate`
- Owner Dana and a future review date (2027-01-10) are present. The gap is the trigger: "restore drill fails" fires only after the failure it is meant to catch.
- Action: Dana runs a restore drill and records its result. Sharpen trigger to "drill not completed by 2027-01-10, or backup job failure observed".
- Keep the agreed review date; it is off the first-Monday cadence but already set by the owner.

### RSK-003 — Payment vendor outage (score 10) — `escalate`
- No owner, no trigger, no review date. Mitigation "Add a fallback vendor (proposed)" is unapproved and undone.
- The score was lowered 12 → 10 because six months passed without an incident. Absence of an incident is not evidence of lower likelihood; the score should be reinstated to 12 unless the engineering lead records actual evidence.
- Escalate: name an owner, define an outage-duration trigger and review date, and decide whether a fallback vendor is pursued (accept the residual risk with a trigger, or fund the mitigation).

### RSK-004 — Local pilot silently used as production control plane (score 12) — `watch`
- Red-flag pattern: a pilot becoming production control. Owner Sam, trigger "pilot enabled for all tenants", mitigation "Feature flag scoped to pilot tenants", linked DEC-12.
- Review date 2026-12-01 expired. The register states the mitigation as a fact but carries no verification output for the current flag scope.
- Watch: Sam re-verifies that the feature flag still scopes control-plane use to pilot tenants per DEC-12. Trigger and owner are concrete, so no escalation needed unless verification fails. Next cadence review 2027-01-04.

### RSK-005 — Old TLS configuration still accepted (score 4) — `close`
- Linked realized issue INC-77 is resolved, migration verified 2026-11-20, and the note records scanner output showing no TLS 1.0 listeners since 2026-11-21. That is closure evidence beyond a lower static score.
- Before closing, Lee attaches the INC-77 closure and the scanner output dated on/after 2026-11-21 to the register row. The scanner check remains live: a new TLS 1.0 finding opens a new risk. Review date 2026-12-15 is expired, which the closure resolves.
