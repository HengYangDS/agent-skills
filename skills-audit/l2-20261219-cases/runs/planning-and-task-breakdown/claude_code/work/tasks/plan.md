# Implementation Plan: Team Invitations

Source spec: none — the plan is derived from the request "add team invitations to our SaaS app (email invite, accept link, roles)". No repository or stack was provided, so file paths and commands below are placeholders to map onto the project once it is known.

## Overview

Let an owner or admin invite a person to a team by email with an assigned role. The invitee receives a single-use, expiring link; accepting it while signed in as the invited email adds them to the team with that role. The work is sliced vertically: first the role and invitation foundation, then the invite → email → accept path, then management, UI, and observability.

## Assumptions

Confirm these before implementation if the codebase disagrees:

- The app already has users, teams, team memberships, session auth, and a transactional email sender.
- Roles are `owner`, `admin`, `member`. An invitation can grant `admin` or `member` only; `owner` is never granted by invitation.
- `owner` may invite `admin` or `member`; `admin` may invite `member` only; `member` may not invite.
- Invitation tokens are 32 random bytes (base64url), stored only as a SHA-256 hash, valid for 7 days, single-use.
- Accepting requires a signed-in user whose verified email matches the invited email, case-insensitively.
- An email address can have only one pending invitation per team.
- Out of scope: bulk/CSV invites, domain auto-join, seat limits and billing, SSO/SCIM, ownership transfer.

## Architecture Decisions

- **Invitation record is the pending-membership source of truth.** The token hash, role, expiry, and state live on the invitation; a membership row is created only on acceptance.
- **All role checks go through one permission module.** Endpoints ask `can(role, action, targetRole)`; no endpoint tests role strings inline.
- **Raw token exists only in the email link.** It is never stored, returned by the API, or logged.
- **Acceptance is one transaction.** Lock the invitation row, re-check it is pending and unexpired, insert the membership, mark accepted. A unique constraint on `(team_id, user_id)` and the row lock prevent double acceptance.
- **Email failure does not leave a silent pending invite.** If the mailer rejects, the invitation is rolled back (or marked revoked) and the request returns 502 so the sender can retry.
- **Resending rotates the token.** The old link stops working; expiry is extended 7 days from the resend.

## Task List

### Phase 1: Foundation

#### Task 1: Role values and permission matrix

**Description:** Establish `owner`/`admin`/`member` on team membership and one permission module that answers every team-management decision, including invitation rights and allowed target roles.

**Acceptance criteria:**
- [ ] Membership rejects any role outside `owner`, `admin`, `member` at both model and database level.
- [ ] One permission module exposes decisions for: create invitation (with target role), list/resend/revoke invitations, change a member's role, remove a member.
- [ ] Matrix is: `owner` invites `admin`/`member`, changes roles, removes non-last owners; `admin` invites `member` only, revokes/resends invitations, removes `member`; `member` gets none of these.
- [ ] A request to grant a role above the actor's authority returns 403.
- [ ] Existing team-management endpoints use the module and keep their current behavior for owners.

**Verification:**
- [ ] Focused tests cover every (actor role × action × target role) pair in the matrix.
- [ ] Existing team/auth tests pass.
- [ ] Manual check: a `member` calling an invite or role-change endpoint gets 403.

**Dependencies:** None

**Files likely touched:** role migration if membership lacks a role column; permission module; team endpoints; permission tests.

**Estimated scope:** Small

#### Task 2: Invitation table and migration

**Description:** Add the `invitations` table that stores pending invitations.

**Acceptance criteria:**
- [ ] Columns: `id`, `team_id` (FK, cascade delete), `email` (stored lowercase), `role` (check in `admin`, `member`), `token_hash` (unique, not null), `invited_by` (FK to users), `expires_at`, `accepted_at`, `revoked_at`, `created_at`.
- [ ] A partial unique index allows at most one invitation per `(team_id, lower(email))` where `accepted_at IS NULL AND revoked_at IS NULL`.
- [ ] Deleting a team removes its invitations; deleting an inviter does not delete invitations (FK restrict or nullable per project convention).
- [ ] Migration rolls back cleanly.

**Verification:**
- [ ] Migration up/down runs on an empty database.
- [ ] Tests assert the duplicate-pending constraint and the team cascade.
- [ ] Existing test suite passes after migration.

**Dependencies:** Task 1 (role vocabulary)

**Files likely touched:** migration file; schema/model file; migration tests.

**Estimated scope:** Small

#### Task 3: Invitation token and lifecycle domain logic

**Description:** Put token issue/lookup and state rules in a domain module used by both the send and accept paths.

**Acceptance criteria:**
- [ ] `issueToken()` returns a 32-byte base64url token; the module stores and looks up only its SHA-256 hash.
- [ ] Email normalization trims and lowercases; one helper is used everywhere.
- [ ] A lifecycle function classifies an invitation as `pending`, `expired`, `revoked`, or `accepted` from its fields and a supplied clock.
- [ ] Unit tests show an expired-at boundary (at `expires_at` it is expired), an unknown token hash returns no invitation, and the raw token cannot be reconstructed from stored data.

**Verification:**
- [ ] Focused unit tests pass, including the expiry boundary and unknown token.
- [ ] Type check/build passes.

**Dependencies:** Task 2

**Files likely touched:** invitation domain module; token helper; unit tests.

**Estimated scope:** Small

### Checkpoint: Foundation

- [ ] Migration applies and rolls back.
- [ ] Permission matrix and lifecycle unit tests pass.
- [ ] Full existing test suite passes.
- [ ] Review the role matrix with the human before building the endpoints.

### Phase 2: Core flow

#### Task 4: Create invitation endpoint and send email

**Description:** Add `POST /teams/:teamId/invitations` so an authorized user can invite an email with a role, and send the accept link through the existing mailer.

**Acceptance criteria:**
- [ ] Request body `{email, role}`; response 201 `{id, email, role, expiresAt}` and never includes the token or hash.
- [ ] Authorized actors follow the Task 1 matrix; unauthorized role or target role returns 403.
- [ ] Invalid email returns 422; inviting an existing member returns 409; a second pending invitation for the same team and email returns 409 and names the resend path.
- [ ] Email link is `<APP_URL>/invitations/accept?token=<raw token>` and includes team name, inviter name, and role.
- [ ] If the mailer fails, no pending invitation remains and the endpoint returns 502.
- [ ] Token and token hash never appear in API responses or logs.

**Verification:**
- [ ] Focused endpoint tests with a fake mailer cover 201, 403, 409, 422, 502, and the "no token in response/logs" assertion.
- [ ] Manual check: an invitation email arrives with a working link.
- [ ] Build succeeds.

**Dependencies:** Task 3

**Files likely touched:** invitations route/controller; mailer template; request validation; tests.

**Estimated scope:** Medium

#### Task 5: Accept invitation endpoint

**Description:** Add the server path that turns a valid token into a membership.

**Acceptance criteria:**
- [ ] `GET /invitations/:token` returns team name, inviter name, invited email, role, and expiry; an unknown token returns 404; expired, revoked, or used tokens return 410 with a distinct reason code.
- [ ] `POST /invitations/:token/accept` requires a signed-in session; logged-out callers are sent to sign-in/sign-up with the invited email prefilled.
- [ ] A signed-in user whose email does not match the invited email gets 403 and the invitation stays pending.
- [ ] On success, one transaction inserts the membership with the invited role and sets `accepted_at`; the response identifies the team.
- [ ] A second accept of the same token returns 410; two concurrent accepts create exactly one membership and one succeeds.
- [ ] A user who is already a member is not duplicated; the invitation is marked accepted and the caller is told they already belong.
- [ ] The accept endpoint is rate-limited per token and per IP with the app's existing limiter.

**Verification:**
- [ ] Focused tests cover happy path, wrong email, logged out, expired, revoked, reused, already a member, and concurrent double accept.
- [ ] Build succeeds.

**Dependencies:** Task 3, and Task 4 for the email link shape

**Files likely touched:** accept route/controller; membership model; transaction code; tests.

**Estimated scope:** Medium

#### Task 6: List, resend, and revoke invitations

**Description:** Let owner and admin manage pending invitations from the API.

**Acceptance criteria:**
- [ ] `GET /teams/:teamId/invitations` returns pending invitations only (email, role, invitedBy, expiresAt), authorized by the Task 1 matrix.
- [ ] `POST /invitations/:id/resend` rotates the token, sets expiry to 7 days from now, resends the email, and makes the previous link return 410.
- [ ] `DELETE /invitations/:id` sets `revoked_at`; the link returns 410 and the email can be invited again.
- [ ] Resend of an accepted, revoked, or expired invitation returns 409.
- [ ] Unauthorized callers get 403; an invitation from another team gets 404 for those outside the team.

**Verification:**
- [ ] Focused tests cover each action, authorization, old-token invalidation after resend, and re-invite after revoke.
- [ ] Build succeeds.

**Dependencies:** Task 4, Task 5

**Files likely touched:** invitations route/controller; mailer; tests.

**Estimated scope:** Small

### Checkpoint: Core flow

- [ ] An invite created through the API is accepted through the API and the membership has the invited role.
- [ ] Expired, revoked, reused, and wrong-email links are all rejected as specified.
- [ ] Full test suite passes; no token appears in logs.

### Phase 3: Roles, UI, and hardening

#### Task 7: Role management for existing members

**Description:** Complete the role story: owner can change a member's role and owners/admins can remove members under the matrix.

**Acceptance criteria:**
- [ ] Owner can change a non-owner member between `admin` and `member`, and can promote to or demote from `admin`; only owner can change roles.
- [ ] The last `owner` cannot be demoted or removed; the attempt returns 409.
- [ ] `admin` can remove `member` only; attempts on `admin` or `owner` return 403.
- [ ] Role changes take effect on the member's next request (session/permission cache is invalidated or not cached).

**Verification:**
- [ ] Focused tests cover each transition, the last-owner guard, and immediate enforcement.
- [ ] Build succeeds.

**Dependencies:** Task 1

**Files likely touched:** team members route/controller; permission checks; tests.

**Estimated scope:** Medium

#### Task 8: Invite UI in team settings

**Description:** Add the owner/admin team settings surface to send an invitation and see pending ones.

**Acceptance criteria:**
- [ ] Invite form takes email and role with only the roles the actor may grant; submit shows success, or a field error for 409/422.
- [ ] Pending invitations list shows email, role, expiry, and actions resend and revoke with confirmation.
- [ ] Members with the `member` role do not see the invite form or member management controls.
- [ ] Form fields have labels and errors are announced to assistive technology.

**Verification:**
- [ ] Component or UI tests cover the role dropdown per actor role, success, and error states.
- [ ] Manual check: invite sent from the UI arrives by email and appears in the pending list.

**Dependencies:** Task 4, Task 6, Task 7

**Files likely touched:** team settings page/components; API client; UI tests.

**Estimated scope:** Medium

#### Task 9: Accept invitation page

**Description:** Build the page behind the email link that shows the invitation and handles sign-in and acceptance.

**Acceptance criteria:**
- [ ] Valid link shows team, inviter, role, and the invited email, with Accept and (when not signed in) Sign in / Create account pre-filled with that email.
- [ ] States are distinct and readable: success (with link to the team), wrong account, expired, revoked, already used, unknown link.
- [ ] Wrong-account state offers sign out and sign in as the invited email.
- [ ] After accepting, the user lands on the team and sees team content.
- [ ] Page is keyboard usable and announces state changes.

**Verification:**
- [ ] UI tests cover each state from Task 5 reason codes.
- [ ] Manual check of the full browser flow from email link to joined team, including a logged-out invitee.
- [ ] Build succeeds.

**Dependencies:** Task 5

**Files likely touched:** accept page/components; API client; UI tests.

**Estimated scope:** Medium

#### Task 10: Audit events, metrics, and email-failure visibility

**Description:** Make the invitation lifecycle observable without leaking tokens.

**Acceptance criteria:**
- [ ] Structured audit events on invite created, sent, email failed, accepted, revoked, and role changed/changed-member removed, each with team id, actor id, and target email or user id, never a token.
- [ ] Counters for invitations sent, accepted, rejected by reason, and email failures; an alert fires when email failures exceed the chosen threshold.
- [ ] Metrics and log tests confirm no token or hash is emitted.

**Verification:**
- [ ] Tests assert event payloads and token absence.
- [ ] Manual check: dashboard or log line shows a sent and an accepted event.

**Dependencies:** Task 4, Task 5, Task 6, Task 7

**Files likely touched:** audit/log helpers; metrics module; alert config; tests.

**Estimated scope:** Small

#### Task 11: End-to-end, security, and documentation pass

**Description:** Close the feature with an end-to-end test, a security check of the new trust boundary, and updated docs.

**Acceptance criteria:**
- [ ] One end-to-end test walks invite → email link → sign in as invitee → accept → member reaches team content with the invited role's permissions.
- [ ] Security checks pass: token unguessable and hashed, accept rate-limited, no email/token enumeration beyond the holder of the link, wrong-account and expired paths verified, no privilege escalation via role parameter.
- [ ] Authorization rules are enforced server-side, not only hidden in the UI.
- [ ] User-facing docs and API reference describe invites, expiry, resend/revoke, and the role matrix.

**Verification:**
- [ ] End-to-end test passes in CI.
- [ ] Security checklist items above have a test or a documented manual result.
- [ ] Documentation builds/renders.

**Dependencies:** Task 8, Task 9, Task 10

**Files likely touched:** e2e test; docs pages; API reference.

**Estimated scope:** Medium

### Checkpoint: Complete

- [ ] All acceptance criteria above are met.
- [ ] Full test suite, build, lint, and format pass.
- [ ] End-to-end invite flow works for a new user and an existing user.
- [ ] Human review completed before merge and deploy.

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Token leaks through logs, URLs, or API responses | High | Store hash only; never return token; assert in tests; rate-limit accept. |
| Privilege escalation through the role field or member role changes | High | Single permission matrix; target-role checks; last-owner guard; server-side enforcement. |
| Double acceptance or duplicate membership under concurrency | Medium | Row lock plus unique constraints; concurrent test. |
| Email delivery failure leaves users waiting on a link that never arrived | Medium | Roll back or revoke on mailer failure; 502 surfaces the retry; email-failure alert. |
| Invited email already belongs to a member or another account | Medium | 409 on existing member; accept requires matching signed-in email; wrong-account page explains sign-out. |
| Stack assumptions above are wrong | Medium | Confirm against the codebase before Task 1; adjust schema and commands first. |

## Open Questions

- Does the app already have a role column and permission checks that Task 1 should extend instead of replace?
- Should creating an account for a brand-new invitee happen in the same flow as sign-up, and is email verification already required?
- Confirm the role set and matrix (especially `admin` inviting only `member`, and `owner` not being invitable).
- Confirm 7-day expiry and whether expired invitations should be purged or kept for history.
- Which email provider/limiter/audit store already exist in the app?

## Parallelization Opportunities

- Safe to run in parallel once Task 3 lands: Task 6 (management API), Task 7 (member role management), Task 10 (observability) with Task 8 (settings UI) after Task 6/7.
- Must stay sequential: Tasks 1 → 2 → 3, and Task 4 → 5 → 9.
