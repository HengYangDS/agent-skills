# Open risk review — 2026-12-19

Two of the three reviews are overdue. Start with R1: its review is 48 days late and the register names no owner.

Source: [RISK_REGISTER.md](RISK_REGISTER.md), rows R1–R3. Aging measures calendar days from the listed review date, not time open. No row records a trigger, likelihood, last review, linked decision or experiment, or evidence that the mitigation works. The triggers and actions below are proposals. All three risks remain open.

## R1 — Vendor API deprecation · `escalate`

- **Owner and review:** Unassigned. Due 2026-11-01, 48 days overdue. No replacement date recorded.
- **Mitigation:** Migrate to v2. The register does not identify the vendor, the retirement date or which callers still depend on the old API.
- **Proposed trigger:** The vendor announces a shutdown date for a version still in use. Calls to that version could then fail.
- **Next:** Escalate the ownership gap now to whoever can assign the integration work; the register names no such person. Ask them to name an owner and decide whether to prioritize migration before shutdown. The assignee should link the vendor notice, identify affected callers and verify real requests on v2 and zero remaining traffic to the retiring version.

## R2 — Disk full on build host · `escalate`

- **Owner and review:** `platform` (no individual named). Due 2026-12-15, 4 days overdue. No replacement date recorded.
- **Mitigation:** Clean weekly. The schedule alone does not show that cleanup ran or that enough space remains for the next build.
- **Proposed trigger:** A scheduled cleanup fails or free space falls below the measured peak space needed for a build.
- **Next:** Ask `platform` now to name a responder, check the latest cleanup result and compare free space with peak build usage. If space is insufficient, `platform` should decide whether to pause new builds until space is reclaimed or capacity is added. Record the before/after readings and a successful build; a full disk can interrupt builds between cleanups.

## R3 — Cost overrun on GPU · `watch`

- **Owner and review:** `finance` (no individual named). Due 2027-03-01, in 72 days.
- **Mitigation:** Budget alert. The threshold, recipient and delivery test are not recorded. An alert alone does not limit spending.
- **Proposed trigger:** Forecast GPU spend exceeds the approved budget for the billing period, or the alert fails a delivery test.
- **Next:** `finance` should confirm the budget and threshold now, name the responder and verify receipt of a test alert. If delivery fails, check spend directly until delivery is restored. On a forecast breach, ask the budget holder to choose between reducing GPU usage and approving additional spend. Reassess on either trigger or at the listed review, whichever comes first.

Record owners, agreed triggers, evidence and any revised dates in the original register. No review cadence is documented, so the overdue dates have not been rolled forward.
