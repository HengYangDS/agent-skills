# Implementation Plan: Team Invitations

An authorized teammate invites one person by email, choosing a role for one team. The recipient opens the link, signs in or registers, and explicitly accepts. Only then does the recipient gain the selected permissions in that team.

## Decisions to confirm before implementation

The workspace contains no application source or product spec. These are proposed defaults, not claims about the app. Before Task 1, the product owner should confirm the policy below and the implementer should map the named surfaces to the app's actual files, test commands, and build command. Reuse the app's identity, membership, authorization, and email services where available.

| Question                  | Proposed default                                                                                                                  |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Who can grant which role? | Owners can invite Admins or Members. Admins can invite Members. Members and outsiders cannot invite. The form defaults to Member. |
| Who can accept?           | An account with a verified email matching the invitation under the app's email comparison rules. New users can register first.    |
| How long is a link valid? | Seven days from issue. At the expiry instant, a fresh invitation is required.                                                     |
| What if access changes?   | Recheck the inviter's authority at acceptance. Preserve any existing membership and its role.                                     |

Scope: one address per invitation. Bulk invitations, custom roles, ownership transfer, and a general invitation management screen are out of scope.

## Task list

Use [the execution checklist](todo.md) to track tasks and checkpoints. Each task includes its focused tests. S means roughly 1–2 files; M means 3–5, including tests. Split a larger change before starting it. Keep delivery in a test mailbox until the complete journey passes.

### Phase 1: Issue a valid invitation

#### Task 1: Limit role grants

Use the team's permission policy to determine which roles the current user can offer.

**Depends on:** None. **Scope:** S — team authorization policy and policy tests.

**Acceptance criteria:**

- [ ] For every inviter role, the allowed set exactly matches the confirmed grant table.
- [ ] A user who owns team A but is a Member of team B has only Member privileges in B.

**Verify:** Run a table-driven policy test for every inviter and target role, including an unknown role and an outsider.

#### Task 2: Issue one pending invitation

Create the invitation on the server using Task 1 and the app's email validation rules.

**Depends on:** 1. **Scope:** M — invitation storage, migration, issuance service, and integration tests.

**Acceptance criteria:**

- [ ] A valid request stores the team, inviter, normalized email, granted role, expiry, pending state, and digest of a random single-use token. Membership is unchanged.
- [ ] Invalid addresses, disallowed grants, and existing members produce distinct sender-facing errors with no invitation or mail request.
- [ ] Concurrent requests for the same team and equivalent email yield one active invitation and one delivery request. Another team can invite that address independently; an expired invitation can be replaced.

**Verify:** Submit two equivalent addresses concurrently, inspect the stored records and delivery requests, then advance a test clock to expiry and issue again.

**Checkpoint A:** An authorized request creates exactly one pending invitation; denied requests leave team data unchanged.

### Phase 2: Send the email

#### Task 3: Deliver the invitation link

Connect successful issuance to the email service using the configured application origin.

**Depends on:** 2. **Scope:** M — send handler, mail adapter, invitation template, and mail tests.

**Acceptance criteria:**

- [ ] The test mailbox receives one message addressed to the invitee with the correct team, role, expiry, and HTTPS acceptance link.
- [ ] The link resolves to the stored invitation. The sender response and application logs contain neither the raw token nor the full link.

**Verify:** Inspect a captured message and resolve its token against the test record. Inspect the corresponding response and captured logs.

#### Task 4: Recover from a failed send

Allow an authorized sender to retry a confirmed delivery failure without creating a second invitation.

**Depends on:** 3. **Scope:** S — delivery failure handling and mail tests.

**Acceptance criteria:**

- [ ] A rejected send returns a retryable failure rather than success and grants no access.
- [ ] A successful retry rechecks authority, replaces the failed token, and leaves one usable link for the original team, email, and role.

**Verify:** Configure the test mailer to reject once, then accept. Check the invitation count and resolve both tokens; only the replacement works.

#### Task 5: Invite from team settings

Add an email field, a role selector, and a send action in the selected team's settings.

**Depends on:** 1, 4. **Scope:** M — team settings, invite form, request client, and UI tests.

**Acceptance criteria:**

- [ ] The form offers exactly the roles allowed by Task 1, with the confirmed default selected. Users with no grants see no invite action.
- [ ] The form prevents repeat submission while sending and reports success only after the mail service accepts the request.
- [ ] Validation, duplicate, and existing-member errors explain what to do next. A failed send retains the address and role for retry.

**Verify:** Use team settings as an Owner and a Member. Exercise invalid input, a duplicate, and a failed send followed by retry; inspect the mailbox.

**Checkpoint B:** A sender can choose a role and send one correct email from the UI. The recipient still has no membership.

### Phase 3: Open the link safely

#### Task 6: Resume after authentication

Return signed-out recipients to the same invitation after sign-in or registration and email verification.

**Depends on:** 3. **Scope:** M — invitation route, authentication return flow, and browser tests.

**Acceptance criteria:**

- [ ] Both an existing user and a new registrant return to the original invitation without reopening the email.
- [ ] Opening, previewing, or refreshing the link leaves the invitation pending and the membership list unchanged.

**Verify:** Open the captured link in a signed-out browser for each account path. Compare the invitation and roster before and after authentication.

#### Task 7: Show the recipient a confirmation

Check the invitation and verified account on the server before displaying team details.

**Depends on:** 6. **Scope:** M — invitation lookup, confirmation view, and route tests.

**Acceptance criteria:**

- [ ] The matching verified recipient sees the team, offered role, and an explicit Accept action.
- [ ] A mismatched or unverified account gets a switch-account or verification prompt without private team details.
- [ ] Invalid, expired, and used links show a non-actionable state with a recovery step and grant no access.

**Verify:** Open fresh fixtures for each state, including one exactly at expiry. Check the displayed actions and verify the roster stays unchanged.

**Checkpoint C:** Only the intended, verified recipient can reach confirmation; viewing the link never joins the team.

### Phase 4: Join with the selected role

#### Task 8: Redeem the invitation once

Handle explicit acceptance in one transaction. The stored invitation supplies the team and role; the signed-in account supplies the member identity.

**Depends on:** 1, 2, 7. **Scope:** M — acceptance handler, membership transaction, and integration tests.

**Acceptance criteria:**

- [ ] At submission, the server rechecks the token, pending state, expiry, verified email, and inviter's current grant authority. A failed check leaves both records unchanged.
- [ ] Success creates exactly one membership with the stored role and marks the invitation accepted. A failed write rolls back both changes.
- [ ] Concurrent acceptance, replay, or membership created after issuance leaves at most one membership and preserves any existing role.

**Verify:** Submit directly with changed role or team fields, switch accounts after preview, revoke the inviter's grant, and cross the expiry boundary. Race two valid submissions and simulate a failed membership write; inspect both records after each case.

#### Task 9: Open the joined team

Wire the confirmation action to redemption and refresh the recipient's team permissions.

**Depends on:** 8. **Scope:** M — confirmation action, team navigation, permission refresh, and UI tests.

**Acceptance criteria:**

- [ ] Accept opens the invited team. After reload, the roster shows the recipient once with the offered role.
- [ ] A stale confirmation reports the server's refusal without showing a successful join. Reopening a used link cannot grant access again.

**Verify:** Accept from the browser, reload, and inspect the roster. Repeat with an invitation that expires while the page is open.

#### Task 10: Prove effective permissions

Exercise the complete journey with real application permission checks, not just role labels.

**Depends on:** 5, 9. **Scope:** S — end-to-end invitation tests and account fixtures.

**Acceptance criteria:**

- [ ] An existing user invited as Member can use a member-only feature but cannot invite another person, including by direct request.
- [ ] A new registrant invited as Admin can invite a Member after verification and acceptance, within the confirmed grant policy.
- [ ] In both journeys, access to a second team is identical before and after acceptance.

**Verify:** Run both journeys from team settings through the captured email in separate browser sessions. Assert the actual server decisions in both teams.

**Checkpoint D:** Both journeys pass, all task criteria are met, and the release checks in [the checklist](todo.md) are complete.

## Sequencing and risks

After Task 3, delivery recovery and the sender form (4–5) can proceed alongside the recipient flow (6–9) once the link format is agreed. Task 10 needs both paths. Keep shared schema changes sequential.

| Risk                                                     | Impact                              | Control                                                                                                                 |
| -------------------------------------------------------- | ----------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| A forwarded link or mail preview joins the wrong account | Unauthorized access                 | Verified identity and explicit acceptance (6–8)                                                                         |
| An inviter loses authority while the email is in transit | Excess privileges                   | Recheck the grant at redemption (8)                                                                                     |
| Retries or races duplicate access                        | Conflicting roles or unusable links | One active invitation, one membership, atomic redemption (2, 4, 8)                                                      |
| An incomplete flow reaches customers                     | Recipients receive unusable links   | Keep sends in the test mailbox until Checkpoint D. If rollout fails, pause new sends and preserve existing memberships. |
