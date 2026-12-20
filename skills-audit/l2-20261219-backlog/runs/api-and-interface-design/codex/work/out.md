# Team invitations — REST API v1

An invitation grants no access until the recipient accepts it. Accepting creates one `MEMBER` membership; the sender cannot grant an administrative role.

| Operation    | Method and path                                        | Success          |
| ------------ | ------------------------------------------------------ | ---------------- |
| Invite       | `POST /v1/teams/{teamId}/invitations`                  | `201 Created`    |
| List pending | `GET /v1/teams/{teamId}/invitations`                   | `200 OK`         |
| Revoke       | `DELETE /v1/teams/{teamId}/invitations/{invitationId}` | `204 No Content` |
| Accept       | `POST /v1/invitation-acceptances`                      | `200 OK`         |

## Shared rules

- Use HTTPS and `Authorization: Bearer <access-token>` on every request. Only team owners and admins can invite, list or revoke. Acceptance requires a signed-in recipient, not prior team access.
- Both POSTs require `Content-Type: application/json` and an `Idempotency-Key` (see [Retries](#retries)). Send exactly the fields shown. Only the list operation takes query parameters.
- Responses use `Cache-Control: no-store` and, when present, an `application/json` body. All example fields are required unless marked optional. IDs are opaque, case-sensitive strings; timestamps are UTC strings in the form `YYYY-MM-DDTHH:mm:ssZ`. Clients should ignore additional response fields.
- An invitation starts `PENDING`. It becomes `ACCEPTED` or `REVOKED` only before `expiresAt`; otherwise it becomes `EXPIRED` at that instant, seven days after creation. These three outcomes are final. The server checks time and commits the transition atomically, so only one outcome can win.

## Invite by email

`POST /v1/teams/{teamId}/invitations`

```json
{ "email": "alex@example.com" }
```

`email` is a string containing one valid mailbox address, at most 254 bytes after trimming surrounding whitespace. Use the same case-insensitive identity rules as account verification: lowercase the address, preserving dots and `+` tags. Display names and address lists fail validation.

**201 Created** · `Location: /v1/teams/tm_42/invitations/inv_81`

```json
{
  "id": "inv_81",
  "teamId": "tm_42",
  "email": "alex@example.com",
  "status": "PENDING",
  "createdAt": "2026-12-19T10:00:00Z",
  "expiresAt": "2026-12-26T10:00:00Z"
}
```

This is the **Invitation** shape. Creation commits the invitation and one email delivery job together. `201` confirms queuing, not delivery. Only the email carries the single-use invitation token. Keep it out of API responses, URLs and logs.

For a new request, return `409 ALREADY_MEMBER` if the address belongs to a team member, or `409 INVITATION_PENDING` if the team already has a pending invitation for that normalized address. Enforce this even for concurrent requests with different keys. A conflict sends no email and does not extend the deadline. After revocation or expiry, a new invite gets a new ID and token.

## List pending invitations

`GET /v1/teams/{teamId}/invitations?limit=1` · No request body.

- `limit` (optional integer): 1–100, default 20.
- `cursor` (optional opaque string): omit on the first request. For the next page, pass the previous `nextCursor` unchanged and URL-encoded, for example `?limit=1&cursor=cur_A7m9`.

**200 OK** · `data` is an array of Invitations. `nextCursor` is a string when more results exist and `null` on the last page. An empty result is `{"data":[],"nextCursor":null}`.

```json
{
  "data": [
    {
      "id": "inv_81",
      "teamId": "tm_42",
      "email": "alex@example.com",
      "status": "PENDING",
      "createdAt": "2026-12-19T10:00:00Z",
      "expiresAt": "2026-12-26T10:00:00Z"
    }
  ],
  "nextCursor": "cur_A7m9"
}
```

Each page includes only invitations still pending when read. Sort by `createdAt` descending, then `id` descending in byte order. A cursor resumes strictly after the last returned pair, even if that invitation has since disappeared. This is a live list: restart from the first page to see newer invites. An invalid or wrong-team cursor returns `400 INVALID_CURSOR`.

## Revoke an invitation

`DELETE /v1/teams/{teamId}/invitations/{invitationId}` · No request body.

**204 No Content** · Empty response. Revoking a pending invitation immediately invalidates its token. Repeating the DELETE for a revoked invitation also returns `204`; the old ID cannot revoke a later invitation.

Return `404 NOT_FOUND` for an unknown ID or one outside the named team, `410 INVITATION_EXPIRED` for an expired invitation, or `409 INVITATION_ACCEPTED` if acceptance won. Revocation never removes a membership.

## Accept an invitation

`POST /v1/invitation-acceptances`

```json
{ "token": "<invitation-token-from-email>" }
```

`token` is the nonempty, case-sensitive string from the email, distinct from the access token. It identifies the invitation and team. The server takes the user ID from the authenticated account and requires a verified email matching the invited address. Opening the email alone has no effect.

**200 OK** · The server consumes the token and creates the membership in one transaction. The receipt identifies the accepted invitation and the resulting membership.

```json
{
  "invitationId": "inv_81",
  "status": "ACCEPTED",
  "acceptedAt": "2026-12-19T10:05:00Z",
  "membership": {
    "teamId": "tm_42",
    "userId": "usr_12",
    "role": "MEMBER"
  }
}
```

For a new request, check in this order:

1. Unknown token: `404 NOT_FOUND`. A known token without a matching verified email: `403 EMAIL_MISMATCH`. Reveal invitation state only to a matching recipient.
2. Revoked or expired: `410 INVITATION_REVOKED` or `410 INVITATION_EXPIRED`. Already consumed: `409 INVITATION_ACCEPTED`, including a second submission with a new key.
3. The recipient joined independently: `409 ALREADY_MEMBER`. Leave the existing membership and role unchanged.

## Retries

GET and DELETE are safe to repeat without a key. For each POST intent, generate one unique `Idempotency-Key` (16–128 ASCII letters, digits, `_` or `-`, e.g. `invite-20261219-0001`). Reuse it and the original body on every retry. Use a fresh key for a deliberate new invitation.

- After authentication, authorization and input validation, atomically claim a unique `(userId, method, concrete path, key)` before any effects. Bind the key to the normalized email or a fingerprint of the exact token. A different payload returns `422 IDEMPOTENCY_KEY_REUSED`.
- An identical request still running or awaiting reconciliation returns `409 REQUEST_IN_PROGRESS` with `Retry-After` in seconds. An unknown outcome stays reserved until resolved. Never start a second execution on timeout.
- Save the final success or business conflict with the operation. After rechecking access, replay the original status, body and `Location` if present, before checking current invitation state. This returns the original receipt, not a fresh grant, email or state lookup. Validation and authentication failures do not reserve a key.
- On a timeout, `429`, `5xx` or `REQUEST_IN_PROGRESS`, back off and honor `Retry-After` when present. Limit retries, including queued redeliveries, to 24 hours from the first attempt. Retain completed keys for at least seven days after completion. Beyond the retry window, reconcile invitation or membership state before starting a new intent.

## Errors

Every error uses this JSON envelope. Branch on the HTTP status and stable `error.code` string, not the human-readable `message` string. `field` is an optional string naming the offending input. Never echo secrets or internal diagnostics.

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Enter one email address.",
    "field": "email"
  }
}
```

An empty POST body counts as malformed JSON. In addition to the operation-specific errors above:

| HTTP | Code                      | When                                                                                    |
| ---- | ------------------------- | --------------------------------------------------------------------------------------- |
| 400  | `BAD_REQUEST`             | Malformed JSON, unexpected body, unknown or repeated query parameter, or invalid limit. |
| 400  | `INVALID_IDEMPOTENCY_KEY` | A POST key is missing, repeated or malformed.                                           |
| 401  | `UNAUTHENTICATED`         | Missing, expired or invalid access token. Includes `WWW-Authenticate: Bearer`.          |
| 403  | `FORBIDDEN`               | A team member lacks permission to manage invitations.                                   |
| 404  | `NOT_FOUND`               | The team is absent or hidden from the caller on a team-scoped route.                    |
| 415  | `UNSUPPORTED_MEDIA_TYPE`  | A POST lacks the JSON content type.                                                     |
| 422  | `VALIDATION_ERROR`        | Expected a JSON object with exactly the required fields and valid values.               |
| 429  | `RATE_LIMITED`            | Request or email quota exceeded. Includes `Retry-After` in seconds.                     |
| 500  | `INTERNAL_ERROR`          | Unexpected failure; the outcome may be unknown.                                         |
| 503  | `UNAVAILABLE`             | Temporary service failure.                                                              |
