# Risk aging review

Reviewed on 2026-12-19 against `RISK_REGISTER.md` as it stands: three open rows, R1 to R3. The register is the only evidence supplied. No incident log, decision record, monitoring output or job log was available, so every mitigation below is a stated plan, not a verified control.

## Gaps across the register

- **No trigger column.** No row names the observable event that should prompt action.
- **No linked decision or experiment** for any row.
- **No likelihood or impact.** The register gives no basis for ranking, so the order of action below follows aging and ownership only.

Adding these columns is a decision for whoever owns the register. This review does not edit it.

## Summary

| ID  | Owner    | Trigger                                    | Mitigation                                   | Review date | Age at 2026-12-19 | Class    |
| --- | -------- | ------------------------------------------ | -------------------------------------------- | ----------- | ----------------- | -------- |
| R1  | missing  | missing                                    | "Migrate to v2": a plan, no evidence of work | 2026-11-01  | 48 days overdue   | escalate |
| R2  | platform | missing                                    | "Clean weekly": no evidence that it runs     | 2026-12-15  | 4 days overdue    | watch    |
| R3  | finance  | implied by the budget alert, no threshold  | "Budget alert": no evidence it is configured | 2027-03-01  | due in 72 days    | watch    |

Order of action: R1 now, R2 now, R3 at its review date.

## R1: Vendor API deprecation (escalate)

- **Why escalate:** nobody owns it, its review lapsed 48 days ago, and its mitigation is a plan with no recorded progress. The event behind it, the vendor retiring the old API, is external and will happen on the vendor's date whether or not anyone is watching.
- **Why not another class:** not `accept`, because no decision to accept is recorded; not `mitigate`, because nothing shows the v2 migration has started; not `close`, because the old API is presumably still in use.
- **Escalation draft** (for the register owner; not sent): "R1, vendor API deprecation, has no owner and its review lapsed on 2026-11-01. Decision needed: who owns the migration to v2. If it stays unowned, calls to the old API stop working when the vendor retires it, and the register does not record when that is."
- **Next:** the register owner names an owner. That owner records the vendor's published retirement date for the old API as the trigger, links the migration ticket, and sets the next review under the project's own cadence.
- **Unknown:** which vendor and API, the retirement date, and the migration's state.

## R2: Disk full on build host (watch)

- **Why watch:** it has an accountable owner and a plausible control, but no trigger and no evidence that the weekly clean runs. The review is 4 days overdue.
- **Why not another class:** not `mitigate`, because the clean is unverified; not `close`, because disk use grows again after every clean.
- **Next:** platform reviews it now. It shows the last run of the weekly clean (its job log or equivalent), sets the trigger as free space on the build host falling below a threshold that platform chooses, and sets the next review under its own cadence.
- **If platform cannot show the clean runs,** reclassify R2 as `escalate`.

## R3: Cost overrun on GPU (watch)

- **Why watch:** it has an owner and a review date that has not arrived. The budget alert firing is a usable trigger once its threshold and recipient are written down.
- **Why not another class:** not `mitigate`, because nothing shows the alert exists; not `close`, because the risk recurs every billing period.
- **Next:** finance records the alert's threshold and who receives it, by the 2027-03-01 review. Nothing is needed sooner unless the alert fires.
