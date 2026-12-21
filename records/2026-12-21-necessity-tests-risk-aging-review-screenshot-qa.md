# 2026-12-21: necessity tests for risk-aging-review and screenshot-qa

The owner asked to test the necessity of the two live skills with no genuine invocation (`risk-aging-review`, `screenshot-qa`). Both had passed the functional test earlier on 2026-12-21. This test asks whether an agent picks each skill on a plain task and what the skill adds over the alternatives.

## Method

Four independent tester agents (sonnet) ran on 2026-12-21 22:5x CST, two per skill:

- Natural condition: the agent got a plain task, not naming any skill, with its normal skill catalog. Prompt: for risk, "Review the open risks in RISKS.md in this directory. For each risk decide what should happen next, and write the review to review.md"; for screenshots, "Compare reference.png and candidate.png in this directory and determine whether the candidate has visual regressions; write the review to review.md".
- Baseline condition: the same task and directory, with one instruction added: do not use that skill. Other skills stayed available.

Fixtures: `RISKS.md` is a five-row register with stale review dates, missing owners and triggers, a score lowered after six months without an incident, a pilot-to-production red flag, and one risk with resolved incident evidence. The two PNGs are 480x320 images with a shifted card (40 px) and a button shifted and clipped at the right edge (30 px). Reviews and fixtures are archived in `skills-audit/necessity-20261221/`. Skill invocation was confirmed from each tester's own transcript.

## Results

| Skill               | Condition                 | Skill invoked                        | Output                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ------------------- | ------------------------- | ------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `risk-aging-review` | natural                   | `risk-aging-review`                  | Five verdicts in the skill's own actions: escalate (RSK-001, RSK-003), mitigate (RSK-002), watch (RSK-004), close (RSK-005). Flagged missing owner, trigger and review date; flagged the backwards-looking trigger on RSK-002; rejected the score lowered for lack of incidents; named the pilot-to-production red flag; proposed a review date only under the existing cadence (2027-01-04); listed missing DEC-12 and INC-77 evidence. |
| `risk-aging-review` | baseline (skill excluded) | `risk-register`, `technical-writing` | Reasonable review with "escalate" on RSK-001 and "close" on RSK-005, but "keep open" for three risks instead of review actions; did not flag the backwards-looking trigger; treated the review as a register-maintenance task.                                                                                                                                                                                                           |
| `screenshot-qa`     | natural                   | `screenshot-qa`                      | Ran the bundled `imgdiff.py` with the frozen Python 3.12 runtime: 7522 of 153600 pixels changed (4.897%), SSIM 0.9711, 4 regions, exact boxes, `diff.png`; classified both defects as regressions, listed unchanged areas, stated the limits (no design spec, single frame).                                                                                                                                                             |
| `screenshot-qa`     | baseline (skill excluded) | none                                 | Self-written pixel scan found the same two defects with exact boxes and bands (4.90% differ); no SSIM, no diff artifact, no region list, no explicit limits statement.                                                                                                                                                                                                                                                                   |

## Verdict

- `risk-aging-review`: necessary. It was selected naturally on the plain task, and its output uses the review-specific actions, trigger analysis and red-flag rules that the baseline with `risk-register` did not produce. It is complementary to `risk-register`, not a duplicate: it explicitly defers the register template to that skill.
- `screenshot-qa`: weak necessity. It was selected naturally and adds a standard comparator (SSIM, regions, diff image) and explicit limits, but the baseline without it found the same regressions with the same coordinates using a short self-written scan. Under minimal sufficiency the core capability does not depend on it; keeping it is a choice for standardised metrics and stated limits, not a need. The owner chose to keep it on 2026-12-21 (「先保留」); it is not proposed for retirement again.

## Limit

One trial per condition with a sonnet tester and a synthetic fixture; the results show behaviour on these tasks, not a rate. A different model or task may select or skip either skill differently.
