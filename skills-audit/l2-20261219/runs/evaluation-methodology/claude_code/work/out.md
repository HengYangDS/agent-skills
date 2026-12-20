# What a single 0–100 PluginEval score can and cannot tell us

## Bottom line

The composite score adds up three different instruments with fixed weights. Only the static layer is
deterministic. The LLM judge and Monte Carlo layers are experimental, and nobody has checked their numbers against
human labels. So the composite is a structural-hygiene score with model opinion mixed in. It is not a measurement
of how well a skill works in use.

It can rank skills only within one evaluation depth and one tool and model version, and even there it works as
triage: a low score points at defects you can fix, and a high score does not show that a skill is good. Do not rank
skills scored at different depths against each other, and do not read a gap of a few points as a real difference.

## How the number is built

For each dimension the engine blends the layer scores that exist and renormalizes the blend weights over those
layers. It then sums the weighted dimension scores, renormalizing the dimension weights over the dimensions that
have a score. Finally it multiplies by 100 and by the anti-pattern penalty, `max(0.5, 1.0 - 0.05 * flags)`.

Because of the renormalization, the depth decides which layer the number mostly comes from:

| Depth                | Label                  | Static | Judge | Monte Carlo | Largest single inputs                                                           |
| -------------------- | ---------------------- | ------ | ----- | ----------- | ------------------------------------------------------------------------------- |
| `quick`              | Estimated              | 100%   | none  | none        | `frontmatter_quality` 37.9%, `orchestration_wiring` 30.3%                       |
| `standard` (default) | Assessed               | 35.3%  | 64.7% | none        | judge orchestration 18.8%, judge triggering 16.8%, judge output quality 16.1%   |
| `deep` / `thorough`  | Certified / Certified+ | 24.4%  | 42.6% | 33.0%       | judge orchestration 17.9%, Monte Carlo activation rate 15.3%, judge scope 12.2% |

These shares are my calculation from the documented weights. A layer's share in one dimension is the dimension's
weight divided by the sum of the weights of the dimensions that have a score, times the layer's blend weight divided
by the sum of the blend weights present for that dimension. At `quick` depth the scored dimensions' weights sum to
0.66, so `triggering_accuracy` is 0.25 / 0.66 = 37.9% of the score, all of it from `frontmatter_quality`. At `deep`
depth they sum to 0.98, so the Monte Carlo part of `triggering_accuracy` is 0.25 / 0.98 × 0.60 = 15.3%.

Two dimensions are special. No layer ever scores `code_template_quality`, and only the Monte Carlo layer scores
`robustness`, so it counts only at `deep` and `thorough`. A plugin directory gets the static layer only, whatever
depth you ask for, and its score includes the 6% `harness_portability` share that a skill's composite leaves out.

## Static layer (lint)

What it can tell us:

- It gives the same result on every run and makes no model calls, so it is the only layer fit for repeatable
  comparisons and CI gates.
- It shows whether the expected structure is there: a description of 100 characters or more with a trigger phrase
  and three or more comma-separated contexts, documented inputs and outputs, at least two code blocks, a SKILL.md
  length in the preferred band, a `references/` or `assets/` directory, enough headings, code blocks and tables,
  sections named Example, Usage or Troubleshooting, few repeated lines, and few uppercase MUST, NEVER and ALWAYS.
- It finds six concrete defects: `EMPTY_DESCRIPTION`, `MISSING_TRIGGER`, `OVER_CONSTRAINED` (more than 15 uppercase
  MUST, ALWAYS or NEVER), `BLOATED_SKILL` (over 800 lines with no `references/`), `ORPHAN_REFERENCE` (a link into
  `references/` that points at a missing file) and `DEAD_CROSS_REF` (a skill path that does not resolve).

What it cannot tell us:

- Whether anything in the skill is correct or useful. It checks that the description contains "Use this skill
  when", not that the skill fires when it should, and that an output format is described, not that the output is
  good.
- Its checks are coarse and easy to game. Adding the word "proactively", more headings, code in three languages or
  the words "see also" raises the score without changing what the skill does. Any word that starts with
  "orchestrat", "coordinat" or "dispatch" costs 0.15 in `orchestration_wiring`, even in a harmless sentence.
- It favours one size. `progressive_disclosure` gives 0.60 to a SKILL.md of 200 to 600 lines and 0.20 to one under
  100 lines, so a focused 90-line utility skill loses points, although the judge rubric itself says such a skill can
  be perfectly calibrated. Moving content into `references/` can lower a `quick` score. `DEAD_CROSS_REF` also
  matches ordinary prose such as "skills/agents".
- The penalty counts flags and ignores the severity the report prints.

## LLM judge layer (experimental)

What it can tell us:

- A model's overall reading of things a string check cannot see: whether the instructions read like a worker that
  takes a task and returns output or like an orchestrator, whether the scope fits the purpose, and whether the
  instructions look vague or contradictory. That is useful as a second opinion that tells a human reviewer where to
  look.

What it cannot tell us:

- Whether its scores are right. They have not been checked against human labels, and only one judge runs, because
  nothing reads the `judges` setting, so there is no agreement between judges either.
- Real triggering. For `triggering_accuracy`, Haiku writes 10 prompts from the description, 5 that should trigger
  and 5 that should not, predicts the outcome of each and reports its own F1. The model grades its own predictions
  on its own prompts, and nothing compares them with how prompts are actually routed.
- Real output. For `output_quality`, Sonnet imagines three tasks and rates the output it expects; no output is
  produced.
- Anything past the opening of the skill. The three Sonnet calls see only the first 3,000 characters of SKILL.md, so
  later instructions and everything in `references/` are invisible to them.
- A stable answer. The model writes new prompts and tasks each run, so scores change between runs and between model
  versions. The CLI judge does not load the rubric anchors in `references/rubrics.md` and is not told the skill's
  category.

## Monte Carlo layer (experimental)

What it can tell us:

- It makes real model calls, so it shows whether the model errors with the skill loaded (failure rate; `robustness`
  is 1 minus it) and how long the replies are in tokens (`token_efficiency` is `1 - median_tokens / 8000`).
- Its JSON includes Wilson, bootstrap and Clopper-Pearson intervals for its own measures.

What it cannot tell us:

- Whether the skill fires when it should. Activation rate is the share of runs with any non-empty reply, so it shows
  whether the model answered. Each run sends the SKILL.md text and the prompt straight to the model, so as I read
  the procedure, selection by description is never exercised. Even so, at `deep` depth this measure supplies 60% of
  `triggering_accuracy`, which is 15.3% of the composite.
- Whether the skill stays out of unrelated requests. Every prompt is one that should trigger, so false positives are
  never tested.
- Whether the output is good. Output quality is reply length divided by 500, capped at 1.0: longer scores higher up
  to the cap, whatever the reply says. It is 9.2% of the `deep` composite.
- How the skill does in real use. The 50 runs (100 at `thorough`) repeat 15 prompts that Haiku wrote, so the
  intervals describe repetition of those 15 prompts, not a sample of real requests. The composite's `ci_lower` and
  `ci_upper` fields are always null.

Almost any skill that loads and answers will give non-empty, fairly long replies, so I expect activation rate and
output quality to sit near 1.0 for most skills. If so, about a quarter of a `deep` score (15.3% + 9.2%) would add
points to nearly every skill and separate few of them. This has not been measured.

## How to read the score

1. A score belongs to its depth. Compare only scores of the same depth, and do not compare a skill with a plugin
   directory, which is always scored by the static layer alone. `compare` runs at `quick` depth unless told
   otherwise.
2. The confidence label names the depth that ran. "Certified" means the Monte Carlo layer ran 50 times; it does not
   mean anyone checked the result against human judgment.
3. The composite carries no uncertainty. A `quick` score is exactly repeatable, but it measures structure. At
   `standard` or deeper the run-to-run spread is unknown, so a gap of a few points may be noise. Before ranking,
   score each skill several times at the same depth and treat gaps inside the observed spread as ties.
4. Each anti-pattern flag takes 5% off the whole score: a raw 80 becomes 76 with one flag and 72 with two. Look at
   `layers[0].anti_patterns` before you read the number.
5. Read the dimension breakdown, not only the composite. A single number hides, for example, that 37.9% of a `quick`
   score comes from string checks on the description.
6. Badges are thresholds on the composite (Bronze 60, Silver 70, Gold 80, Platinum 90) and inherit every limit
   above. Plugin badges, including those in the weekly CI report, come from the static layer alone.
7. Ranking skills on this number rewards authors who tune it: more headings, the right trigger words, longer
   replies. Expect the score to rise faster than quality once people are ranked on it.

## Recommended use for the team

- Use the `quick` (static) score, with `--threshold` and the anti-pattern list, as a hygiene gate. It is
  deterministic and cheap, and what it finds can be fixed. Do not treat it as a quality ranking.
- If you need a rank, rank within one depth and one skill category, since the size bands favour some categories.
  Record the depth, the PluginEval version, the judge models and the date with every score, and show ties as ties.
- Treat judge and Monte Carlo scores as prompts for a human review until they are calibrated: have people score a
  sample of skills and check how well the judge agrees with them before the judge counts in a ranking.
- Measure directly what the composite only approximates: triggering through the real harness, with prompts that
  should and should not trigger (precision and recall), and task outcomes that can be checked. PluginEval points to
  its trace-based eval program, described in `evals/README.md` at its repository root, for this kind of work.

## Basis and limits of this note

- Source: the PluginEval methodology as documented in the `evaluation-methodology` skill (its SKILL.md,
  `references/rubrics.md` and `references/improving-scores.md`), read on 2026-12-19. I did not read PluginEval's
  source code or run it; `plugin-eval` is not installed on this machine. Statements about what the code does are the
  documentation's.
- The share percentages are my calculation from the documented weights and renormalization rule, not output of the
  tool.
- That activation rate and output quality sit near 1.0 for most skills is my expectation, not a measurement.
