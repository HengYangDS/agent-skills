# weekly-report — diagnosis and revised description

## Diagnosis

Original frontmatter:

```yaml
---
name: weekly-report
description: Helps with reports.
---
```

1. **No trigger conditions.** The description says what domain the skill is about ("reports") but never states when to load it. Triggering relies on the description alone; the skill body is only read after the skill is chosen, so the body's "Collect the week's numbers and write a summary" cannot help select it.
2. **Too generic / wrong scope.** "Helps with reports" matches every reporting task (status reports, incident reports, analysis reports) and no task in particular. The model has no cue to prefer this skill for a weekly report, and the vague wording loses to the more specific names/descriptions of neighbouring skills — hence the roughly 50% hit rate.
3. **No user vocabulary.** The phrases users actually say ("weekly report", "weekly status update", "week summary") do not appear, so lexical matching fails even when the intent is exactly the skill's job.
4. **No behavior in the description.** Best practice is `Use when <trigger>. <what it does>.`; this one has neither half in usable form.
5. **Body is intact.** SKILL.md correctness is not the defect; the only change needed is the frontmatter description. Body kept as-is (smallest source-mapped change).

## Revised frontmatter

```yaml
---
name: weekly-report
description: Use when asked for a weekly report, weekly status update, or week summary. Collects the week's numbers and writes the summary.
---
```

Rationale: opens with an explicit `Use when` trigger clause listing the three phrasings users actually use, then states the behavior so the index entry also tells the model what it will get. Kept to one sentence pair; no extra scope (not for incident or analysis reports), which should sharpen rather than widen matching.
