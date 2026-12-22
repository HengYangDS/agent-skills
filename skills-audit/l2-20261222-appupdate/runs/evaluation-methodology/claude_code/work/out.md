# What a 0–100 agent-skill score can and cannot tell you

This note describes the PluginEval scoring model (`evaluation-methodology` skill) and how to read its
composite score. The short version: the static layer is a deterministic lint you can trust and
repeat; the LLM judge and Monte Carlo layers are experimental and unvalidated against human labels.
Use the score to triage and compare skills measured the same way, not as a statement of how well a
skill works for your team.

## How the 0–100 score is built

A skill can be scored at four depths:

| Depth | Layers that run | Confidence label |
|---|---|---|
| `quick` | static | Estimated |
| `standard` (default for `score`) | static + LLM judge | Assessed |
| `deep` (`certify`) | static + judge + Monte Carlo, 50 runs | Certified |
| `thorough` | static + judge + Monte Carlo, 100 runs | Certified+ |

The label names the depth that ran, not a check against human judgment.

The composite is built in three steps:

1. For each of ten dimensions, blend the layer scores that exist, renormalizing the blend weights
   over the layers that actually ran.
2. Sum the weighted dimension scores, renormalizing the dimension weights over the dimensions that
   have a score.
3. Multiply by 100 and by the anti-pattern penalty `max(0.5, 1.0 - 0.05 * anti_pattern_count)`.

Dimension weights: `triggering_accuracy` 0.25, `orchestration_fitness` 0.20, `output_quality` 0.15,
`scope_calibration` 0.12, `progressive_disclosure` 0.10, `token_efficiency` 0.06, `robustness` 0.05,
`structural_completeness` 0.03, `code_template_quality` 0.02, `ecosystem_coherence` 0.02.
`code_template_quality` has no layer that produces it, so it is always unmeasured. A plugin
directory gets the static layer only, whatever depth you ask for: its composite is the static mean
across its skills and agents, times 100, times the plugin-level anti-pattern penalty.

Badges come from the composite alone: Platinum ≥ 90, Gold ≥ 80, Silver ≥ 70, Bronze ≥ 60. The badge
function accepts an Elo rating, but no command computes one. Per-dimension letter grades run from
A+ (97) to F (below 60).

## Static layer (lint)

**What it can tell you.** Structural, checkable facts read from SKILL.md with no model calls:
frontmatter quality, orchestration wiring, progressive disclosure, structural completeness, token
efficiency, ecosystem coherence, and harness portability. It is fast, free, and deterministic, so
it is the only layer suitable for comparisons you want to repeat (for example CI gates and
before/after checks).

**What it cannot tell you.** Whether the skill actually triggers on the right requests, whether its
output is good, or whether it helps a model do a task. It flags six anti-patterns —
`OVER_CONSTRAINED`, `EMPTY_DESCRIPTION`, `MISSING_TRIGGER`, `BLOATED_SKILL`, `ORPHAN_REFERENCE`,
`DEAD_CROSS_REF` — each cutting the score by 5% down to a floor of 50%. A severity is printed per
flag but the penalty counts flags and ignores severity. `harness_portability` feeds no dimension for
a skill, so it does not change a skill's composite; it carries 6% of the static layer's own score,
which does reach a plugin's score.

## LLM judge layer (experimental)

**What it can tell you.** A rough, cheap sanity read from four model calls:

- `triggering_accuracy`: Haiku writes 10 test prompts (5 should trigger, 5 should not), predicts
  which would trigger, and reports its own F1.
- `orchestration_fitness` and `scope_calibration`: Sonnet rates the skill on a five-point rubric.
- `output_quality`: Sonnet imagines three tasks and rates the output it expects.

`--judges N` (1 to 5) averages N runs and reports their spread.

**What it cannot tell you.** None of it is checked against reality. The triggering F1 is the model's
prediction of routing, not Claude Code's actual routing. The three Sonnet calls see only the first
3,000 characters of SKILL.md. Output quality is a rating of an imagined output, not a run of the
skill. Scores change between runs because the model writes new prompts and tasks each time. The
rubric anchors in `references/rubrics.md` are guidance for authors; nobody has validated them or
the judge's scores against human labels.

## Monte Carlo layer (experimental)

**What it can tell you.** Whether the model gives a non-empty reply at all when handed SKILL.md plus
a prompt that should trigger the skill, and how long and costly that reply is. Haiku writes 15
should-trigger prompts, repeated to 50 runs (100 at `thorough`), and the layer records:

- **Activation rate**: share of runs with any non-empty reply. This shows the model answered, not
  that the skill should have fired.
- **Output quality**: reply length ÷ 500, capped at 1.0.
- **Failure rate**: share of runs that errored.
- **Token efficiency**: `1 - median_tokens / 8000`.

It reports Wilson, bootstrap, and Clopper-Pearson intervals for its own measures.

**What it cannot tell you.** Whether the answer is correct, useful, or on-task. "Output quality" is
length, so a verbose reply scores higher regardless of merit. Every prompt is one that should
trigger, so the layer never tests that the skill stays out of unrelated requests (no precision).
The composite `ci_lower` and `ci_upper` fields are always null: there is no confidence interval on
the 0–100 score itself.

## How to interpret the 0–100 score

- **It is depth-dependent.** A `quick` score is a lint score; a `standard` score adds a
  non-deterministic model read; a `deep` or `thorough` score adds a simulated run. Because weights
  renormalize over what ran, the same skill gets different numbers at different depths. Compare
  skills only at the same depth, with the same `--judges` value, and treat small gaps (a few
  points, especially between judge-influenced runs) as ties.
- **The confidence label is not a quality guarantee.** "Certified" means Monte Carlo ran, not that
  a human or a real task confirmed the result.
- **A high score is not proof the skill works.** A clean, well-structured, long-winded skill that
  replies at all can score well without ever being right. Read the sub-scores and anti-pattern list,
  not only the composite.
- **A low score is a useful pointer.** Check `layers[0].anti_patterns` and the per-dimension
  grades: the score is good at surfacing structural problems and poor triggering descriptions.
- **Badges and `--threshold` are coarse gates.** Use them for triage or a minimum structural bar;
  for plugin-level badges (including the weekly CI report) the badge comes from the static layer
  alone, so it says nothing about runtime behavior.
- **For ranking, fix the protocol.** Same depth, same judge count, same CLI version; rerun judge
  and Monte Carlo layers and average or take the median before ranking close skills. For any
  comparison you need to reproduce, use the static layer (`--depth quick`).

In one line: the score is a repeatable structural lint wrapped in two unvalidated model-based
signals. It ranks skills measured identically and points to what to fix; it does not measure
whether a skill does its job.
