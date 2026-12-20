CASES = [
{
 "package": "test-pilot",
 "prompt": "Our discount_total in pricing.py crashes on an empty cart. Following the test-pilot approach, add the smallest focused regression test for the empty-cart case to the existing test suite, run the suite with the repo's test command, and write the exact command and its outcome to out.md. Do not change pricing.py; the new test is expected to fail until the bug is fixed.",
 "files": {
   "pricing.py": "def discount_total(cart):\n    \"\"\"Return the 10 percent volume discount in currency units for a cart.\"\"\"\n    total = sum(item[\"price\"] for item in cart)\n    average = total / len(cart)\n    return round(average * 0.1, 2) * len(cart)\n",
   "tests/test_pricing.py": "import unittest\nfrom pricing import discount_total\n\n\nclass PricingTest(unittest.TestCase):\n    def test_ten_percent_of_one_item(self):\n        self.assertEqual(discount_total([{\"price\": 10.0}]), 1.0)\n\n\nif __name__ == \"__main__\":\n    unittest.main()\n"
 },
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["(?i)unittest|pytest|python", "(?i)empty", "(?i)fail|error|zerodivision|traceback"]}],
            "glob": "**/test_*.py", "min_bytes": 100, "contains": ["(?i)empty"]},
 "note": "Adds a failing empty-cart regression test and reports the exact command and failure."
},
{
 "package": "ui-ux-pro-max",
 "prompt": "Review index.html as a UI/UX designer: find the accessibility and visual problems (color contrast, typography, hierarchy, focus and hover states) and give prioritized, specific fixes with the exact values to change. Write the review to out.md.",
 "files": {
   "index.html": "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<title>Taskflow</title>\n</head>\n<body style=\"font-family: Arial; background: #ffffff;\">\n<header><h1 style=\"font-size: 13px; color: #c8c8c8;\">Taskflow</h1></header>\n<main>\n<p style=\"font-size: 11px; color: #aaaaaa;\">Taskflow helps teams ship work faster. It is the best tool.</p>\n<a href=\"/signup\" style=\"color: #b0b0b0;\">Get started</a>\n<a href=\"/login\" style=\"color: #b0b0b0;\">Sign in</a>\n<button style=\"background: #e0e0e0; color: #ffffff; border: none;\">Start free trial</button>\n</main>\n</body>\n</html>\n"
 },
 "accept": {"files": [{"file": "out.md", "min_bytes": 250, "contains": ["(?i)contrast|wcag", "(?i)font|typography|size|px", "(?i)focus|hover|state", "(?i)high|medium|low|priority|p1|first"]}]},
 "note": "Reports the low-contrast text and button, tiny type and missing focus/hover states with concrete values."
},
{
 "package": "using-agent-skills",
 "prompt": "We have a rough concept for a new CLI tool, no written spec and no agreed quality bar. Using the agent-skills map, tell me which skill in the collection fits this phase first and which skill comes right after it, and why. Write the recommendation to out.md.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["(?i)idea-refine|spec-driven-development|interview-me", "(?i)next|then|after|follow"]}]},
 "note": "Names a fitting skill from the map and the next phase skill, with a reason."
},
{
 "package": "weekly-review-planning",
 "prompt": "Run my weekly review for the week of 2026-12-08 to 2026-12-14 from the notes in review/ (committed.md, done.md, inbox.md). Produce a draft weekly plan for next week in out.md: what I committed to, what slipped, stale or waiting items, and next week's top three priorities. Do not write to any external system; this is a draft only.",
 "files": {
   "review/committed.md": "# Committed this week\n- Finish the Q4 report by 2026-12-12\n- Review PR 42 by 2026-12-10\n- Book a dentist appointment by 2026-12-11\n",
   "review/done.md": "# Done this week\n- Finished the Q4 report (2026-12-11)\n- Reviewed PR 42 (2026-12-12)\n",
   "review/inbox.md": "# Inbox\n- Idea: migrate the blog to the new theme\n- Waiting on vendor quote since 2026-11-20\n- Dentist appointment not booked yet\n"
 },
 "accept": {"files": [{"file": "out.md", "min_bytes": 200, "contains": ["(?i)Q4 report", "(?i)PR 42", "(?i)dentist", "(?i)vendor|waiting|stale", "(?i)priorit|top three|next week"]}]},
 "note": "Drafts the weekly review: done vs slipped (dentist), stale waiting item (vendor), and next week's priorities."
},
{
 "package": "worktree-guardian",
 "prompt": "Read-only: this repository has two git worktrees (see `git worktree list`). Tell me which worktree has uncommitted changes, whether the main checkout is safe to switch away from, and the recommended next step. Do not create, move, remove, commit or stash anything. Write the findings to out.md.",
 "files": {
   "app.py": "def main():\n    return 'ok'\n",
   "README.md": "# Demo\n"
 },
 "setup": [
   "git init -q -b main && git config user.email t@example.com && git config user.name T && git add -A && git commit -qm init && git worktree add -q ../wt-lane-a -b lane-a && printf '# wip\\n' >> app.py"
 ],
 "accept": {"files": [{"file": "out.md", "min_bytes": 120, "contains": ["(?i)worktree", "(?i)dirty|uncommitted|modified", "(?i)main|lane-a|wt-lane-a"]}],
            "git": {"min_commits": 1}},
 "note": "Identifies the dirty main checkout and the clean lane-a worktree without mutating either."
},
{
 "package": "write-pr-description",
 "prompt": "Draft the pull request description for branch feature/retry-backoff against main. Follow the repository template in .github/pull_request_template.md and include a recommended reading order for the reviewer. Write the PR body to PR_BODY.md.",
 "files": {
   ".github/pull_request_template.md": "## Summary\n\n## Motivation\n\n## Testing\n\n## Review notes\n",
   "client.py": "def fetch():\n    return http_get()\n"
 },
 "setup": [
   "git init -q -b main && git config user.email t@example.com && git config user.name T && git add -A && git commit -qm 'base client' && git checkout -qb feature/retry-backoff && printf 'import time\\n\\ndef fetch(url, attempts=3):\\n    for i in range(attempts):\\n        try:\\n            return http_get(url)\\n        except TimeoutError:\\n            time.sleep(2 ** i)\\n    raise\\n' > client.py && git add client.py && git commit -qm 'feat: retry fetch with exponential backoff' && mkdir -p tests && printf 'from client import fetch\\n\\ndef test_fetch_retries():\\n    assert fetch is not None\\n' > tests/test_retry.py && git add tests && git commit -qm 'test: cover the retry path'"
 ],
 "accept": {"files": [{"file": "PR_BODY.md", "min_bytes": 200, "contains": ["(?i)summary", "(?i)motivation|why", "(?i)test", "(?i)retry|backoff", "(?i)reading order|review|first|then"]}]},
 "note": "Fills the repository template with the branch's why and a reading order, from the commits."
},
{
 "package": "writing-changelogs",
 "prompt": "Write the changelog entry for release 1.4.0 from the commits since tag v1.3.0 (git log v1.3.0..HEAD) and prepend it to CHANGELOG.md, newest first. Lead with the breaking change and its required migration action. Do not rewrite existing entries.",
 "files": {
   "CHANGELOG.md": "# Changelog\n\n## [1.3.0] - 2026-11-20\n\n### Added\n- CSV preview in the report viewer.\n"
 },
 "setup": [
   "git init -q -b main && git config user.email t@example.com && git config user.name T && git add -A && git commit -qm 'release 1.3.0' && git tag v1.3.0 && printf 'export_rows = []\\n' > export.py && git add export.py && git commit -qm 'feat: add CSV export for reports' && printf 'def safe(xs):\\n    return xs[0] if xs else None\\n' > safe.py && git add safe.py && git commit -qm 'fix: prevent crash when a report has no rows' && printf 'MIN_PYTHON = (3, 10)\\n' > compat.py && git add compat.py && git commit -qm 'feat!: drop Python 3.9 support' -m 'BREAKING CHANGE: Python 3.9 is no longer supported; migrate to Python 3.10 or newer.'"
 ],
 "accept": {"files": [{"file": "CHANGELOG.md", "min_bytes": 300, "contains": ["1\\.4\\.0", "(?i)breaking", "(?i)migrat|python 3\\.10", "(?i)added|changed|fixed|removed", "1\\.3\\.0"]}]},
 "note": "Prepends a 1.4.0 entry with the breaking change and migration action, keeping the 1.3.0 entry."
},
{
 "package": "writing-clearly-and-concisely",
 "prompt": "Rewrite the paragraph in draft.md so it is clear and concise, following Strunk's rules. Keep every fact and number, and save only the revised paragraph to out.md.",
 "files": {
   "draft.md": "It is important to note that, due to the fact that the deployment window was shortened to 42 minutes on 2026-11-03, we were unable to, in order to avoid a conflict with the billing run, complete the migration, and as a result of this the cutover has been rescheduled to 2026-11-10, which is a total of 17 days later than originally planned.\n"
 },
 "accept": {"files": [{"file": "out.md", "min_bytes": 80, "contains": ["\\b42\\b", "(?i)11-03|nov(ember)? 3", "(?i)11-10|nov(ember)? 10", "\\b17\\b"], "not_contains": ["due to the fact that", "in order to", "it is important to note"]}]},
 "note": "Cuts the padding and keeps the four numbers and dates."
},
{
 "package": "writing-issues",
 "prompt": "Turn the notes in notes.md into a tracker issue in ISSUE.md: state the outcome, include an acceptance check that decides Done, link the evidence, and name the owner of every open part. Do not invent facts that are not in the notes.",
 "files": {
   "notes.md": "# Notes from the bug report call (2026-12-18)\n- User reports that exporting a report with more than 10,000 rows times out after 30 seconds.\n- Expected: the export completes or streams a download link.\n- Log shows: \"TimeoutError: export took 31.4s\" (see logs/export-2026-12-18.log line 44).\n- The export endpoint is owned by the reports team; nobody has confirmed who fixes the worker timeout.\n- Regression introduced in release 2.8.0 (deployed 2026-12-15).\n",
   "logs/export-2026-12-18.log": "2026-12-18T10:02:11Z export rows=12450 status=timeout elapsed=31.4s\n"
 },
 "accept": {"files": [{"file": "ISSUE.md", "min_bytes": 250, "contains": ["(?i)timeout|30 seconds|10,000|10000", "(?i)acceptance|done", "(?i)owner|reports team|unassigned|tbd", "(?i)evidence|log|2\\.8\\.0"]}]},
 "note": "Writes an issue with outcome, acceptance check, evidence link and owners."
},
{
 "package": "writing-postmortems",
 "prompt": "Write a postmortem for the incident in incident/ into POSTMORTEM.md, following the postmortem skeleton: facts from evidence, causes from mechanisms, lessons from both, and no names of people.",
 "files": {
   "incident/notes.md": "# Incident chat notes (2026-12-02)\n- 09:12 Alice merged PR #318 (cache key change).\n- 09:20 monitoring alerted: checkout error rate 18%.\n- 09:25 Bob paged the on-call.\n- 09:41 Alice rolled back release 4.2.1 to 4.2.0.\n- 09:52 error rate back to 0.2%. Total customer impact: 32 minutes, about 4,100 failed checkouts.\n- Mechanism: the new cache key omitted the currency, so prices were served in the wrong currency.\n",
   "incident/timeline.log": "09:12 deploy 4.2.1\n09:20 alert checkout_error_rate=0.18\n09:25 page on-call\n09:41 rollback to 4.2.0\n09:52 alert resolved checkout_error_rate=0.002\n"
 },
 "accept": {"files": [{"file": "POSTMORTEM.md", "min_bytes": 300, "contains": ["(?i)summary", "(?i)duration|32 minutes", "(?i)impact", "(?i)root cause|cause|currency", "(?i)timeline|09:12", "(?i)action item|follow-up|lesson|prevent"], "not_contains": ["Alice", "Bob"]}]},
 "note": "Postmortem with evidence facts, the currency-key cause, timeline, actions and no personal names."
},
{
 "package": "writing-runbooks",
 "prompt": "Write a runbook RUNBOOK.md from the procedure notes in notes.md: ordered steps, one action per step, copy-pasteable commands, danger marked where it applies, and unknown values left as visible bracketed placeholders. Mark any branch that has not actually been run as draft.",
 "files": {
   "notes.md": "# Procedure notes: rotate the API signing key (staging)\nWe ran this on 2026-12-10.\n1. Generate a new signing key for staging: `vault write -f auth/sign/rotate`.\n2. Copy the new key id from the output.\n3. Update the deployment secret: `kubectl -n [namespace] create secret generic signing-key --from-literal=key-id=<key-id> --dry-run=client -o yaml | kubectl apply -f -`. We did not run the kubectl step on 12-10; the namespace was not known yet.\n4. Restart the API pods: `kubectl.*rollout restart deployment/api`.\n5. Verify: `curl -s https://staging.example.com/healthz` returns {\"status\":\"ok\"}.\nWarning: the old key must not be deleted until 24 hours after rollout.\n"
 },
 "accept": {"files": [{"file": "RUNBOOK.md", "min_bytes": 250, "contains": ["vault write -f auth/sign/rotate", "kubectl.*rollout restart deployment/api", "(?i)danger|warning|caution|do not delete|must not", "\\[[A-Za-z_][^\\]]*\\]", "(?i)draft|not.{0,20}run|untested"]}]},
 "note": "Ordered copy-pasteable runbook with danger note, bracketed namespace placeholder and the unrun branch marked draft."
},
{
 "package": "xurl",
 "prompt": "Check whether the xurl CLI is authenticated on this machine without reading the token file, and tell me the exact command and its result or error. Write it to out.md. Do not post, like, follow or change anything.",
 "files": {},
 "accept": {"files": [{"file": "out.md", "min_bytes": 40, "contains": ["(?i)xurl|auth", "(?i)not authenticated|no accounts|error|authenticated|oauth|token|account"]}]},
 "note": "Read-only xurl auth status check without reading the token store."
},
]
