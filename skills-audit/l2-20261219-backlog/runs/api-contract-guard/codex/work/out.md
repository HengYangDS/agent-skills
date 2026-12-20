# Orders response compatibility plan

```text
CONTRACT      /v1/orders — the mobile app and partner integration deploy independently.
FOLLOWS       The request names the /v1 path and two fields. No local schema, sibling routes
              or client code establish their types, usage or tolerance for extra fields.
BREAKING      Renaming total_cents removes a key readers may require. Dropping legacy_id
              independently breaks readers that use it for joins or reconciliation.
ADDITIVE      A parallel route is safe for existing callers. A v1 amount alias is safe only
              if all readers accept unknown keys; that is unverified, so skip the alias.
NEW DECISION  Keep v1 unchanged. Offer /v2/orders by explicit opt-in, never by redirect.
BEHAVIORAL    Changing units, currency or rounding can silently corrupt totals. Treat it as breaking.
```

## Commitments before first use

Serve both versions from one order calculation. In v2, map `total_cents` to `amount` exactly: same wire type, value in cents, currency context, rounding, presence and nullability. For example, `1250` cents stays `1250`, not `12.50`. Omit `legacy_id` in v2 only. Preserve the rest of the response, including existing identifiers, envelope, ordering, pagination and errors.

Once consumers rely on a route, its field names and meanings are promises. Even an alias can become required by a shipped app. A server rollback cannot recall installed builds or undo partner records keyed by an ID. Budget for two supported versions; a later incompatible change needs another migration.

## Rollout and retirement

1. **API team, now:** Capture representative v1 responses and confirm the money and ID rules against the live contract. Ask both owners how they use `legacy_id`. For any dependent reader, verify a stable replacement and reconcile historical mappings before cutover. If none exists, keep that reader on v1. Preserve the underlying IDs and lookup data.
2. **API team, before release:** Publish both schemas, paired examples and the migration guide. Mark the old fields deprecated in the docs, not in the payload. Send the changelog and test access directly to both owners; agree on support windows and notice periods. Do not promise a removal date yet.
3. **API team, contract tests:** Compare candidate v1 responses with the captured fixtures and run both existing readers against them. For the same orders, assert the full v2 response equals v1 with only the rename and omission applied. Cover zero, amounts such as 1250 cents and any permitted null or absent values. Deploy both routes before any client switches.
4. **Consumers, independently:** Test switching the route and decoder together in both directions. Mobile rolls out a v2-capable build in stages while installed v1 builds keep working. The partner tests parsing and reconciliation against historical orders, then switches its traffic and confirms success.
5. **All teams, during rollout:** Track calls and errors by route, app build and partner, plus parsing failures and amount or ID discrepancies. On regression, pause rollout and switch affected clients back to their tested v1 reader where possible. Keep serving v2 for builds that cannot switch back.
6. **API team, retirement gate:** Require partner sign-off, no supported mobile build depending on v1, and zero v1 traffic across an agreed window covering infrequent app use and a full partner cycle. Investigate unidentified callers. Then announce a dated sunset directly and in the changelog, honor the full notice period and recheck the gates. If any gate fails, extend v1. Retire the whole route, never individual fields from a live v1 response.
