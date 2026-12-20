# Interpreting a 0-100 agent-skill score

The composite is a weighted blend of up to three layers, multiplied by an anti-pattern penalty. Each layer answers a different question, and two of the three are experimental.

## What each layer can and cannot tell you

### Static layer (lint) — deterministic, structural

Reads SKILL.md only; no model calls. Computes seven sub-scores (frontmatter quality, orchestration wiring, progressive disclosure, structural completeness, token efficiency, ecosystem coherence, harness portability) and flags six anti-patterns, each costing 5% down to a 50% floor. Severity printed in the report is not weighted.

- Can tell you: the package has the required shape, the description looks triggerable, references resolve, the skill is not bloated, wiring is coherent. Repeatable across runs, so it is the right layer for regression checks and A/B comparisons of structure.
- Cannot tell you: whether the skill actually fires on the right requests, whether its output is good, or whether a model can use it. It also only ever runs alone for a plugin directory, and harness portability (6% of the layer) does not map to any composite dimension — it only nudges the layer score.

### LLM judge (experimental) — one model's opinion, not ground truth

Four model calls: Haiku writes 10 trigger prompts (5 yes, 5 no) and scores its own predictions — nothing checks those against real routing — and predicts F1. Sonnet rates orchestration fitness and scope calibration on a five-point rubric, and imagines three tasks to rate expected output quality. The three Sonnet calls see only the first 3,000 characters of SKILL.md; only one judge runs.

- Can tell you: a rough, rubric-anchored read of design choices (scope, orchestration, expected output) and a self-consistent triggering estimate. Useful as a design critique signal.
- Cannot tell you: observed behavior. Triggering is the model grading its own exam; output quality is imagined, not executed. Judge scores shift between runs because prompts and tasks are regenerated each time, so do not compare two runs' judge components as if they were measurements.

### Monte Carlo (experimental) — simulated activation, weak proxies

Haiku writes 15 should-trigger prompts, repeated to 50 runs (100 at `thorough`). Each run sends SKILL.md plus one prompt to a model and records:

- **activation rate**: share of runs with any non-empty reply — shows the model answered, not that the skill should have fired.
- **output quality**: reply length / 500, capped at 1.0 — length, not correctness.
- **failure rate**: share of runs that errored.
- **token efficiency**: 1 - median_tokens / 8000.

- Can tell you: whether the model responds at all under these prompts, roughly how long replies run, how often calls fail, token cost.
- Cannot tell you: triggering precision — every prompt is a should-trigger prompt, so false activations on unrelated requests are never tested. Output quality here is a length proxy. The layer reports Wilson/bootstrap/Clopper-Pearson intervals for its own measures, but the composite `ci_lower`/`ci_upper` are always null, so the final score carries no interval.

## What the single number hides

- Weights shift with depth because missing layers are renormalized. At `quick` (static only) every dimension comes from lint; at `standard` judge replaces much of it; at `deep` Monte Carlo (0.60 triggering, 0.60 output, 0.80 robustness) dominates but robustness has only that one source. The same skill can score differently at different depths without changing at all.
- `code_template_quality` (weight 0.02) is always unmeasured, so its weight is spread over the rest.
- The anti-pattern penalty is a flat multiplicative cut on the total; one structural flag moves the number across a badge boundary even if judged quality is unchanged.
- Badges (Platinum ≥90, Gold ≥80, Silver ≥70, Bronze ≥60) and letter grades are thresholds on this composite; the confidence label ("Estimated / Assessed / Certified / Certified+") names the depth that ran, not agreement with human judgment. Plugin-level badges from the weekly CI report come from the static layer alone — not comparable to skill-level badges at `standard` or deeper.

## How to use the score

1. Rank by layer, not by the blended number: use static scores to compare structure and catch regressions (repeatable), and treat judge/Monte Carlo differences as directional signals only. A difference of a few points between two skills, or between two runs of the same skill, is not evidence.
2. Read the JSON per dimension and per anti-pattern flag; a low total with clean dimensions usually means penalty flags, and the fix is structural.
3. Never present judge or Monte Carlo outputs as validation: neither is checked against human labels. For a ranking the team will defend, pair the score with real routing observations (does the skill trigger when it should and stay quiet when it shouldn't) and executed-output checks on representative tasks.
4. Use `--threshold` only on the static layer or with wide margins; the composite has no confidence interval.
