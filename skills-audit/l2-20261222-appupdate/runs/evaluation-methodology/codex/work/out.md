# How to rank agent skills with PluginEval

Use the 0–100 score to **shortlist skills for review**. A score of 85 means the skill scored well on the checks that ran. It tells you neither how often the agent will choose it correctly nor whether it will solve 85% of your tasks. Both the LLM judge and Monte Carlo layers are experimental and have yet to be validated against human labels.

## What each layer measures

**Static checks catch defects in the instructions.** This fast, deterministic lint reads `SKILL.md` and checks its references without calling a model. It can flag missing trigger language, broken links, repetition and structural gaps. It never runs the skill, so even a perfect score leaves routing and answer correctness untested.

**The LLM judge estimates how the instructions might work.** From the description, a model writes five prompts that should trigger the skill and five that should not. It predicts the routing decisions and reports its own F1 score, which combines precision and recall. The judge never checks those predictions against actual routing. Three other calls see only the first 3,000 characters of `SKILL.md`. They assess scope, suitability for delegated work and expected output on three imagined tasks. They can highlight unclear instructions but never grade completed work.

**Monte Carlo samples model replies under narrow conditions.** The model receives the skill text with one of 15 generated prompts, all of which should trigger the skill. Repeating these prompts over 50 or 100 runs gives observations of errors and token use, but adds no unrelated requests to test false activations.

Two measures deserve particular caution. Any nonempty reply counts as “activation,” even though the test supplied the skill directly. “Output quality” is reply length divided by 500, capped at 1. A long, wrong answer can earn full credit on both measures.

## What changes the score

PluginEval blends the available layers within each dimension, then takes a weighted average across measured dimensions. It rescales the weights at both steps, so missing evidence drops out. Each anti-pattern flag reduces the multiplier by 0.05, regardless of severity, down to a minimum of 0.50. For example, two flags turn a pre-penalty 90 into **90 × 0.90 = 81**.

Record the depth beside every score. `quick` (Estimated) uses static checks alone. `standard` (Assessed) adds the judge. `deep` (Certified) and `thorough` (Certified+) add 50 and 100 Monte Carlo runs respectively. These labels describe the procedure. None implies human approval.

Depth changes what the number rewards. At `standard`, the judge alone estimates output quality. At `deep` and `thorough`, reply length supplies 60% of that dimension. A skill can therefore move up the ranking without any improvement in correctness.

## How to use the ranking

Compare similar skills at the same depth with the same model versions and measured dimensions. Inspect the flags and dimension scores, and repeat model-based runs to see whether the ordering holds. Monte Carlo reports confidence intervals for its own measures. The composite has none, so a one-point lead alone gives little reason to prefer a skill.

For a deployment decision, run the actual agent on held-out, representative requests, including near misses. Compare its selections with human labels, count missed and unwanted activations, and check completed work against task-specific acceptance criteria.
