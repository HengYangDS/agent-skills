Type: task
Status: open
Blocked by:

# Inventory every consumer of var/billing.db and the retention rules on its data

## Question

What still depends on `var/billing.db`, and what retention rules apply to the billing data it holds, so the old store can be retired safely?

Inventory, and record the result under the answer: every process, script, cron job, report, dashboard, backup and person that reads or writes `var/billing.db` (including ad-hoc analyst queries and reporting copies); where backups of the file live; the retention period and any legal or accounting requirement that sets it; and who owns the decision to delete the file. This is fact-gathering work that unblocks the retirement decision; it decides nothing by itself.

## Answer

<!-- appended when resolved -->
