# Team Invitations — Task Checklist

Details, acceptance criteria, and verification for each task are in `tasks/plan.md`.

## Phase 1: Foundation

- [ ] Task 1: Role values and permission matrix
- [ ] Task 2: Invitation table and migration
- [ ] Task 3: Invitation token and lifecycle domain logic

## Checkpoint: Foundation

- [ ] Migration applies and rolls back
- [ ] Permission matrix and lifecycle unit tests pass
- [ ] Full existing test suite passes
- [ ] Role matrix reviewed with the human

## Phase 2: Core flow

- [ ] Task 4: Create invitation endpoint and send email
- [ ] Task 5: Accept invitation endpoint
- [ ] Task 6: List, resend, and revoke invitations

## Checkpoint: Core flow

- [ ] API invite → accept creates a membership with the invited role
- [ ] Expired, revoked, reused, and wrong-email links are rejected
- [ ] Full test suite passes; no token appears in logs

## Phase 3: Roles, UI, and hardening

- [ ] Task 7: Role management for existing members
- [ ] Task 8: Invite UI in team settings
- [ ] Task 9: Accept invitation page
- [ ] Task 10: Audit events, metrics, and email-failure visibility
- [ ] Task 11: End-to-end, security, and documentation pass

## Checkpoint: Complete

- [ ] All acceptance criteria met
- [ ] Full test suite, build, lint, and format pass
- [ ] End-to-end invite flow works for new and existing users
- [ ] Human review completed before merge and deploy
