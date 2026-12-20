# Checkout API latency goal

**Outcome:** By the end of December 31, 2026 (Q4, Asia/Shanghai), reduce checkout API p95 request latency from the reported 900 ms to **under 300 ms**.

**Artifact and scope:** Optimize the checkout API’s server-side request path, including its database queries and downstream calls. Update the checkout regression tests as needed.

**Out of scope:** Client changes, unrelated endpoints, changes to downstream services, and changes to the public API contract or checkout business rules.

**Verification:** Use the same latency query, environment, and request population as the baseline. At comparable traffic volume and mix, measure p95 separately for three consecutive 24-hour windows ending by the deadline. Each window must show p95 below 300 ms and an error rate no higher than baseline. All checkout regression tests must pass. Record the query, window timestamps, request counts, p95 values, error rates, and test results.

**Stop condition:** Stop successfully when all checks pass. If the baseline cannot be verified, progress requires work outside scope, or the deadline arrives without a pass, stop and report the evidence and the decision needed before continuing.
