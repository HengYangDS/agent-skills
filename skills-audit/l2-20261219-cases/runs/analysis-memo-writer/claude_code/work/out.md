# New checkout button A/B test—stakeholder memo

**For:** Growth lead · **Decision this feeds:** whether to ship the new checkout button

**Headline.** Over a 14-day randomized test with 12,400 users per arm, the new checkout button raised conversion to 4.2% from 3.8% in control (a 0.4 percentage point difference) and revenue per user by 1.9%.

## What this number is

- **Conversion** is the share of users in each arm who converted during the 14-day test: 4.2% in the new-button group and 3.8% in control. It is a per-user rate over the test window, not a count of conversions or a per-visit rate. The population is the 12,400 users per arm in the test; eligibility criteria were not supplied.
- **Revenue per user** was 1.9% higher in the new-button group than in control over the same 14 days. This is a relative change; no baseline dollar figure, currency, or revenue definition was supplied.
- Random assignment was stated, so differences between arms are attributable to the button rather than to user differences for the tested population and window; sampling uncertainty is covered below.

## What it is not

- **Not yet shown to be larger than chance.** No confidence interval, significance test, or power calculation was supplied for the 0.4 pp conversion difference or the 1.9% revenue-per-user lift.
- **Not proof of a sustained or company-wide effect.** The result covers 14 days and the tested users only; novelty, seasonality, and segments outside the tested population are not measured.
- **Not a measure of order value or absolute revenue.** The conversion lift is about 11% in relative terms (0.4 ÷ 3.8), larger than the 1.9% revenue-per-user lift; that implies revenue per converting user was about 8% lower in the new-button group (derived: 1.019 ÷ 1.105 ≈ 0.92). The supplied figures do not explain this.

## Method

- **Source:** Randomized A/B test: 12,400 users in the new-button arm and 12,400 in control, tracked for 14 days.
- **Transformation:** Conversion rate and revenue per user were computed per arm over the 14 days; supplied outputs are the two conversion rates (4.2%, 3.8%) and the relative revenue-per-user change (+1.9%).
- **Comparison:** New-button group against control. No notebook, query, or data file was supplied; ask the analyst for the reference so the numbers can be rerun.

## Caveats and limitations

Each of these is implied by the test design and was not addressed in the supplied findings; none is confirmed.

- **Significance and power:** 12,400 users per arm over 14 days were supplied, but whether the sample could reliably detect a 0.4 pp difference was not supplied.
- **Randomization integrity:** Randomization is stated, but the assignment unit (user or session), the assignment method, baseline balance between arms, and any cross-arm contamination were not supplied.
- **Duration, timing, and segments:** No pre-test baseline or post-test follow-up, and no breakdown by device, new vs. returning users, or other segments; whether the lift persists, reflects novelty or seasonality, or is driven by one subgroup was not supplied.
- **Revenue definition:** Whether revenue is gross or net of refunds and discounts, its currency, and its baseline level were not supplied.
- **Data quality and metric stability:** Checks for duplicate users, bots, test accounts, missing days or users, post-window refunds, and any users or transactions filtered out and why; whether conversion or revenue definitions changed during the 14 days; and whether anything else changed in one arm were not supplied.
- **Metric tension:** The conversion lift (about 11% relative) is larger than the 1.9% revenue-per-user lift, which implies revenue per converting user was about 8% lower in the new-button group (derived: 1.019 ÷ 1.105 ≈ 0.92); the supplied material does not explain it.

## What would change this conclusion

- A significance test or confidence interval that includes zero for the 0.4 pp conversion difference or the 1.9% revenue-per-user lift would remove the basis for calling the button an improvement.
- A revenue-per-converting-user or average-order-value cut showing a material drop in the new-button group would indicate the button converts more, smaller orders.
- A split by time (first week vs. second week) or by segment showing the lift fades or is concentrated in one subgroup would limit the claim to that window or subgroup.
- A longer post-test readout or a post-rollout holdout showing the lift decays would point to novelty or seasonality rather than a durable effect.

## Recommended next step

**Growth lead:** ask the analyst for the significance test and confidence intervals on the 4.2% vs. 3.8% conversion difference and the 1.9% revenue-per-user lift, plus the revenue-per-converting-user cut, before deciding whether to ship the new checkout button.

---

**Figures used** (every number as supplied)

| Figure | Meaning | Source |
| --- | --- | --- |
| 12,400 | Users per arm | Supplied finding |
| 14 days | Test duration | Supplied finding |
| 4.2% | Conversion, new-button group | Supplied finding |
| 3.8% | Conversion, control group | Supplied finding |
| randomized | Assignment method | Supplied finding |
| 1.9% | Rise in revenue per user (new-button vs. control) | Supplied finding |
| 0.4 pp | Absolute conversion difference | Derived: 4.2% − 3.8% |
| ~11% | Relative conversion lift | Derived: 0.4 ÷ 3.8 |
| ~8% lower | Implied revenue per converting user, new-button group | Derived: (1 + 0.019) ÷ (4.2 ÷ 3.8) ≈ 0.92 |
