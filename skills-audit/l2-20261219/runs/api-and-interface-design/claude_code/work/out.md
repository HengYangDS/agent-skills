# Team Invitations API — Contract

Base URL: `https://api.example.com/v1`. All requests and responses are `application/json; charset=utf-8`.

## Conventions

- **Auth**: `Authorization: Bearer <access-token>` on every request. Missing or invalid token → `401 UNAUTHENTICATED`.
- **IDs**: opaque strings (e.g. `inv_01J9Z6...`). Never assume a format or ordering.
- **Timestamps**: RFC 3339 UTC strings, e.g. `2026-12-19T09:30:00Z`.
- **Email normalization**: invite emails are trimmed and lowercased before storage and comparison.
- **Naming**: camelCase fields; enum values `UPPER_SNAKE_CASE`.
- **Unknown request fields** are rejected (`422 VALIDATION_ERROR`) so typos do not pass silently.
- **Unknown response fields** must be ignored by clients; new fields may be added at any time (additive changes only).

### Error envelope (every non-2xx response)

```json
{
  "error": {
    "code": "INVITATION_ALREADY_PENDING",
    "message": "An invitation is already pending for this email.",
    "details": { "invitationId": "inv_01J9Z6..." }
  }
}
```

- `code`: stable, machine-readable; clients branch on this, never on `message`.
- `message`: human-readable English; wording may change.
- `details`: optional object; shape depends on `code` and is documented per error below.

### Common status codes

| Status | When |
|---|---|
| `400` | Body is not valid JSON, or `Content-Type` is not JSON (`MALFORMED_REQUEST`). |
| `401` | Missing, expired or invalid access token (`UNAUTHENTICATED`). |
| `403` | Authenticated but not allowed (`FORBIDDEN`). |
| `404` | Resource does not exist or is not visible to the caller (`NOT_FOUND`). |
| `405` | Wrong HTTP method (`METHOD_NOT_ALLOWED`). |
| `409` | Request conflicts with current state (`..._ALREADY_...`, `IDEMPOTENCY_...`). |
| `410` | Invitation is permanently unusable (expired or revoked). |
| `422` | Syntactically valid JSON that fails validation (`VALIDATION_ERROR`, `IDEMPOTENCY_KEY_REUSED`). |
| `429` | Rate limit exceeded; `Retry-After` header in seconds (`RATE_LIMITED`). |
| `500` | Unexpected server error; body carries only `{ "error": { "code": "INTERNAL_ERROR", "message": "Internal server error." } }` — no stack traces or internal IDs. |

### Invitation resource

```json
{
  "id": "inv_01J9Z6Q3M8",
  "organizationId": "org_01J8X2",
  "email": "new.member@example.com",
  "role": "MEMBER",
  "status": "PENDING",
  "invitedBy": { "id": "usr_01J7A1", "email": "admin@example.com" },
  "createdAt": "2026-12-19T09:30:00Z",
  "expiresAt": "2026-12-26T09:30:00Z",
  "acceptedAt": null,
  "revokedAt": null
}
```

- `status` ∈ `PENDING` | `ACCEPTED` | `REVOKED` | `EXPIRED`.
  - `EXPIRED` is reported when `status` is still `PENDING` but `expiresAt <= now`. It is derived, not written by a job.
- `role` ∈ `ADMIN` | `MEMBER`. (`OWNER` is not assignable through invitations.)
- `acceptedAt` is set iff `status = ACCEPTED`; `revokedAt` is set iff `status = REVOKED`.
- Invitation default lifetime: **7 days** from `createdAt`.

---

## 1. Invite a member

`POST /v1/organizations/{organizationId}/invitations`

Caller must be `ADMIN` or `OWNER` of the organization.

### Request body

```json
{
  "email": "new.member@example.com",
  "role": "MEMBER"
}
```

| Field | Type | Required | Rules |
|---|---|---|---|
| `email` | string | yes | Trimmed, lowercased, max 254 chars, must contain exactly one `@` and a dot in the domain. |
| `role` | string | yes | `ADMIN` or `MEMBER`. |

### Success — `201 Created`

Headers: `Location: /v1/organizations/{organizationId}/invitations/{invitationId}`

Body: the Invitation resource. The invitee receives an email containing a single-use accept link carrying the invitation id and an accept token (token is never returned by the API).

### Errors

| Status | Code | When | `details` |
|---|---|---|---|
| `401` | `UNAUTHENTICATED` | No valid access token. | — |
| `403` | `FORBIDDEN` | Caller is not `ADMIN`/`OWNER` of the organization. | — |
| `404` | `NOT_FOUND` | Organization does not exist or caller cannot see it. | — |
| `422` | `VALIDATION_ERROR` | Missing/invalid `email` or `role`, or unknown field. | `{ "fields": { "email": "must be a valid email address" } }` |
| `409` | `INVITATION_ALREADY_PENDING` | A `PENDING` (non-expired) invitation already exists for this email in this organization. | `{ "invitationId": "..." }` |
| `409` | `MEMBER_ALREADY_IN_ORGANIZATION` | The email already belongs to an active member of the organization. | `{ "memberId": "..." }` |
| `422` | `IDEMPOTENCY_KEY_REUSED` | `Idempotency-Key` was already used with a different body. | — |
| `429` | `RATE_LIMITED` | Too many invitations sent (per caller and per organization). | — |

### Idempotency

- Supports `Idempotency-Key: <client-generated UUID>` (see **Idempotency** below).
- Without a key, retrying after a timeout can return `409 INVITATION_ALREADY_PENDING`. Clients that need safe retry **must** send a key.

---

## 2. List pending invitations

`GET /v1/organizations/{organizationId}/invitations`

Caller must be `ADMIN` or `OWNER` of the organization.

### Query parameters

| Parameter | Type | Default | Rules |
|---|---|---|---|
| `status` | string | `PENDING` | One of `PENDING`, `ACCEPTED`, `REVOKED`, `EXPIRED`. `PENDING` excludes invitations whose `expiresAt` has passed. |
| `page` | integer | `1` | ≥ 1. |
| `pageSize` | integer | `20` | 1–100. |
| `sortBy` | string | `createdAt` | `createdAt` or `expiresAt`. |
| `sortOrder` | string | `desc` | `asc` or `desc`. |
| `email` | string | — | Exact match on normalized email (optional filter). |

Ordering is deterministic: the sort field, then `id` ascending as a tie-breaker, so paging is stable while items are added or removed.

### Success — `200 OK`

```json
{
  "data": [ { "id": "inv_...", "email": "...", "status": "PENDING", "...": "..." } ],
  "pagination": {
    "page": 1,
    "pageSize": 20,
    "totalItems": 3,
    "totalPages": 1
  }
}
```

- `data` is `[]` when nothing matches; this is not an error.
- Requesting a `page` past `totalPages` returns `200` with `data: []` and the same `pagination` block.
- `pagination.totalPages` is `0` when `totalItems` is `0`.

### Errors

| Status | Code | When |
|---|---|---|
| `401` | `UNAUTHENTICATED` | No valid access token. |
| `403` | `FORBIDDEN` | Caller is not `ADMIN`/`OWNER` of the organization. |
| `404` | `NOT_FOUND` | Organization does not exist or caller cannot see it. |
| `422` | `VALIDATION_ERROR` | Invalid query parameter (e.g. `pageSize=0`, unknown `status`). `details.fields` names the parameter. |

---

## 3. Revoke an invitation

`DELETE /v1/organizations/{organizationId}/invitations/{invitationId}`

Caller must be `ADMIN` or `OWNER` of the organization.

### Success — `204 No Content`

Empty body. `revokedAt` is set to the current time.

### Behaviour and errors

| Status | Code | When |
|---|---|---|
| `204` | — | Invitation was `PENDING` and is now `REVOKED`; **or** it was already `REVOKED` (idempotent repeat). |
| `401` | `UNAUTHENTICATED` | No valid access token. |
| `403` | `FORBIDDEN` | Caller is not `ADMIN`/`OWNER` of the organization. |
| `404` | `NOT_FOUND` | Invitation does not exist in this organization (also returned for an unknown organization). |
| `409` | `INVITATION_NOT_REVOCABLE` | Invitation is `ACCEPTED` (membership must be removed separately) or `EXPIRED`. `details.status` gives the current status. |

### Idempotency

`DELETE` is idempotent by state: repeating it on a `REVOKED` invitation returns `204`. No `Idempotency-Key` is needed. A retry after a timeout therefore always converges to `204` unless the invitation was accepted or expired in between (`409`).

---

## 4. Accept an invitation

`POST /v1/invitations/{invitationId}/accept`

Caller must be authenticated. The authenticated user's verified email must equal the invitation's `email` (normalized).

### Request body

```json
{ "token": "eyJhbGciOi..." }
```

| Field | Type | Required | Rules |
|---|---|---|---|
| `token` | string | yes | The accept token from the invitation email link. It can accept the invitation only while its status is `PENDING`. |

Checks run in this order, and the first failure is returned: invitation id and token match (else `404`) → invitation state (`409`/`410`) → caller's email (`403`). A wrong token is reported as `404`, so the endpoint reveals nothing about an invitation to someone without its link.

### Success — `200 OK`

```json
{
  "invitation": { "id": "inv_...", "status": "ACCEPTED", "acceptedAt": "2026-12-19T10:02:11Z", "...": "..." },
  "membership": {
    "id": "mem_01J9Z7",
    "organizationId": "org_01J8X2",
    "userId": "usr_01J9Z9",
    "role": "MEMBER",
    "joinedAt": "2026-12-19T10:02:11Z"
  }
}
```

### Errors

| Status | Code | When | `details` |
|---|---|---|---|
| `400` | `MALFORMED_REQUEST` | Body is not valid JSON. | — |
| `401` | `UNAUTHENTICATED` | No valid access token. | — |
| `403` | `EMAIL_MISMATCH` | Caller's verified email does not match `invitation.email`. | — |
| `404` | `NOT_FOUND` | No invitation with this id, or the token does not match it. | — |
| `409` | `INVITATION_ALREADY_ACCEPTED` | Invitation was already accepted (by this user or another). | — |
| `410` | `INVITATION_REVOKED` | Invitation was revoked. | — |
| `410` | `INVITATION_EXPIRED` | Invitation is past `expiresAt`. | — |
| `422` | `VALIDATION_ERROR` | `token` missing or not a string, or unknown field. | `{ "fields": { "token": "is required" } }` |
| `422` | `IDEMPOTENCY_KEY_REUSED` | `Idempotency-Key` was already used with a different body. | — |

### Idempotency

- Supports `Idempotency-Key`. With a key, a retry of the same request replays the original `200` response (including the same `membership.id`) instead of returning `409`.
- Without a key, a retry after a timeout returns `409 INVITATION_ALREADY_ACCEPTED`. Clients should send a key, or treat `409 INVITATION_ALREADY_ACCEPTED` for an invitation they just accepted as success after checking membership.
- Acceptance is atomic: creating the membership and marking the invitation `ACCEPTED` happen in one transaction, so concurrent accepts produce exactly one membership and one `200`; the loser gets `409`.

---

## Idempotency (`Idempotency-Key`)

Applies to `POST /v1/organizations/{organizationId}/invitations` and `POST /v1/invitations/{invitationId}/accept`.

- Header: `Idempotency-Key: <string, 8–128 chars>`. Generate one UUID per user intent and reuse it on every retry of that intent; do not regenerate per attempt.
- Scope: the key is scoped to the authenticated caller and the route. The same key on a different route or by a different caller is independent.
- The key is claimed atomically (unique constraint on caller + route + key) before any side effect. Two concurrent requests with the same key: the first runs; the second gets `409 IDEMPOTENCY_IN_PROGRESS` with `Retry-After: 1` (client retries with the same key).
- Stored result: on completion, the key is bound to a hash of the request body and the response status/body.
  - Retry with the same body → the stored response is replayed with the original status code (and an `Idempotent-Replayed: true` header).
  - Retry with a different body → `422 IDEMPOTENCY_KEY_REUSED`; the original result is not returned.
- What is stored: every completed response, `2xx` and `4xx` alike, so a retry gets the same answer as the first attempt. A `5xx` or a crash releases the key, and a retry with the same key runs again; the invite and accept writes are transactional, so a re-run cannot create a second invitation or membership.
- Retention: 24 hours from first completion. A client's retry chain for one intent must finish within that window; after it, the same key is treated as new.

---

## Cross-cutting notes

- **Authorization**: organization-scoped endpoints return `404` rather than `403` when the organization is not visible to the caller, to avoid leaking existence. Callers who can see the organization but lack the role get `403`.
- **Pagination stability**: page-based pagination can shift when rows are inserted between requests. For a snapshot-consistent export, clients should filter by `createdAt` bounds; cursor pagination may be added later as an additive `cursor` parameter.
- **Expiry**: `EXPIRED` is computed from `expiresAt` on read. An expired invitation cannot be revoked (`409`) or accepted (`410`); admins may send a new invitation.
- **Rate limits**: `POST .../invitations` and `POST .../accept` are rate-limited per caller (`429` with `Retry-After`). Response headers `X-RateLimit-Remaining` and `X-RateLimit-Reset` are advisory.
- **Versioning**: the path prefix `/v1` is the major version. Backward-compatible changes (new optional request fields, new response fields, new `status` values) ship within `v1`; clients must treat an unknown `status` as not actionable. Removing or retyping a field, or changing a status code, requires a new prefix.
