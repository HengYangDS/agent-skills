# Team Invitations: Execution Checklist

Each link opens the task's acceptance criteria and verification steps in [the plan](plan.md). Check off a task only after its criteria pass at runtime, its focused tests cover success and failure, and formatting and lint pass. At each checkpoint, run the affected suites and application build, then demonstrate the stated result.

- [ ] Before implementation: confirm the proposed policy with the product owner and identify the repository's test and build commands.

## Issue

- [ ] [Task 1: Limit role grants](plan.md#task-1-limit-role-grants)
- [ ] [Task 2: Issue one pending invitation](plan.md#task-2-issue-one-pending-invitation)
- [ ] **Checkpoint A:** Compare the pending record, delivery request, and unchanged roster for allowed and denied requests.

## Send

- [ ] [Task 3: Deliver the invitation link](plan.md#task-3-deliver-the-invitation-link)
- [ ] [Task 4: Recover from a failed send](plan.md#task-4-recover-from-a-failed-send)
- [ ] [Task 5: Invite from team settings](plan.md#task-5-invite-from-team-settings)
- [ ] **Checkpoint B:** Demonstrate a successful retry from team settings with one message in the test mailbox.

## Open

- [ ] [Task 6: Resume after authentication](plan.md#task-6-resume-after-authentication)
- [ ] [Task 7: Show the recipient a confirmation](plan.md#task-7-show-the-recipient-a-confirmation)
- [ ] **Checkpoint C:** Demonstrate both account paths and the wrong-account prompt without consuming the link.

## Join

- [ ] [Task 8: Redeem the invitation once](plan.md#task-8-redeem-the-invitation-once)
- [ ] [Task 9: Open the joined team](plan.md#task-9-open-the-joined-team)
- [ ] [Task 10: Prove effective permissions](plan.md#task-10-prove-effective-permissions)
- [ ] **Checkpoint D:** Run both journeys and the full regression suite. Verify migration and rollback on test data, review access checks and redacted delivery logs, update user guidance, and obtain human review before release.
