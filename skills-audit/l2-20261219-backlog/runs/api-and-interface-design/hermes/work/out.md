# Team invitations API

Base URL: `https://api.example.com/v1`. JSON in, JSON out (`Content-Type: application/json`).
Timestamps are RFC 3339 UTC. IDs are opaque strings with a type prefix (`org_`, `inv_`, `mem_`, `usr_`); clients must not parse them. Field names are camelCase; enum values are UPPER_SNAKE.

## Resources

### Invitation

```json
{
  "id": "inv_01J8Z9Q2",
  "orgId": "org_01H2A3B4",
  "email": "new.hire@example.com",
  "role": "MEMBER",
  "status": "PENDING",
  "invitedBy": "usr_01H2A3B4",
  "createdAt": "2026-12-19T09:00:00Z",
  "expiresAt": "2026-12-26T09:00:00Z",
  "acceptedAt": null,
  "revokedAt": null
}
```

`status` is one of `PENDING`, `ACCEPTED`, `REVOKED`, `EXPIRED`. `EXPIRED` is derived (`PENDING` past `expiresAt`), never stored; reads and accept behave as expired after `expiresAt`.
`role` is one of `OWNER`, `ADMIN`, `MEMBER`. Only `OWNER` and `ADMIN` may invite or revoke.
`email` is stored and compared lowercased.

### Error envelope

Every non-2xx response has this shape and nothing else at the top level:

```json
{
  "error": {
    "code": "INVITATION_ALREADY_EXISTS",
    "message": "A pending invitation already exists for this email.",
    "details": { "invitationId": "inv_01J8Z9Q2" }
  }
}
```

`code` is the contract; `message` is for humans and may change. `details` is omitted when empty.

## Endpoints

All endpoints require authentication: `Authorization: Bearer <session token>`. Missing or invalid → `401 UNAUTHENTICATED`.

### 1. Invite a member

`POST /v1/organizations/{orgId}/invitations`

Caller must hold `OWNER` or `ADMIN` in `orgId` → otherwise `403 FORBIDDEN`. `orgId` missing or not visible to the caller → `404 NOT_FOUND`.

Request:

```json
{ "email": "new.hire@example.com", "role": "MEMBER" }
```

- `email` — required, valid address, ≤ 254 chars, lowercased.
- `role` — optional, default `MEMBER`; one of `ADMIN`, `MEMBER`. `OWNER` is rejected with `422 VALIDATION_ERROR` (ownership transfer is a separate endpoint).

Response `201 Created`, `Location: /v1/organizations/{orgId}/invitations/{id}`, body: the Invitation resource. A verification email containing a single-use link is sent to `email`; the link's token is never returned in this API response and never appears in the resource.

Errors:

| Status | `code` | When |
| --- | --- | --- |
| 422 | `VALIDATION_ERROR` | Missing/invalid `email`, unknown or disallowed `role`, unknown field in body. `details.fields` maps field name to reason. |
| 409 | `INVITATION_ALREADY_EXISTS` | A `PENDING` (unexpired) invitation for the same lowercased email already exists in this org. `details.invitationId` names it. |
| 409 | `ALREADY_A_MEMBER` | A member with this email already exists in the org. |
| 409 | `SEAT_LIMIT_EXCEEDED` | Org's plan has no free seat for one more pending member. `details.limit` gives the number. |
| 422 | `IDEMPOTENCY_KEY_REUSED` | See Idempotency. |
| 409 | `IDEMPOTENCY_IN_PROGRESS` | See Idempotency. |

### 2. List pending invitations

`GET /v1/organizations/{orgId}/invitations?status=PENDING&limit=20&cursor=...`

Caller must hold `OWNER` or `ADMIN` in `orgId` (403 otherwise; unknown org → 404).

Query parameters:

| Name | Default | Allowed |
| --- | --- | --- |
| `status` | `PENDING` | `PENDING`, `ACCEPTED`, `REVOKED`, `EXPIRED`, `ALL` |
| `limit` | `20` | integer 1–100; out of range → `422 VALIDATION_ERROR` |
| `cursor` | none | opaque value from `pagination.nextCursor`; tampered or from another org → `400 INVALID_CURSOR` |

With `status=PENDING`, invitations past `expiresAt` are excluded. Ordering is `createdAt` descending, then `id` descending; the order is stable across pages.

Response `200 OK`:

```json
{
  "data": [ { "id": "inv_01J8Z9Q2", "orgId": "org_01H2A3B4", "email": "new.hire@example.com", "role": "MEMBER", "status": "PENDING", "invitedBy": "usr_01H2A3B4", "createdAt": "2026-12-19T09:00:00Z", "expiresAt": "2026-12-26T09:00:00Z", "acceptedAt": null, "revokedAt": null } ],
  "pagination": { "nextCursor": "eyJjcmVhdGVkQXQiOiIyMDI2LTEyLTE5VDA5OjAwOjAwWn0", "hasMore": true }
}
```

`nextCursor` is `null` and `hasMore` is `false` on the last page. A cursor is a position in a snapshot taken at the first request; rows created or changed between pages may be missed or repeated, so clients must key on `id`.

### 3. Revoke an invitation

`DELETE /v1/organizations/{orgId}/invitations/{invitationId}`

Caller must hold `OWNER` or `ADMIN` in `orgId`. Not found in this org → `404 NOT_FOUND`.

Response `204 No Content`, empty body, `status` becomes `REVOKED` with `revokedAt` set. Retrying on an already-revoked invitation also returns `204` — the call is idempotent and safe to retry.

Errors:

| Status | `code` | When |
| --- | --- | --- |
| 401 | `UNAUTHENTICATED` | No or invalid session. |
| 403 | `FORBIDDEN` | Caller is not `OWNER`/`ADMIN` in this org. |
| 404 | `NOT_FOUND` | Invitation does not exist or belongs to another org. |
| 409 | `INVITATION_ALREADY_ACCEPTED` | Invitee already accepted; remove the member instead. |

An expired invitation is already unusable, so revoking it also returns `204`.

### 4. Accept an invitation

`POST /v1/invitations/accept`

The caller is authenticated as the invitee; they usually are not yet a member of the org. The token is the one from the emailed link.

Request:

```json
{ "token": "iT9x...single-use opaque token..." }
```

The token is sent only in the body (never in the URL or a query string), is single-use, and is bound to the invitation and its email.

Response `200 OK`:

```json
{
  "membership": { "id": "mem_01J9A0C1", "orgId": "org_01H2A3B4", "userId": "usr_01J9A0C1", "role": "MEMBER", "joinedAt": "2026-12-19T10:00:00Z" },
  "invitation": { "id": "inv_01J8Z9Q2", "status": "ACCEPTED", "acceptedAt": "2026-12-19T10:00:00Z" }
}
```

Repeating the same accept call by the same user returns `200` with the same membership: accept is idempotent for its invitee.

Errors:

| Status | `code` | When |
| --- | --- | --- |
| 401 | `UNAUTHENTICATED` | No or invalid session. |
| 422 | `VALIDATION_ERROR` | `token` missing or not a string. |
| 404 | `INVALID_INVITATION_TOKEN` | Token unknown, malformed, or already consumed. Deliberately one code for all three so the endpoint does not confirm which. |
| 403 | `INVITATION_EMAIL_MISMATCH` | The authenticated user's verified email differs from the invitation's email. |
| 409 | `EMAIL_NOT_VERIFIED` | The authenticated user has not verified their email address. |
| 410 | `INVITATION_EXPIRED` | `expiresAt` has passed. |
| 410 | `INVITATION_REVOKED` | Invitation was revoked. |
| 409 | `SEAT_LIMIT_EXCEEDED` | The org filled its last seat between invite and accept. |

**Concurrent revoke and accept.** Both run in one transaction that updates the invitation row with a conditional status transition (`PENDING` → `ACCEPTED` or `PENDING` → `REVOKED`); whoever commits first wins, and the loser sees the other's terminal state and gets `410` (revoked) or `409 INVITATION_ALREADY_ACCEPTED` (revoke of an accepted invite).

## Pagination notes

- Lists are cursor-based; `page`/`pageOffset` are not accepted. `limit` caps page size, not total results.
- Cursors are opaque and bound to the org and the `status` filter of the first request; reusing one with a different `orgId` or `status` → `400 INVALID_CURSOR`.
- `EXPIRED` and `PENDING` are evaluated at request time, so a `PENDING` list never shows a lapsed invitation and an `EXPIRED` list grows without writes.

## Idempotency notes

- `POST /v1/organizations/{orgId}/invitations` accepts an `Idempotency-Key` header (client-generated UUID, 8–255 chars, reused on every retry of the same intent, a new key for a different intent). Without the header, retrying a successful invite hits `409 INVITATION_ALREADY_EXISTS`; that is safe (no second email is sent), but only the key returns the original `201` body.
- The key is scoped to the authenticated caller and the endpoint. It is claimed in one insert against a unique constraint; a concurrent duplicate either waits for the first outcome or gets `409 IDEMPOTENCY_IN_PROGRESS` with `Retry-After: 1`. It never runs twice.
- A key recorded with a different request body (different `email` or `role`) → `422 IDEMPOTENCY_KEY_REUSED`.
- The stored key and its response live 24 hours from the first request; a replay after that is treated as a new request. If an invite can be retried later than 24 hours (e.g. from a dead-letter queue), raise the retention to cover that path rather than relying on the key.
- `DELETE` revoke and `POST` accept need no `Idempotency-Key`: revoke returns `204` on repeat and accept returns the same membership on repeat. Revoke ignores an `Idempotency-Key` header if sent (documented so no client expects replay semantics beyond `204`).
- Sending email is at-least-once and may fire again on retry of a distinct invite; the invitation's single live record is the source of truth, so a duplicate mail with the same token is harmless.

## Status code summary

| Status | Used for |
| --- | --- |
| 200 | List, accept |
| 201 | Invite created; `Location` header set |
| 204 | Revoke (including repeat) |
| 400 | `INVALID_CURSOR` |
| 401 | `UNAUTHENTICATED` |
| 403 | `FORBIDDEN`, `INVITATION_EMAIL_MISMATCH` |
| 404 | `NOT_FOUND`, `INVALID_INVITATION_TOKEN` |
| 409 | Conflicts: duplicates, already member, seat limit, terminal-state conflict, `IDEMPOTENCY_IN_PROGRESS` |
| 410 | `INVITATION_EXPIRED`, `INVITATION_REVOKED` |
| 422 | `VALIDATION_ERROR`, `IDEMPOTENCY_KEY_REUSED` |
| 500 | `INTERNAL_ERROR` — generic message, no internals |
