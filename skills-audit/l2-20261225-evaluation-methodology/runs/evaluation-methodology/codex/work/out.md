# How to rank agent skills with PluginEval

Use the **0–100 score to shortlist skills for review**. An 85 means the skill earned 85 points under the chosen evaluation settings. It does not imply an 85% chance of completing a task. Both the LLM judge and Monte Carlo layers are experimental and have yet to be validated against human labels.

## What each layer tells you

**Static checks** read `SKILL.md` without calling a model. They reliably flag issues such as missing trigger instructions, broken references and excessive length. This makes them useful for repeatable checks after edits. A well-formed description can still cause the agent to pick the wrong skill. The checks never run a task or verify an answer.

**The LLM judge** estimates how the instructions will work. One model generates five prompts that should trigger the skill and five that should not. It predicts what will happen, and PluginEval computes F1 from those predictions. The actual agent never chooses a skill in this test. A second model sees only the first 3,000 characters, rates scope and suitability for delegated work, and predicts output quality for three imagined tasks. It can flag unclear responsibilities, miss later instructions and vary between runs.

**Monte Carlo** sends the skill text directly to a model with 15 generated prompts that should all trigger it, repeating them for 50 or 100 runs. This reveals how often calls error and how many tokens replies consume under those conditions. Any nonempty reply counts as activation. The quality measure is reply length divided by 500, capped at 1. A long, wrong answer can earn full credit on that measure. No unrelated prompts test false activations, and repeating prompts adds no new scenarios.

## How to read a score gap

PluginEval blends available layers within each dimension, then combines measured dimensions using their weights. It rescales weights at both steps to cover only available evidence. It multiplies the result by 100 and applies a penalty of 5% of the unpenalized score per flagged anti-pattern, capped at a 50% reduction regardless of severity. For example, one flag turns 90 into 85.5 even if task performance stays unchanged.

Compare skills at the **same depth, model version and measurement coverage**. Quick uses static checks alone. Standard adds the judge. Deep and thorough add 50 and 100 Monte Carlo runs respectively. “Certified” and “Certified+” describe those depths. Plugin directories always receive static checks alone.

Treat a close result such as 85 versus 83 as unresolved. Monte Carlo intervals cover individual measures only. The composite has no confidence interval. Check which dimensions drove the gap and whether the order holds across reruns. Before choosing a winner, give the actual agent representative requests, including near misses where it should leave the skill unused. Record which skill it selects and have reviewers check completed work against agreed task criteria.
