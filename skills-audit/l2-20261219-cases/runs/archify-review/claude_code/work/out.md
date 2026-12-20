# Review: Redis cache in front of the product catalog

**Basis:** This is a paper review of the proposal as stated. No repository, issue thread, benchmark data, or write-path inventory was provided, so every judgement below that depends on the system's actual behaviour is marked as an assumption or an open question, not a verified fact.

## Verdict

Do not commit to this approach as proposed.

The problem — catalog read latency — is plausible and worth investigating, but the proposal starts from a solution rather than from evidence of where the latency comes from. The specific mechanism, a hand-added cache-invalidation hook on every write path, is the most expensive and most fragile way to keep a cache fresh. Approve the investigation, not this design.

## Value

What is real:

- A slow catalog read path hurts the pages users see most, and a catalog is usually read far more often than it is written, so a cache can pay off if the backend is actually the bottleneck.
- Nothing in the proposal shows that it is. No p50/p99 latency, no SLO, no query plan, no read/write ratio, no catalog size, no change rate.

What is unproven:

- That the database is the source of the latency (rather than N+1 queries, missing indexes, serialization, network hops, or the frontend).
- That a cache would hit often enough to matter.
- Whether the latency is bad enough to justify a new always-on dependency.

If the latency is already acceptable or the cost sits outside the database, the whole change buys little.

## Cost

- **Infrastructure:** Redis becomes a permanent dependency on the read path: deployment, high availability, memory sizing, eviction policy, monitoring, and an owner. A cache outage must fail open to the database, which needs handling (and thundering-herd / stampede protection on cold or recovering caches).
- **Code:** cache-aside logic on reads plus invalidation hooks on every write path. "Every write path" is open-ended: admin screens, bulk imports, background jobs, migrations, other services, direct database fixes. Each missed path silently serves stale catalog data.
- **Races and edge cases:** read-populate versus write-invalidate ordering, TTL as a backstop, partial failures where the write commits but the invalidation does not.
- **Verification:** tests for hit, miss, stale-after-write, and cache-down behaviour across all write paths, plus load tests to prove the hit rate and latency gain are real.
- **Ongoing maintenance:** every future feature that writes catalog data must remember the hook, and every reviewer must know to check for it. That is a standing tax on the whole codebase for one endpoint's latency.

## Impact

- **Correctness:** the catalog is user-visible and often carries price and availability. Stale price or stock is worse than slow: it can mislead customers and create real order or compliance problems. If volatile fields are cached, the tolerance for staleness must be stated explicitly.
- **Coupling:** hooking every write path ties unrelated modules to the cache. A cache should be a read-side optimization; this design pushes cache concerns into the write side of the domain.
- **Availability:** one more thing that can fail in front of the catalog, and one more place where a failure is invisible (stale data looks fine).
- **Maintainability:** it adds a second source of truth for catalog state unless invalidation is derived from the existing source of truth.

## Better alternatives, in order of cost

1. **Measure first.** Profile the catalog endpoints, inspect query plans, check indexes and N+1 patterns, and fix the actual bottleneck. Often cheaper and strictly better than a cache.
2. **HTTP or edge caching.** Public catalog pages can be cached at the CDN/browser with `Cache-Control`/ETag and purged on publish — no application write-path hooks, and it helps the common anonymous case.
3. **Derive freshness instead of hooking writes.** If an application cache is still justified, key entries by a version or `updated_at` read from the existing catalog source (or invalidate from a change stream/outbox), and keep a short TTL. This avoids asking every write path to remember something.
4. **Use an existing cache layer or in-process cache first** if the app already has one or runs few instances and the catalog changes rarely — smaller blast radius, no new service.
5. Only then consider Redis with a cache-aside read path and derived invalidation.

## Recommendation

1. Ask for evidence before design: latency numbers against an SLO, where time is spent, read/write ratio, catalog size and change rate, whether price/stock are in scope, and how stale is acceptable.
2. If the evidence justifies a cache, reject the "hook every write path" design in favour of derived invalidation (version/updated_at keys, publish-time purge, or change events) with TTL backstop and fail-open reads.
3. If the evidence points at the database or query layer, fix that instead; the cache question can be revisited afterward.

## Open questions that decide the outcome

- What are the current catalog read latencies against the target?
- Is the database the bottleneck?
- How often does catalog data change, and how stale may it be?
- Are price and stock in the catalog payload?
- How many app instances, and is there an existing cache or CDN in place?
- Who owns operating Redis?

## Summary

Value: potentially real, but unverified. Cost: high — new infrastructure, write-path coupling across the codebase, invalidation races and testing. Impact: correctness risk on user-visible price/stock, and a standing maintenance tax. The approach is not worth committing to as proposed; measure, fix cheaper causes, and prefer derived invalidation over hooks on every write path.
