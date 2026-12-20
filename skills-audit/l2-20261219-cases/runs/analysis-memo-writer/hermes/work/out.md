# New checkout button: A/B test results

**Headline.** Over 14 days, the new-button group converted at 4.2% against 3.8% in control (12,400 users per arm). With the sample we had, the 0.4-point gap is not statistically significant (95% CI −0.09 to +0.89 points, p ≈ 0.11, computed from the arm figures). Revenue per user was 1.9% higher in the new-button group.

**What this number is.** Conversion is the share of users in each arm who completed a checkout, counted per user over the 14-day window. Revenue per user is total revenue attributed to the arm divided by its users. That revenue figure was reported as a +1.9% change only; no absolute amounts or confidence interval were provided, so its precision cannot be checked.

**What it is not.** It is not proof that the new button lifts conversion: the interval includes zero, so the result is consistent with no effect and with a gain up to about 0.9 points. It is not a segment or long-run result; it covers 14 days for the users in the test, and repeat-customer or retention effects are not measured. It is not a significance claim on revenue: 1.9% may be noise or driven by a small number of high-value orders.

**Method.** Two-arm randomized test; each arm got 12,400 users over 14 days. The arms were randomized, so the comparison is causal in intent. No further detail on randomization, eligibility, or analysis (e.g. dedupe, outliers) was supplied.

**Caveats and limitations.**
- Conversion: difference 0.4pp, SE ≈ 0.25pp, z ≈ 1.61, two-sided p ≈ 0.11, 95% CI −0.09 to +0.89pp. An effect of this size would need roughly 37,600 users per arm for 80% power at α = 0.05.
- Revenue per user: only the +1.9% relative change was given; absolute revenue, variance and whether that change survives outlier checks are unknown.
- No novelty-effect check, no peeking/stopping rule, and no guardrail metrics (refunds, order value, support contacts) were supplied.
- Results reflect the 14-day window and the tested population; they cannot be generalized to segments or seasons not in the test.

**What would change this.** A larger sample or follow-up test where the conversion interval excludes zero; a revenue breakdown with CI and outlier analysis; guardrail metrics showing no harm. If a follow-up at the same effect size is run with ~38k users per arm and the 0.4pp gap holds, that would support shipping.

**Recommended next step.** Growth lead: decide whether to run a follow-up test sized for the observed effect (~38,000 users per arm) before rolling out the new button.

---

**Figures used**
- 12,400 users per arm, 14 days (given)
- Conversion 4.2% new vs 3.8% control (given)
- Revenue per user +1.9% (given)
- Diff, CI, p, power estimate: computed from the given counts with a two-proportion z-test
