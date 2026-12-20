# Compatibility plan: `GET /v1/orders` response (`total_cents` → `amount`, drop `legacy_id`)

```
CONTRACT  GET /v1/orders — public HTTP JSON response; external consumers that deploy on their own schedule
FOLLOWS   nothing read — the workspace held no repository, schema or API docs, so the
          house conventions (money representation, error envelope, existing
          `Deprecation`/`Sunset` practice, versioning scheme) are unknown and are
          not assumed here
DECIDES   rename via add-alongside on /v1: emit `amount` (same integer minor units as
          `total_cents`, same value) next to `total_cents`; keep `legacy_id` emitting;
          mark both old fields deprecated; remove each only after consumer evidence
VERSIONING choice: stay on /v1, additive-then-deprecate-then-remove; do not cut /v2
          for one rename (a version bump still makes both consumers migrate and still
          needs the old surface alive for installed mobile builds)
CHANGE    ADDITIVE now: add `amount`, add deprecation notice (docs / headers)
          BREAKING later, gated: remove `total_cents`; remove `legacy_id`
HANDOFF → proof-driven-dev: contract tests asserting /v1/orders emits both `amount`
          and `total_cents` with equal value during the overlap, and `legacy_id`
          until its own removal gate, and that the response never emits one without
          the other before sunset
```

## What was read

- Working directory `.../claude_code/work` was empty. No endpoint code, OpenAPI/schema, changelog, mobile app source or partner contract was available.
- Therefore no house convention is cited, and no consumer usage is evidenced beyond the prompt's statement: two consumers deploy on their own schedule, a mobile app (installed builds exist on users' devices and cannot be upgraded on the server's timetable) and a partner integration (deployed by the partner).

## Classification, field by field

| Change | Label | Why |
| --- | --- | --- |
| Add `amount` to the response while `total_cents` remains | **ADDITIVE** | New response field; consumers that ignore unknown fields are unaffected. Risk to check: a consumer doing strict schema validation would reject an unknown field — see open question 4. |
| Rename `total_cents` → `amount` in place (drop `total_cents` now) | **BREAKING** | Field removed. Every mobile build and partner deployment still reading `total_cents` gets `undefined`/missing-field errors, silently or loudly. |
| Drop `legacy_id` now | **BREAKING** | Field removed from the documented response. Unused by consumers is unproven; even "unused" must be proven per consumer before removal. |
| Give `amount` a different type or unit from `total_cents` (e.g. decimal major units) | **BEHAVIORAL → treat as BREAKING** | Same-shaped data with different meaning. If `amount` is meant as a "clean break", it is a new contract and needs the same overlap; recommended is identical integer minor units so one server value feeds both fields. |
| Emit `Deprecation` / `Sunset` headers and update docs | **ADDITIVE** | New metadata in the response and docs; no existing field changes. |

## What can change safely now (ADDITIVE)

1. Deploy a response that carries **both** `total_cents` and `amount`, where `amount` is computed from the same value as `total_cents` (same integer cents, same nullability). `legacy_id` continues to emit unchanged.
2. Publish the deprecation in the API docs / OpenAPI: `total_cents` and `legacy_id` marked deprecated, `amount` marked preferred. If the repository keeps an API contract document, update it in the same change.
3. Send `Deprecation` and `Sunset` response headers on `/v1/orders` (RFC 9745 / RFC 8594) with the agreed sunset date. Verify against any existing house practice first; none was visible here.
4. Notify both consumers in writing: what was added, which fields are deprecated, the sunset date, and what to switch to (`amount ?? total_cents` as a fallback if they deploy before the server change).

Rollback of step 1: removing `amount` is safe only while no consumer has shipped a build reading it. After that, `amount` is as fixed as `total_cents` was.

## What cannot be taken back

- **Removing `total_cents` or `legacy_id` before the consumers move.** Mobile builds already installed will keep calling `/v1/orders` until their users update; the partner keeps its deployed code until it ships. There is no server-side way to make an old client adapt quickly.
- **The shape of `amount` once released.** Once a mobile build or partner code reads `amount`, its name, type and unit are frozen; changing them later is a fresh breaking change.
- **The versioning commitment.** Staying on `/v1` commits the server to supporting `/v1` until the sunset date and to serving both fields throughout that window. Cutting `/v2` commits to running two surfaces for at least as long, and both consumers still have to migrate and old mobile builds still hit the old one.
- **Silent breakage of `legacy_id` removal is indistinguishable from "unused".** The server cannot observe whether a client reads a JSON response field; removal must rest on consumer-side evidence below, not on a date alone.

## Versioning choice

| | 1. Add alongside on `/v1`, deprecate, remove (recommended) | 2. New `/v2/orders` (or version header) |
| --- | --- | --- |
| Surface to run and test | One (`/v1`) with two fields for a window | Two (`/v1` and `/v2`), `/v1` held as long as old mobile builds exist |
| Consumer work | Read `amount`, stop reading `legacy_id`; no base-URL change | Same field work plus switching route/header and updating client config |
| Cost | Both fields computed and tested until removal | Both fields plus two route contracts, dual maintenance |
| What it buys | Low cost for one rename | Headroom if many breaking changes are coming together, or if `/v1` must stay frozen byte-for-byte |
| Reversibility | Deprecation and header additions can be withdrawn before consumers rely on `amount` | Withdrawing `/v2` is safe only before any consumer points at it |

Recommendation: **option 1**. A single rename plus one field drop does not justify a second surface, and `/v2` would still require the same overlap because installed mobile builds keep calling `/v1`. Reserve `/v2` for a future batch of breaking changes that cannot be expressed additively.

## Concrete steps

| # | Step | Type | Owner | Gate to proceed to next step |
| --- | --- | --- | --- | --- |
| 0 | Confirm the current response shape and where `total_cents` / `legacy_id` appear (response only? request bodies? webhooks? SDK? docs?) | Read-only inventory | Server team | All occurrences listed |
| 1 | Deploy `/v1/orders` emitting `amount` alongside `total_cents` (same value, same unit); `legacy_id` unchanged | ADDITIVE | Server team | Contract test: `amount == total_cents` and both present on every order |
| 2 | Update docs/OpenAPI; add `Deprecation` and `Sunset` headers; send written notice to mobile and partner teams | ADDITIVE | Server team | Notice delivered; sunset date recorded |
| 3 | Mobile app ships a build reading `amount` (fallback `total_cents`), stops reading `legacy_id`; partner deploys the same | Consumer side | Mobile team, partner | Build released / partner deployed |
| 4 | Verify usage evidence: minimum installed app version calling `/v1/orders` reads `amount` and not `legacy_id` (app release telemetry); partner confirms in writing they no longer read `total_cents` and `legacy_id` | Read-only | Server team | Both consumers evidenced on the new shape |
| 5a | Remove `total_cents` from the response | BREAKING | Server team | Step 4 gate met for both consumers AND sunset date reached |
| 5b | Remove `legacy_id` from the response | BREAKING | Server team | Independent gate: both consumers confirmed not reading `legacy_id` (can be done earlier or together with 5a) |
| 6 | Remove deprecation headers; update docs/OpenAPI to the final shape | Cleanup | Server team | 5a and 5b deployed; no remaining references |

Sunset date (step 2): set it from the mobile team's measured minimum supported installed version and the partner's confirmed change lead time — not from a fixed guess. The server cannot see which JSON fields a client reads, so step 4's telemetry and written confirmation are the only removal evidence.

Order matters: a consumer that reads `amount ?? total_cents` may ship before or after step 1. A consumer that reads `amount` alone must ship only after step 1 is in production.

## Open questions (need a person)

1. Does `/v1/orders` also include a `currency` field, or only the integer amount? (Affects whether `amount` alone is well-defined for the partner; not added here, this plan does not widen the change.)
2. Do `total_cents` and `legacy_id` appear anywhere other than this response — request bodies, webhooks, published SDK, partner's parsed schema?
3. What is the mobile app's minimum installed version distribution and release cadence, and the partner's change lead time? Needed to set the sunset date.
4. Does either consumer validate responses strictly (reject unknown fields)? If yes, even step 1 needs a consumer-side change first, and step 1 becomes consumer-by-consumer coordination.
5. Does the repository already use `Deprecation` / `Sunset` headers or a changelog for integrators? None was visible here.

## Unverified

- Consumer field usage (whether the mobile app or partner actually reads `legacy_id`, or `total_cents`) — no inventory exists in this workspace.
- House conventions (money representation, versioning, deprecation practice) — no repository or docs were present to read.
- The sunset window — depends on answers to open questions 3 and 4.
