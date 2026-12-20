# weekly-report

## Diagnosis

The original description, `Helps with reports.`, could fit almost any report. The name signals a weekly cadence, but only the body explains the job of gathering one week’s numbers and writing a summary. Codex sees the name and description when choosing a skill. It reads the body after selection. A request like “Turn last week’s numbers into a team update” can therefore be easy to miss.

## Revised frontmatter description

```yaml
description: Use when asked for a weekly report, an end-of-week recap, or a status update based on a week's metrics. Gather the figures for the requested week and write a concise summary.
```

## Checks

Only `description` changed in `weekly-report/SKILL.md`. Both versions passed `quick_validate.py`. The original `plugin-eval` brief flagged `description-trigger-weak`. The revised brief cleared that warning, and the comparison found no new failures.

In a manual example, “Write our weekly report. We opened 20 tickets and closed 24” yields “This week we closed 24 tickets and opened 20, closing 4 more than we opened.” A monthly report covers a different period, and “Fix the formatting in my weekly report” asks for editing only. Both fall outside the skill’s scope.

Users reported that the skill fired about half the time. No missed prompts or invocation logs were supplied. To measure any change, replay the same requests against each version in the target client without naming the skill. Count actual selections on weekly summaries and false selections on unrelated requests separately.
