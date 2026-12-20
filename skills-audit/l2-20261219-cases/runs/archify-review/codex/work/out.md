# Product catalog latency: proposal review

**Keep the latency issue open. Do not commit to Redis hooks on every write.** The proposal gives every writer a permanent responsibility before establishing how much faster shoppers would see a product page.

## Value

A short investigation is worthwhile. If slow requests repeatedly fetch the same products between edits and database reads account for most of the delay, caching could speed up browsing and reduce peak database load. If requests rarely reuse a key, most shoppers pay for a Redis lookup and still wait for the database.

The issue summary provides no latency target, traces, traffic distribution, or code revision. We cannot yet tell how often shoppers wait too long, what causes the delay, or how much Redis would save.

## Cost

The expensive part is keeping writers in sync with what readers cache. The team must find and test every mutation path, including imports and bulk edits if present. Every new writer must know which keys to evict. Adding cached category pages later could turn a product move into three invalidations: the product and both categories. Redis also needs capacity planning, monitoring, and an outage plan.

## Impact

Even complete hook coverage cannot guarantee freshness. On a miss, a reader can fetch the old product, a writer can commit an update and delete the key, and the reader can then cache the old value again. Shoppers could see a withdrawn item or an outdated price. Synchronous hooks also add write latency: if Redis times out after commit, an editor could see a failure for an edit that succeeded.

## What would change the decision

1. **Locate the delay.** The catalog team should agree on a latency target, trace peak traffic by endpoint, count requests over target, and measure database time and repeat reads per key between updates. If one query dominates, test a query or index fix first. Stop if it meets the target.
2. **Pilot one read path only if needed.** Agree on how stale each field may be. Cache frequently read, stable details with a short expiry; read fields requiring immediate freshness from the source. If earlier eviction matters, look for an existing post-commit event that covers all writers so one consumer can own invalidation.
3. **Require a measurable win.** Replay identical traffic with and without the pilot. Require end-to-end 95th-percentile latency to meet the target without degrading writes or exceeding freshness limits during concurrent edits. Measure hit rate and database load. Test cold starts and a Redis outage; verify that bypassing the cache keeps the catalog available without overwhelming the database.

Pattern references: Redis, *Redis cache-aside*; Microsoft Azure Architecture Center, *Cache-Aside Pattern*. Neither provides measurements for this catalog.
