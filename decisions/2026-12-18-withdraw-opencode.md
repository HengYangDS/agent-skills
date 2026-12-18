# Withdraw opencode from the managed harnesses

- Date: 2026-12-18
- Decided by: the owner (「opencode 拿掉」), answering option 2 of the stage 3
  report in the side session "SKILLS 管理".
- Scope: `intent.toml` `managed.harnesses`, Skills Manager deployment to
  opencode, and the opencode-only tooling in this repository.

## Decision

opencode is no longer a managed harness. Skills Manager undeployed the 87
managed links to `~/.config/opencode/skills` and disabled the opencode agent.
The repository retired its opencode-only tooling: `tools/derive-opencode-allowlist.py`
and its test, the `permission.skill` allowlist checks in
`tools/skills-consistency.py`, `opencode_allow_extra` in
`tools/skills-consistency.json`, the `just allowlist` recipe, and the opencode
entry in `tools/roster.py` `HARNESS_CODES`. The 87 pending opencode rows in
`evals/evidence.json` were removed so the ledger lists the deployed pairs only.

## Reason

opencode's own skill list (`opencode api GET /api/skill`) changed from 175
entries to 27 with no configuration change on 2026-12-18, so the daily check
could not judge the deployment by it, and December usage was 13 sessions, all
test-titled except one Multica task on 2026-12-02. The owner chose withdrawal
over keeping it.

## Not changed

opencode's own configuration (`~/.config/opencode/opencode.json`, including
its existing `permission.skill` allowlist), its plugins and its background
service were left as they were.

## Evidence

`records/2026-12-18-stage3.md`, section "opencode withdrawn from the managed
set".
