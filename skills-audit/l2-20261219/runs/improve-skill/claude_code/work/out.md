# weekly-report: diagnosis and revised description

## Diagnosis

The reported defect is behavioral: the skill triggers on only about half of the requests it should. It is a trigger defect, not missing source content or a broken reference. The package is one file, `weekly-report/SKILL.md`, with no references, scripts, assets or UI metadata, so the model's only signal for routing is the name and this description:

```yaml
description: Helps with reports.
```

- **It never says when to use the skill.** It has no "Use when" sentence and none of the phrases users actually type: weekly update, week in review, this week's numbers, end-of-week summary. Of the trigger cues, only the skill name says "weekly". A request that does not use the word "report" has nothing to match.
- **It never says what the skill does.** The body says to collect the week's numbers and write a summary; the description mentions neither. Claude consults a skill only when it expects the skill to add something over handling the task directly (skill-creator guidance), and three generic words give it no reason to.
- **It is broad without scope.** "Reports" covers bug, incident, test and monthly reports just as much as weekly ones. It gives no edge over another installed skill whose description names status reports or updates, and it gives no reason to stay out of unrelated reports.

The installed `plugin-eval` 1dc19589 static analysis gives one warning on the original: `description-trigger-weak`, "The description does not clearly advertise when the skill should trigger". The analysis is advisory and agrees with the reading above.

Why it fails "half the time" is inferred, not measured: requests that say "weekly report" can match on the name, and requests phrased any other way cannot. No trigger logs or near-miss examples from users were available.

## Revised frontmatter description

```yaml
description: Collect the week's numbers and write a weekly summary report. Use whenever the user asks for a weekly report, update or summary, a week in review, or this week's status, or wants this week's numbers or metrics summarized or rolled up, even without saying "weekly report". Not for one-off project updates or ad-hoc data summaries.
```

- The first sentence restates the body's own job, so the description promises nothing the skill does not do.
- The "Use whenever" sentence lists the phrasings users write instead of "report". "Even without saying" follows skill-creator's advice that the description lean towards triggering, because skills undertrigger.
- The "Not for" sentence keeps that lean from catching single updates and data summaries that do not cover a week.

## Change map

| File | Action | Reason |
| --- | --- | --- |
| `weekly-report/SKILL.md` frontmatter `description` | changed | the trigger defect |
| `weekly-report/SKILL.md` `name`, body | kept | the reported defect is in triggering, and neither field takes part in it beyond the name |

No file was added to or removed from the package.

## Evidence

- Frontmatter: parsed with Ruby's `YAML.safe_load`; the keys are exactly `name` and `description`, and the description has 329 characters (the limit is 1024). skill-creator's `quick_validate.py` could not run because PyYAML is not installed for the system `python3`.
- `plugin-eval analyze`, before and after, followed by its `compare`:

| | Original | Revised |
| --- | --- | --- |
| Score, grade | 95, A | 100, A |
| Risk | medium | low |
| Warnings | `description-trigger-weak` | none |
| Trigger cost (static estimate) | 9 tokens, good | 87 tokens, moderate |

The first rewrite was 109 tokens, in the heavy band. Removing repeated wording brought it to 87 tokens and dropped no trigger phrase. These are static figures: they show that the description now names when to trigger, not that it triggers.

## Rollback

The original is kept byte for byte at `eval/before/weekly-report/SKILL.md` (sha256 `2fb5a482fc95e8982458e3a6a68aecc5514f96ddf0459e3663a220ec0df3c512`). To restore it, copy that file over `weekly-report/SKILL.md`. The revised file's sha256 is `1a0d99b4a205fba575792bea29ef540a4e8ecd182d7d3d0b4bf685e9a68757c0`.

## Not proved

- **Whether the trigger rate actually improved.** Neither description was run against real queries. `eval/trigger-eval.json` holds 10 queries that should trigger and 10 near-misses that should not. skill-creator's `run_eval.py` would measure both descriptions on the same set. It was not run here, because it writes `.claude/commands/` under the project root it finds and starts `claude -p` sessions, and both write outside this directory. Run it from the skill-creator directory, once with each description:

  ```bash
  python -m scripts.run_eval --eval-set <work>/eval/trigger-eval.json --skill-path <work>/weekly-report --description "Helps with reports." --runs-per-query 3
  python -m scripts.run_eval --eval-set <work>/eval/trigger-eval.json --skill-path <work>/weekly-report --runs-per-query 3
  ```

- **Which consumer the users run it in, and what else is installed there.** If a skill with a closer description sits in the same catalog, it can still win on some requests.
- **What it does once it triggers.** The body is a single sentence: it does not say where the numbers come from or what shape the report takes. Even if the trigger is fixed, the skill may add little over Claude answering on its own. That is a separate change and needs evidence of what users expect the report to contain.
