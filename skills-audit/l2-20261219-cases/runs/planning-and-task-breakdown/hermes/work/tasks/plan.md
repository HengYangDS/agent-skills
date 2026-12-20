# Implementation Plan: Team Invitations

Source spec: none (request of 2026-12-19: email invite, accept link, roles).

## Overview

Workspace is empty, so the app's stack is unknown. This plan assumes an existing
SaaS app with: user accounts and login, organizations (tenants) with a membership
table, a transactional database, and an outbound mailer. File paths below are
placeholders for the repository's existing layers; map them to the real
counterparts before starting.

The feature lets an admin (or owner) invite a person by email with a role, sends
a single-use accept link, and lets the invitee join the organization with that
role.

## Architecture Decisions

- **Roles**: `owner`, `admin`, `member`. Invitations may carry `admin` or
  `member` only; `owner` is never invitable. `admin` can invite/revoke and manage
  `member`s; `owner` can additionally change admins and ownership.
- **Token**: 32 random bytes, base64url-encoded. Only its SHA-256 hash is stored;
  the raw token appears only in the emailed link. Single-use, 7-day expiry.
- **Email match**: invite is bound to the normalized email (trim + lowercase).
  Accepting requires a signed-in user whose verified email matches; a new user
  signs up first and is returned to the accept link.
- **One pending invite per (organization, email)**: enforced by a partial unique
  index. Resending rotates the token and expiry, invalidating the old link.
- **State is rows, not flags alone**: an invitation is accepted when
  `accepted_at` is set, revoked when `revoked_at` is set; expiry is derived from
  `expires_at`. A row with both accepted and revoked is impossible by
  construction (single `status` + transitions guarded in SQL).
- **Concurrency**: acceptance is one conditional UPDATE (`status = 'pending' AND
  expires_at > now()`), so two simultaneous accepts yield exactly one membership.

## Task List

### Phase 1: Data model and authorization core

- [ ] Task 1: Add the invitations table and migration

  **Description:** Create `invitations` (id, organization_id, email, role,
  token_hash, status, invited_by, expires_at, accepted_at, revoked_at,
  created_at). Partial unique index on (organization_id, lower(email)) where
  status = 'pending'. Index on token_hash.

  **Acceptance criteria:**
  - [ ] Migration applies cleanly and rolls back cleanly.
  - [ ] Inserting a second `pending` row for the same org and email (any case) fails with a uniqueness error.
  - [ ] A revoked or accepted row for the same email does not block a new pending invite.
  - [ ] `role` accepts only `admin` or `member`; `owner` is rejected by a check constraint.

  **Verification:** Run migration test suite; the three DB cases above pass.
  **Dependencies:** None. **Scope:** S (1 migration + 1 test file).

- [ ] Task 2: Single role/permission source

  **Description:** Define the role set and one `can(actor_role, action)` function
  covering invite, revoke, change_role, remove_member. No other file checks role
  strings directly.

  **Acceptance criteria:**
  - [ ] Table-driven test covers every (role, action) pair: owner all true; admin can invite/revoke member and read list but not change admins or owners; member all false.
  - [ ] Existing member-management endpoints still pass their tests after switching to this function.

  **Verification:** Focused unit tests + existing authorization tests.
  **Dependencies:** None. **Scope:** S (1-2 files + test).

- [ ] Task 3: Invite creation service and endpoint

  **Description:** Authenticated admin+ POST to create invite: normalize email,
  reject existing member (409), reject duplicate pending (409), generate token,
  store hash, respond with invite id and status (never the raw token).

  **Acceptance criteria:**
  - [ ] Admin or owner can invite `member`; owner can invite `admin`; admin inviting `admin` gets 403.
  - [ ] Member and unauthenticated callers get 403/401.
  - [ ] Inviting an existing member returns 409 and creates no row.
  - [ ] Inviting an email with a pending invite returns 409 and leaves the original row unchanged.
  - [ ] Response body and logs never contain the raw token.

  **Verification:** API tests for each status code; grep logs from the test run for the token string returns nothing.
  **Dependencies:** Tasks 1, 2. **Scope:** M (service, route, tests).

### Phase 2: Email and accept flow (vertical slice)

- [ ] Task 4: Send the invitation email

  **Description:** On successful invite creation, send an email containing the
  accept URL with the raw token. Delivery failure does not delete the invite;
  the response reports `email_sent: false` and resend (Task 7) recovers it.

  **Acceptance criteria:**
  - [ ] With a fake mailer, the sent message contains a URL whose token hashes to the stored `token_hash`, for the normalized recipient email.
  - [ ] When the mailer raises, the invite row still exists in `pending` state and the endpoint returns 201 with `email_sent: false`.

  **Verification:** Service tests with a stub mailer (success and failure).
  **Dependencies:** Task 3. **Scope:** S (1 mailer template + wiring + tests).

- [ ] Task 5: Accept-link landing and acceptance

  **Description:** GET accept page validates the token (exists, pending, not
  expired). If signed out, redirect to login/signup with return-to. Signed-in
  user with matching email confirms, then a conditional UPDATE flips it to
  accepted and inserts the membership with the invite's role.

  **Acceptance criteria:**
  - [ ] Valid token + matching verified email: membership created with the invited role; invite becomes `accepted`; second visit shows "already used".
  - [ ] Signed-in user whose email differs (case-insensitively) gets 403 and no membership.
  - [ ] Expired, revoked, or unknown token shows a single "invalid or expired" page, not an error.
  - [ ] Two concurrent accepts: exactly one succeeds; membership row count is 1.
  - [ ] A user already a member gets no duplicate membership row.

  **Verification:** Integration tests for the five cases, including a concurrent-accept test with two parallel requests.
  **Dependencies:** Tasks 1, 3. **Scope:** M (page + handler + tests).

- [ ] Task 6: Pending-invite list in the team settings

  **Description:** Team settings shows pending invites (email, role, expiry) to
  admin+ and an empty state otherwise.

  **Acceptance criteria:**
  - [ ] Admin sees email, role, expiry date for each pending invite; accepted/revoked/expired are excluded.
  - [ ] Member and non-member see nothing.

  **Verification:** View/route test for admin and member; snapshot or accessible-name assertions.
  **Dependencies:** Task 3. **Scope:** S (1 view + tests).

### Checkpoint: after Tasks 1-6

- [ ] Full flow works once end to end: invite by admin -> email captured by fake mailer -> link opened -> accept -> invited user is a member with the role.
- [ ] All tests pass and the app builds.

### Phase 3: Lifecycle and protection

- [ ] Task 7: Resend and revoke

  **Description:** Admin+ can resend (rotate token and push expiry to now + 7d)
  and revoke (status -> revoked) a pending invite. Both are refused for
  non-pending invites.

  **Acceptance criteria:**
  - [ ] After resend, the old token is rejected and the new token is accepted once.
  - [ ] After revoke, the accept link is rejected and the invite disappears from the pending list.
  - [ ] Operations on an accepted or revoked invite return 409.

  **Verification:** API tests.
  **Dependencies:** Tasks 3, 5. **Scope:** S (2 handlers + tests).

- [ ] Task 8: Last-owner and role-change guards

  **Description:** Ensure role changes and member removal cannot leave an
  organization with zero owners, and that invitations are the only path that
  grants the invited role.

  **Acceptance criteria:**
  - [ ] Demoting or removing the last owner returns 409/422 and changes nothing.
  - [ ] An admin cannot change or remove an owner or another admin (403).

  **Verification:** Authorization tests on the existing endpoints.
  **Dependencies:** Task 2. **Scope:** S (guards + tests).

### Checkpoint: Complete

- [ ] Every acceptance criterion above is ticked with a passing test that names it.
- [ ] End-to-end test covers invite, accept, resend, revoke, expiry.
- [ ] No raw token appears in responses, logs, or database.

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Token leakage via logs/referrer | High | Store hash only; accept page sets `Referrer-Policy: no-referrer`; test asserts token absent from logs. |
| Email ownership not verified | High | Require a verified matching email before acceptance (Task 5). |
| Open redirect via return-to parameter | Med | Allow only relative paths; test that external URLs are rejected. |
| Invite to wrong role | Med | Role check constraint + admin cannot invite admin. |
| Stack differs from assumption | Med | Confirm auth, org/membership, mailer, and test conventions before Task 1. |

## Open Questions

- What are the existing roles and how does the membership table model them?
- Is email verification already required at signup? If not, Task 5 needs a "verify first, then accept" step.
- What is the product's invite lifetime and max pending count? Defaults above: 7 days, one per email.
- Does the app have a background job runner for expired-invite cleanup, or is expiry purely on read?

## Review Focus

- [ ] Return-to URL handling (open redirect) — Task 5.
- [ ] Concurrent acceptance races — Task 5.
- [ ] Token exposure in logs, responses, and referrer headers — Tasks 3, 4, 5.
- [ ] Last-owner removal and admin privilege escalation — Task 8.

_Review Focus is checked once the stack is known; an unlisted requirement (e.g. SSO-only accounts) must still leave membership unchanged on accept failure._
