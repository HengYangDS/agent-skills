# What a single 0–100 skill score can and cannot tell us

PluginEval combines up to three layers into one 0–100 composite: a static lint, an LLM judge, and a Monte Carlo simulation. Only the static layer is deterministic and structural. The judge and Monte Carlo layers are experimental and have not been validated against human labels. The score is therefore a weighted rubric composite built from proxies, not a measured success rate, and it should be used to triage and compare skills within one fixed setup, not as a verdict on whether a skill works.

## 1. How the composite is built

1. Each dimension blends the layer scores that exist, renormalizing the blend weights over those layers.
2. The dimension scores are weighted and summed, renormalizing the dimension weights over the dimensions that have a score.
3. The sum is multiplied by 100 and by the anti-pattern penalty: `max(0.5, 1.0 - 0.05 × anti_pattern_count)`.

| Dimension | Weight | Static | Judge | Monte Carlo | What it is meant to capture |
|---|---|---|---|---|---|
| `triggering_accuracy` | 0.25 | 0.15 | 0.25 | 0.60 | Fires on the right prompts and not on the wrong ones |
| `orchestration_fitness` | 0.20 | 0.10 | 0.70 | none | Acts as a worker, not a supervisor or router |
| `output_quality` | 0.15 | none | 0.40 | 0.60 | Expected or produced output is good |
| `scope_calibration` | 0.12 | none | 0.55 | none | Scope is neither too broad nor too narrow |
| `progressive_disclosure` | 0.10 | 0.80 | none | none | Details load in the right layers |
| `token_efficiency` | 0.06 | 0.40 | none | 0.50 | Skill text and replies are not wasteful |
| `robustness` | 0.05 | none | none | 0.80 | Runs complete without errors |
| `structural_completeness` | 0.03 | 0.90 | none | none | Required structure is present |
| `code_template_quality` | 0.02 | none | none | none | Always unmeasured |
| `ecosystem_coherence` | 0.02 | 0.85 | none | none | Fits its surrounding ecosystem |

A "none" cell means the layer produces no score for that dimension even where a blend weight is listed. Missing layers and missing dimensions are renormalized away, so the same skill scored at different depths produces different numbers measuring different things.

The depth also sets the confidence label: `quick` (static only) = Estimated; `standard` (static + judge, the default) = Assessed; `deep` (adds Monte Carlo with 50 runs) = Certified; `thorough` (100 Monte Carlo runs) = Certified+. The label names the depth that ran, not a check against human judgment. A plugin directory gets the static layer only at every depth; its score is the mean static score across its skills and agents, times 100, times the plugin's penalty.

Badges come from the composite alone: Platinum ≥ 90, Gold ≥ 80, Silver ≥ 70, Bronze ≥ 60. Plugin badges (including the weekly CI report) come from the static layer alone, so a plugin badge and a skill badge do not mean the same thing.

## 2. The static layer (lint)

**What it does.** It reads SKILL.md, makes no model calls, and is fast and deterministic. It computes seven sub-scores: `frontmatter_quality` (feeds `triggering_accuracy`), `orchestration_wiring` (feeds `orchestration_fitness`), `progressive_disclosure`, `structural_completeness`, `token_efficiency`, `ecosystem_coherence`, and `harness_portability`. `harness_portability` maps to no composite dimension for a skill, but carries 6% of the static layer's own score, so it can lower a plugin's score slightly.

It flags six anti-patterns: `OVER_CONSTRAINED`, `EMPTY_DESCRIPTION`, `MISSING_TRIGGER`, `BLOATED_SKILL`, `ORPHAN_REFERENCE`, `DEAD_CROSS_REF`. Each flag cuts the final score by 5%, down to a floor of 50%. Severity is printed in the report but the penalty counts flags and ignores severity.

**What it can tell us.** Whether the skill's files have the expected structure; whether the description contains recognizable trigger phrases and is not empty; whether the skill is bloated or over-constrained; whether referenced files exist; whether the disclosure layering looks right; whether the packaging is portable. It is the only layer suitable for repeatable comparisons and for a stable regression gate, because the same input always gives the same number.

**What it cannot tell us.** Whether Claude Code actually invokes the skill on the right prompts; whether the instructions are correct, useful, or safe; whether the skill produces good output on real tasks; whether the skill is maintainable or appropriate for a given team. It is a lint over surface structure, not a behavior test. A structurally clean skill can be useless, and a good skill can lose points for a formatting convention.

## 3. The LLM judge layer (experimental)

**What it does.** Four model calls produce four holistic 0–1 scores:

- `triggering_accuracy`: Haiku reads the description, writes 10 test prompts (5 that should trigger, 5 that should not), predicts the outcome for each, and scores the F1 of its own predictions. Nothing checks those predictions against real triggering.
- `orchestration_fitness` and `scope_calibration`: Sonnet rates the skill on a five-point rubric.
- `output_quality`: Sonnet imagines three tasks and rates the output it expects.

The three Sonnet calls see only the first 3,000 characters of SKILL.md. `--judges N` (1–5) averages N runs of four calls each and reports their spread. The rubric anchor file is guidance for authors and reviewers; neither the CLI judge nor the `eval-judge` agent loads it.

**What it can tell us.** A rough, repeatable-enough signal on whether the description reads like a clear trigger to a model; whether the visible instructions describe a worker rather than an orchestrator; whether the stated scope looks calibrated; whether a model predicts reasonable outputs for imagined tasks. Useful as a second opinion on prose and framing that a lint cannot judge.

**What it cannot tell us.** It cannot verify real routing, because the trigger test is the model grading its own predictions. It cannot see SKILL.md past 3,000 characters or any reference file, so most of a large skill is invisible to it. It never runs the skill, so `output_quality` is a prediction about output, not an observation of it. Its scores are not validated against human labels, and they change between runs because the model writes new prompts and tasks each time. It cannot establish correctness, safety, or real task success.

## 4. The Monte Carlo layer (experimental)

**What it does.** Haiku writes 15 prompts that should trigger the skill, and the layer repeats them to reach 50 runs (100 at `thorough`). Each run sends the SKILL.md text and one prompt to the model, and records four measures:

- **Activation rate**: the share of runs with any non-empty reply. This shows whether the model answered, not whether the skill should have fired.
- **Output quality**: reply length divided by 500, capped at 1.0. This is a length proxy; longer replies score higher up to the cap.
- **Failure rate**: the share of runs that errored.
- **Token efficiency**: `1 − median_tokens / 8000`.

The layer's JSON includes Wilson, bootstrap, and Clopper-Pearson intervals for its own measures. The composite's `ci_lower` and `ci_upper` fields are always null.

**What it can tell us.** Whether repeated runs complete or error; how stable a model's response is under a fixed set of synthetic prompts; rough reply-length and token-use behavior; a sampling-noise interval for those specific measures.

**What it cannot tell us.** Whether the skill triggers in real use, because every prompt is one that should trigger and activation only means a non-empty reply. It never checks that the skill stays out of unrelated requests, so precision and false positives are untested. It does not measure correctness or usefulness; output quality is a length proxy. Its intervals describe noise in its own synthetic measures, not the validity of the score, and there is no interval on the composite. A higher score here can simply mean longer replies.

## 5. What the 0–100 number does and does not mean

**It does mean:**

- A relative, weighted rubric position among skills scored with the same depth, configuration, and tool version.
- A summary of structural quality plus model-judged plausibility plus simulated stability, with the weightings in the table above.
- A useful triage signal: scores below a chosen threshold, or a drop after an edit, point at something to inspect. A score drop after adding content is often an anti-pattern flag (`layers[0].anti_patterns` in the JSON), not a loss of real quality.

**It does not mean:**

- A percentage, a probability of success, or a pass rate on real tasks.
- A validated measure of quality. The judge and Monte Carlo layers have never been checked against human labels.
- A measure of whether the skill produces correct, safe, or useful work. None of the layers executes a real task; the judge imagines outputs and the Monte Carlo layer scores reply length.
- A portable number across depths or versions. `quick` is static only; `standard` adds the judge; `deep` and `thorough` add Monte Carlo. Weights are renormalized over whatever exists, so a 78 at `quick` and a 78 at `standard` are different quantities. Judge scores also vary run to run.
- A measure of triggering precision. Monte Carlo tests only should-trigger prompts, and the judge's trigger test is self-predicted.

## 6. How to interpret and rank with it

1. **Fix the comparison conditions.** Rank skills only within one depth and one tool configuration. For a stable ranking or CI gate, use `quick` (static) or run `standard` with several judge runs and report the spread. Do not mix depths or plugin badges with skill badges in one ranking.
2. **Treat small gaps as ties.** At `standard` and deeper the number moves between runs because the judge writes new prompts and tasks. Report the `--judges N` spread; treat differences inside that spread, and within a few points generally, as noise. Round to bands (the badge thresholds, or a range) rather than presenting one decimal as precision. The composite has no confidence interval.
3. **Read the parts, not only the total.** Check `layers[0].anti_patterns` and the per-dimension grades (A+ at 97 down to D− at 60, F below 60). The composite can hide a serious weakness under strong static scores, because structural dimensions are cheap to satisfy. Look at the dimensions that matter for the team's use: for a skill meant to fire reliably, `triggering_accuracy` is 25% of the weight but its Monte Carlo component is mostly an "answered at all" and length measure.
4. **State what is unmeasured.** `code_template_quality` is never measured. At `quick`, most dimensions are absent. At every depth, real task success, correctness, safety, and false-positive triggering are unmeasured. Say so when the score is shown to people who did not build it.
5. **Use it as a screen, not a verdict.** Let a low score or a score drop trigger a human read of the skill and its anti-patterns. Do not reject, publish, or rank externally on the composite alone. If the team needs evidence of real-world quality, that requires running the skill on representative tasks and judging actual outputs, which is the separate trace-based eval program (`evals/README.md`), not this composite.
6. **Be careful with thresholds in CI.** `--threshold` exits 1 when the composite is below the value. That is a useful regression gate on `quick` depth (deterministic), but passing it does not certify the skill, and a `Certified` label only names the depth that ran.

## 7. One-line summary

The 0–100 score is a deterministic structural lint plus two experimental, unvalidated proxy layers, combined with fixed weights and an anti-pattern penalty. It is good for repeatable screening and relative ordering of skills measured the same way; it is not a measure of whether a skill actually works.
