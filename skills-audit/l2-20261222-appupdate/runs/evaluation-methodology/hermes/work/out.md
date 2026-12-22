# What a 0-100 skill score can and cannot tell you

PluginEval builds one 0-100 composite from up to three layers. Each layer answers a
different question, and none of them is validated against human judgement.

## The three layers

**Static layer (lint).** Reads SKILL.md only, makes no model calls. It checks structure:
frontmatter quality, orchestration wiring, progressive disclosure, completeness, token
efficiency, ecosystem coherence and harness portability. It is deterministic, so it is
the only layer you can use to compare two versions of a skill and get the same number
twice. Six anti-patterns (OVER_CONSTRAINED, EMPTY_DESCRIPTION, MISSING_TRIGGER,
BLOATED_SKILL, ORPHAN_REFERENCE, DEAD_CROSS_REF) each cut the score by 5%, floored at
50%; the penalty counts flags, not severity. What it cannot tell you: whether the skill
actually works, whether the description triggers on real requests, or whether the output
is any good. A tidy, well-wired skill can still be useless.

**LLM judge (experimental).** Four model calls. Haiku writes 10 trigger prompts and
predicts its own F1; Sonnet rates orchestration fitness, scope calibration and expected
output quality on rubrics. What it can tell you: a rough read on how a skill is likely
to be perceived and whether its description looks like it will trigger. What it cannot:
the trigger score is the model grading its own guesses, not observed behaviour; the
three Sonnet calls see only the first 3,000 characters of SKILL.md; and the scores move
between runs because the prompts are regenerated each time.

**Monte Carlo layer (experimental).** Haiku writes 15 should-trigger prompts, repeated
to 50 or 100 runs; each run sends the SKILL.md text and a prompt to the model and records
four measures: activation (any non-empty reply), output quality (reply length / 500,
capped at 1.0), failure rate (errors), and token efficiency (1 - median tokens / 8000).
What it can tell you: whether the model responds at all under these prompts, how long
and how cheap the replies are, how often it errors. What it cannot: every prompt is one
that should trigger, so it never checks that the skill stays silent on unrelated
requests; "activation" means the model answered, not that the skill should have fired;
and length is not quality. The layer reports Wilson, bootstrap and Clopper-Pearson
intervals for its own measures, but the composite's `ci_lower` and `ci_upper` are
always null, so the overall score carries no confidence interval.

## How the composite is formed

Each dimension blends the layers that produced a score for it, with weights
renormalised over the layers present; dimensions are then weighted and renormalised the
same way, multiplied by 100 and by the anti-pattern penalty. Weights are fixed per
dimension (e.g. triggering_accuracy leans 0.60 on Monte Carlo, orchestration_fitness
0.70 on the judge, progressive_disclosure 0.80 on static). `code_template_quality` is
never produced by any layer, so it is always unmeasured. A plugin directory gets the
static layer only, whatever depth you ask for.

## How to read the number

- Treat it as a relative signal within one depth, not an absolute grade. Badges
  (Platinum 90, Gold 80, Silver 70, Bronze 60) and letter grades come from the composite
  alone.
- The depth label (Estimated, Assessed, Certified, Certified+) names which layers ran,
  not that a human checked the result.
- Use `quick` (static) for repeatable comparisons and regressions; use `standard` or
  deeper only as a rough ranking signal, and expect judge scores to drift between runs.
- A low score is worth opening: check the anti-pattern list first, then the dimension
  that dragged it down. A high score from the experimental layers is not evidence the
  skill works in production — no layer measures real-world outcome quality, and none
  has been calibrated against human labels.
- Compare like with like: a plugin's score is static-only, a skill's at standard depth
  includes the experimental layers, so the two numbers are not on the same footing.
