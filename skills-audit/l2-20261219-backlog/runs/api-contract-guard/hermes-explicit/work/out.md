# `/v1/orders` compatibility plan — rename `total_cents` → `amount`, drop `legacy_id`

Nothing in this workspace shows the repository's existing conventions (error envelope,
pagination, versioning scheme, docs, contract tests). The `FOLLOWS` items below are
placeholders to fill from the code before the first deploy; every other line stands
on its own.

## Decisions block

```
CONTRACT  GET /v1/orders — public, separate-deploy consumers: a mobile app
          (installed builds outlive server deploys) and a partner integration
CHANGE    BREAKING (cannot ship now) — removing legacy_id, or renaming a field,
          breaks any consumer still reading the old name
SAFE NOW  ADDITIVE — add `amount` beside `total_cents`; keep `legacy_id`; both
          fields carry the same value on every row, including empty orders
PATH      add alongside → deprecate → remove, consumer by consumer; NOT a new version
VERSION   stay on /v1. No /v2: the change is one field rename plus one field drop,
          and a second route doubles the surface for every unrelated endpoint too.
          Signal with `Deprecation` / `Sunset` response headers + change log.
CANNOT BE
TAKEN BACK  the names `amount` and `total_cents` once any consumer reads them; the
          removal of either field before the last old client is gone; the mobile
          app's minimum supported version (an app store release you cannot recall)
FOLLOWS   money as integer minor units + currency (<where>); field naming
          (<where>, <where>); deprecation headers or change log (<where>) —
          fill in from the repository
```

## What can change safely now

1. **Add `amount`** to each order object: integer, minor units, same value and
   currency as `total_cents`. Purely additive — old clients ignore it.
2. **Document both fields** in the API docs: `amount` is the name going forward,
   `total_cents` is deprecated and equal until its sunset date. Say on the `amount`
   field that it is in minor units (the old name carried the unit in the word
   "cents"; `amount` alone does not — either fix the docs or consider
   `amount_cents` before any client reads it).
3. **Contract test**: for every order, `amount == total_cents`; `legacy_id` still
   returned with its current type and nullability unchanged. Run it in CI so the two
   fields cannot drift during the deprecation window.
4. **Announce**: changelog entry to integrators, `Deprecation: <date>` and
   `Sunset: <date>` on `/v1/orders` responses, and a direct message to the partner.

## What cannot be taken back

- **Removing `legacy_id` or `total_cents` now.** The mobile app has builds in the
  field that this deploy cannot update, and the partner deploys on its own schedule.
  Removal today breaks them: silently (a missing field read as null/undefined) or
  loudly (schema validation).
- **The choice of name once shipped.** After the additive deploy, `amount` becomes a
  promise to every client that adopts it; renaming it again is the same problem a
  second time.
- **A minimum app version.** Raising the floor that the app store serves is a
  one-way move for users who do not update.
- **Removing a field ahead of evidence.** Deleting without telemetry showing no
  client sends/reads the old shape makes the break invisible until a user reports it.

## Concrete steps, in order

| # | Step | Who | Gate to proceed |
|---|------|-----|-----------------|
| 1 | Deploy additive change: return `amount` beside `total_cents`, keep `legacy_id`; contract test holds | server team | test green |
| 2 | Publish docs, changelog, `Deprecation`/`Sunset` headers; notify partner with sunset date | server team | — |
| 3 | Partner switches to `amount` and stops reading `legacy_id`; confirms in writing | partner | written confirmation |
| 4 | Mobile app ships a build reading `amount` only; track adoption by app version in request telemetry | mobile team | telemetry shows old builds below agreed threshold (e.g. <1% of traffic, or 0 for N days) |
| 5 | Remove `legacy_id` from the response (first, it is unrelated to the rename) | server team | partner ack + telemetry gate |
| 6 | Remove `total_cents` from the response and from docs | server team | same gates |
| 7 | Drop the dual-field contract test and the deprecation headers | server team | after 6 |

Steps 5 and 6 can be one release. If the sunset date arrives and gates are not met,
extend the date and say so; do not remove on schedule alone.

## Versioning choice

**Choose: add-alongside and deprecate on `/v1`.** Not `/v2`, not a header version.

- `/v2` only pays off when many changes ship at once or the API already has a
  version scheme. For one rename and one drop it creates a permanently parallel
  surface.
- A media-type or header version (`Accept: application/vnd.x.v2+json`) puts the
  version in every client's config for the same benefit; skip it.
- One-way cost to note: once the deprecated fields are gone, the wire shape is
  permanently `{amount}` with no `legacy_id`; that is the intent, so record it in
  the API docs in the same change as step 1.

## Open questions

- Does `/v1/orders` return a list or a single resource, and is `legacy_id` used as a
  key by any client (filter, lookup path) rather than just displayed? If it is an
  identifier clients store, removal needs a replacement-id story, not just a notice.
- Is `amount` acceptable with the unit only in the docs, or should the public name
  keep the unit (`amount_cents`)? Decide before step 1, since step 1 makes the name
  a promise.
- Is there any client telemetry (app version, `User-Agent`, API key) to measure
  adoption? Without it the gates in steps 4–6 rest on partner confirmation alone.
