# What a 0–100 agent-skill score from PluginEval can and cannot tell you

PluginEval produces a single 0–100 composite from up to three layers: a static lint, an LLM judge,
and a Monte Carlo layer. The two model-based layers are experimental and have never been validated
against human labels. The number is therefore a weighted rubric score about a skill's structure and
plausibility, not a measurement of how well the skill performs real tasks. It can be used to rank
packaging quality, and as a rough triage signal; it cannot by itself support a ranking of skill
effectiveness.

## How the composite is built

The depth selects which layers run:

| Depth | Layers | Confidence label |
|---|---|---|
| `quick` | static | Estimated |
| `standard` (default for `score`) | static + judge | Assessed |
| `deep` (`certify`) | static + judge + Monte Carlo (50 runs) | Certified |
| `thorough` | static + judge + Monte Carlo (100 runs) | Certified+ |

The label names the depth that ran, not a check against human judgment. A plugin directory gets the
static layer only, whatever depth is requested.

The engine first blends the existing layer scores per dimension, renormalizing weights over the
layers that produced a score. It then sums the weighted dimension scores (weights renormalized over
measured dimensions), multiplies by 100, and multiplies by the anti-pattern penalty.

| Dimension | Weight | Static | Judge | Monte Carlo |
|---|---|---|---|---|
| `triggering_accuracy` | 0.25 | 0.15 | 0.25 | 0.60 |
| `orchestration_fitness` | 0.20 | 0.10 | 0.70 | none |
| `output_quality` | 0.15 | none | 0.40 | 0.60 |
| `scope_calibration` | 0.12 | none | 0.55 | none |
| `progressive_disclosure` | 0.10 | 0.80 | none | none |
| `token_efficiency` | 0.06 | 0.40 | none | 0.50 |
| `robustness` | 0.05 | none | none | 0.80 |
| `structural_completeness` | 0.03 | 0.90 | none | none |
| `code_template_quality` | 0.02 | none | none | none |
| `ecosystem_coherence` | 0.02 | 0.85 | none | none |

"No layer produces `code_template_quality`, so it is always unmeasured and drops out through
renormalization. Because the dimension weights depend on which layers exist, a skills score at
`quick` and the same skill's score at `deep` are different constructs, not a more and a less precise
version of one number.

## Static layer (lint)

The static layer reads `SKILL.md`, makes no model calls, and gives the same result every run. It
computes seven sub-scores: `frontmatter_quality`, `orchestration_wiring`, `progressive_disclosure`,
`structural_completeness`, `token_efficiency`, `ecosystem_coherence`, and `harness_portability`.
The first six feed composite dimensions. `harness_portability` feeds no dimension, so it does not
move a skill's composite; it carries 6% of the static layer's own score, so portability findings can
lower a plugin's score slightly. It also flags six anti-patterns — `OVER_CONSTRAINED`,
`EMPTY_DESCRIPTION`, `MISSING_TRIGGER`, `BLOATED_SKILL`, `ORPHAN_REFERENCE`, `DEAD_CROSS_REF` — each
cutting the composite by 5%, down to a floor of 50%:

```
penalty = max(0.5, 1.0 - 0.05 * anti_pattern_count)
```

Severity is printed but ignored by the penalty.

**Can tell you:** whether the description is long enough and contains a trigger phrase; whether
`references/` and `assets/` exist and links resolve; line count, heading and code-block counts,
repeated lines, density of MUST/NEVER/ALWAYS; mechanical properties of the package.

**Cannot tell you:** whether the instructions are correct or useful, whether the skill will
actually be invoked on the right requests, whether its output is good, whether its scope suits its
purpose, or whether references are relevant. Many checks are proxies by construction:
`progressive_disclosure` scores line count, `structural_completeness` counts headings and code
blocks, and the anti-pattern flags penalize style patterns. These can be satisfied by padding or
moving text into `references/` without improving the skill.

## LLM judge layer (experimental)

The judge makes four model calls and returns four holistic 0–1 scores:

- `triggering_accuracy`: Haiku reads only the description, writes 10 test prompts (5 that should
  trigger, 5 that should not), predicts whether each would trigger, and the score is the F1 of its
  own predictions. Nothing checks those predictions against real triggering.
- `orchestration_fitness` and `scope_calibration`: Sonnet rates the skill on a five-point rubric.
- `output_quality`: Sonnet imagines three tasks and rates the output it expects.

The three Sonnet calls see only the first 3,000 characters of `SKILL.md`. `--judges N` (1–5)
averages N runs and reports their spread.

**Can tell you:** whether a model reading the description can construct a self-consistent
trigger/no-trigger discrimination; whether the visible text reads as a worker (documented inputs
and outputs) or as an orchestrator; whether the visible scope looks thin, broad, or padded in the
judge's opinion; whether the instructions look like they would produce plausible output.

**Cannot tell you:** whether the skill actually triggers in Claude Code (the judge writes and grades
its own prompts); correctness of technical content — a fluent, confident text can persuade a model;
anything after the first 3,000 characters; real output quality from execution; or whether the score
matches human judgment. Scores change between runs and between model versions because the model
writes new prompts and tasks each time. `--judges N` measures repeatability, not correctness.
`plugin-eval calibrate` can compare the judge with human-reviewed labels if you have them.

## Monte Carlo layer (experimental)

Haiku writes 15 prompts that should trigger the skill, and the layer repeats them to 50 runs (100 at
`thorough`). Each run sends the `SKILL.md` text and one prompt to a model and records:

- **Activation rate** — share of runs with any non-empty reply. It shows the model answered, not
  that the skill should have fired.
- **Output quality** — reply length divided by 500, capped at 1.0.
- **Failure rate** — share of runs that errored.
- **Token efficiency** — `1 - median_tokens / 8000`.

The layer reports Wilson, bootstrap, and Clopper–Pearson intervals for its own measures, but the
composite `ci_lower` and `ci_upper` fields are always null.

**Can tell you:** whether the model responds at all to the skill text plus a trigger prompt; the
error rate of those calls; how verbose replies are; median token consumption. This feeds
`robustness` (1 − failure rate) and part of `output_quality` and `token_efficiency`.

**Cannot tell you:** whether replies are correct, useful, or on-task (length is not quality, and
longer replies score higher); whether the skill stays quiet on unrelated requests — every prompt is
a should-trigger prompt, so precision is never tested; or how the skill behaves inside a real agent
loop with tools. It is a text-in, text-out probe, not a skill invocation.

## How the score should be interpreted

1. **It is a rubric composite, not an effectiveness measure.** Higher means better structural
   hygiene and, at `standard` or deeper, more favorable experimental proxies. It does not mean the
   skill works better on real tasks.
2. **Compare only like with like.** Same depth, same tool/model version, same target type (skill vs
   plugin). `quick` and `deep` scores weight different dimensions differently. Plugin composites
   are the mean static score across the plugin's skills and agents, times 100, times the plugin's
   anti-pattern penalty; plugin badges, including the weekly CI report, come from static alone.
3. **Treat small gaps as ties.** Judge and Monte Carlo prompts are regenerated on each run, so
   their component scores move run to run, and no confidence interval exists for the composite.
   A few points of difference, especially near the 60/70/80/90 badge thresholds (Bronze, Silver,
   Gold, Platinum), is not evidence of a real ranking. If you use model layers, run `--judges N` or
   repeat the run and report the spread; that is a repeatability check, not validity.
4. **Know what carries the weight.** `triggering_accuracy` is the heaviest dimension (0.25). At
   `quick` depth it rests on frontmatter heuristics; at `deep` depth 60% of it comes from the Monte
   Carlo activation rate, which does not test triggering. Actual triggering accuracy is therefore
   mostly unmeasured at every depth. `orchestration_fitness` (0.20) is 70% one Sonnet read of the
   first 3,000 characters. `output_quality` (0.15) at `deep` is 60% reply-length proxy. These are
   the dimensions that decide most of the ranking.
5. **The penalty makes the scale non-linear.** Each anti-pattern flag costs a flat 5%, regardless of
   severity, with a 50% floor. The same flag costs more points on a strong skill than on a weak one,
   and the floor compresses the bottom of the range.
6. **Watch the provenance.** The confidence labels "Assessed", "Certified", and "Certified+" describe
   which layers ran, not that anything was certified against ground truth. Badges come from the
   composite alone. `Badge.from_scores` accepts an Elo rating, but no command computes one.

**Recommended use for ranking:** use the score as a screening and triage signal for packaging
quality — especially the repeatable static layer — with the layer breakdown and run-to-run spread
kept visible, then decide on real-task evidence. Rank strictly within one depth, ignore differences
inside noise, and treat threshold crossings as a prompt for review rather than a verdict. To claim
the score reflects skill quality, calibrate the judge against human labels and supplement with the
repository's trace-based eval program (`evals/README.md`); until then, do not use the single number
as the sole basis for a published ranking of agent skills.
