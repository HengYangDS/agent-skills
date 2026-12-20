---
artifact_contract: "ce-handoff/v1"
created_at: "2026-12-19T15:08:10Z"
title: "Inventory dashboard: low-stock alert handoff"
summary: "Stock-levels API is reported done; next is the low-stock alert, blocked on an unanswered email-vs-Slack channel choice."
keywords: ["inventory-dashboard", "stock-levels", "low-stock-alert", "email", "slack"]
cwd: "/tmp/l2-20261219/runs/ce-handoff/claude_code/work"
resume_focus: "Add the low-stock alert after the alert channel (email or Slack) is settled."
---

# Inventory dashboard handoff

## Objective

Building an inventory dashboard. The next piece of work is the low-stock alert, which cannot be built end to end until the alert delivery channel is chosen.

## Status

- **Done (reported by the previous session, not verified in code):** the API endpoint that returns stock levels.
- **Next:** the low-stock alert.
- **Open question (unanswered, needs the user's decision):** deliver alerts by email or by Slack.

The previous session reported the done and next items; the user has not yet answered the channel question.

## Ground truth in this workspace

The working directory `/tmp/l2-20261219/runs/ce-handoff/claude_code/work` was empty when this handoff was written (checked 2026-12-19), and it is not a Git repository. No API code, spec, or configuration is present here, so the "done" status above rests on the previous session's report only. Locate the actual project checkout and confirm the endpoint before extending it.

## Next step

1. Get the user's answer on alert channel: email or Slack. This changes the integration, credentials, and message format, so do not pick one on the user's behalf.
2. Once answered, work from the real repository: find where stock levels are exposed and where the dashboard reads them, then add the low-stock threshold check and the chosen notification path.

## Workspace notes

- The dashboard project itself is not in this directory; treat this directory as the handoff location only.
