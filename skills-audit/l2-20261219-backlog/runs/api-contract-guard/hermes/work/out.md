# /v1/orders compatibility plan: `total_cents` → `amount`, drop `legacy_id`

## Summary

- **Safe now**: add `amount` next to `total_cents` (same value, same integer minor-unit type), keep `legacy_id` in the response, mark both old fields deprecated in docs. Nothing any current consumer reads changes.
- **Cannot be taken back without a coordinated release**: any response that stops sending `total_cents` or `legacy_id`, or that changes the meaning/unit/type of a field in place. Once a consumer's parser drops a field it depended on, a mobile build already on devices cannot be yanked back; restoring the field requires shipping again.
- **Versioning choice**: stay on `/v1` and evolve additively. Do not cut a `/v2` for this. Use a per-field deprecation window with `Deprecation` / `Sunset` headers (RFC 9745 / 8594) and remove the two old fields only after each of the two consumers has confirmed it no longer reads them (and, for mobile, only after the oldest app build still allowed to call `/v1` has shipped). If a future change genuinely needs a break, that is when `/v2` is justified.

## Why not rename in place, and why not `/v2` now

A rename in place is two breaking changes: `total_cents` disappears and `amount` appears. Old clients either read `null`/missing (crash or wrong total, depending on the parser) or ignore the new field and keep reading a field that is gone. Adding `amount` and keeping `total_cents` is purely additive; clients that ignore unknown fields are unaffected, and clients that validate against a closed schema only see what they already saw.

A `/v2` would be safe but costs both consumers a simultaneous migration and a new deployment path, for a response that only has two field changes. Additive evolution on `/v1` lets each consumer move on its own schedule, which is the stated constraint.

## Facts and assumptions

Facts (given): the change is `total_cents` → `amount` and removal of `legacy_id`; consumers are a mobile app and a partner integration; both deploy on their own schedule.

Assumptions to confirm before any removal:
- `amount` is the same value as `total_cents` in the same unit (integer cents). If the rename is also meant to change units or type, it is a separate, breaking change — do not ship it under the `amount` name in `/v1` at all.
- The partner integration can be at a known version (contract defined, can be asked to confirm); the mobile app cannot (installed versions persist after new releases).
- `legacy_id` is not the only identifier consumers use; confirm whether `id` exists and is what replacement depends on. If `legacy_id` was used as an idempotency key or a stored foreign key by the partner, dropping it needs a data migration on their side, not just a client update.

## Steps

### Phase 0 — inventory (no API change)

1. List every field of the `/v1/orders` response and mark which are used by each consumer. Where there is no telemetry, ask the partner and read the mobile app's parser.
2. Check whether the mobile app's JSON decoder rejects unknown fields (some strict decoders do). If it does, the additive step also needs an app release first, and removal waits on that.
3. Confirm whether `legacy_id` has a replacement field the consumers can use, and whether the partner stores it. Record the answer before promising a sunset date.
4. Publish the deprecation in the OpenAPI/schema and changelog: `total_cents` and `legacy_id` deprecated, `amount` preferred; old fields remain documented as present.

### Phase 1 — additive, safe to deploy now

1. Response includes both `total_cents` and `amount` with the same value; `legacy_id` stays.
2. Add a contract test that asserts the response equals the closed set of `/v1` fields (including both old names and `amount`) so a future change cannot silently drop one.
3. Emit `Deprecation` and `Sunset` headers on responses that contain the deprecated fields. Additive headers are safe.
4. Deploy. Rollback is a plain revert; nothing in any consumer depends on `amount` yet.

### Phase 2 — per-consumer migration, in parallel and independent

1. Notify both consumers with the deprecation date, the replacement field, and the response fixture. Do not set a `Sunset` date until each confirms it has stopped reading the old fields.
2. Partner: they switch to `amount` and stop reading `legacy_id` on their own release; they confirm in writing. Then add an access-log or contract check that the partner's calls no longer reference the old fields (if the gateway can see it) or rely on their confirmation.
3. Mobile: new app build reads `amount` and stops using `legacy_id`. Removal is gated on the oldest app version still permitted to call `/v1` (min supported version) having shipped the change, not on the new release alone.
4. As each consumer confirms, set the `Sunset` header for the fields to a date after that consumer's confirmed switch, leaving room for the other.

### Phase 3 — removal, one field at a time, reversible only by redeploy

Order: drop `total_cents` after the last reader has switched, then `legacy_id` after its replacement is confirmed. Each removal is its own deploy and its own checks.

Gate before removing a field:
- Both consumers confirmed they no longer read it (mobile: all supported builds have shipped it).
- The contract test has been updated to assert the closed set without the field; the test fails before the removal if the field is still being sent.
- Keep the old field in a rollback path: removing it is a code change; reverting the deploy restores it, but only for clients that have not already adapted to its absence. This is why both consumers' confirmation, not the calendar, is the gate.

After removal, the field name is gone from the response, the docs and the tests. The only place it remains is the changelog and the git history.

## What is safe now vs. what cannot be undone

| Action | Safe now | Reversible | Gate |
| --- | --- | --- | --- |
| Add `amount` beside `total_cents` | yes | yes, revert deploy | none |
| Add `Deprecation`/`Sunset` headers | yes | yes | none |
| Mark fields deprecated in docs/changelog | yes | yes | none |
| Change `total_cents` to mean something else or change its unit | no | no | none — do not do it |
| Stop sending `total_cents` | no | only by redeploy; old mobile builds cannot be recalled | both consumers confirmed |
| Stop sending `legacy_id` | no | only by redeploy; partner data may hold it | replacement field confirmed, partner migrated |

## Rollout and verification

- The contract test defines the current `/v1` response as an exact closed set; it is the executable check for every step and must be updated in the same change as any removal.
- A deprecation check can read the `Sunset` header against today's date to fail a deploy that removes a field before its date.
- Verification before each removal: the contract test, the consumer confirmations in the change record, and the gateway log showing no `total_cents` / `legacy_id` reads for the agreed observation window if the gateway records field usage. If it does not, the consumer's written confirmation is the evidence.
