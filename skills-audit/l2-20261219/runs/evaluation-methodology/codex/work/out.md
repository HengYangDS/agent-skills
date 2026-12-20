# How to rank agent skills with PluginEval

**Use the 0–100 score to shortlist comparable skills for review.** An 84 means the skill scored well on the checks that ran. It gives no estimate of how often the agent will complete a real task. Both model-based layers are experimental and have yet to be validated against human labels.

## What each layer tells you

**Static checks find structural defects.** This fast, deterministic lint check reads `SKILL.md` and checks its references. It can flag a missing trigger phrase or a broken link. It never runs the skill, so even a perfect score leaves two questions open. Will the agent choose the right skill? Will it produce a correct answer?

**The LLM judge estimates how the instructions might work.** Haiku reads the description, generates five prompts that should trigger the skill and five that should not, then predicts the selections. Its self-reported F1 summarizes predicted precision and recall. PluginEval never checks those predictions against actual routing. Sonnet sees only the first 3,000 characters of `SKILL.md`. It rates scope and fit for delegated work, then estimates output quality for three imagined tasks without grading completed work. Fresh prompts and model changes can move the score.

**Monte Carlo runs show how often the model responds and how many tokens it uses.** The model receives the skill text alongside one of 15 generated in-scope prompts. Repeating them gives more observations of the same cases. Any nonempty reply counts as activation, and only run errors count as failures. No unrelated prompts test whether the skill stays idle. The output quality measure is `min(reply length / 500, 1)`, so a long, wrong answer can earn full credit.

## How to read the ranking

PluginEval blends the available layers within each dimension, then averages the measured dimensions by weight. It rescales weights at both steps, so missing evidence drops out. No layer measures code template quality. Each static anti-pattern flag reduces the multiplier by 0.05 regardless of severity, down to 0.50. A weighted average of 0.80 with two flags yields **72 points** (`100 × 0.80 × 0.90`).

**Keep the evaluation depth, evaluator version, model setup and measured dimensions consistent across the ranking.** Depth labels describe which checks ran. Badges such as Gold reflect score thresholds alone. Neither establishes human approval.

| Depth      | Label      | Evidence for a skill                                  |
| ---------- | ---------- | ----------------------------------------------------- |
| `quick`    | Estimated  | Static checks only, useful for repeatable comparisons |
| `standard` | Assessed   | Static checks and the judge                           |
| `deep`     | Certified  | Both plus 50 Monte Carlo runs                         |
| `thorough` | Certified+ | Both plus 100 Monte Carlo runs                        |

Changing depth changes what the score rewards. At `standard`, the judge supplies the entire output quality score. At `deep`, reply length supplies 60% of it. Plugin directories always receive static checks only, so rank them separately.

Treat close scores as a tie for review. Monte Carlo intervals cover individual measures only. The composite has no confidence interval. Before choosing a winner, run the finalists in your agent on the same representative requests, including cases where the skill should stay idle. Compare actual selections with human labels and grade the resulting work against agreed task criteria.
