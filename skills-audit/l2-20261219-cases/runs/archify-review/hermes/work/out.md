# Review: Redis cache for the product catalog

**Verdict: not ready to commit as proposed.** Caching the catalog is plausibly worthwhile, but the proposal rests on an unmeasured latency claim, and "a cache-invalidation hook on every write path" is the most expensive and most fragile way to keep a cache correct. Measure first, then prefer a design where invalidation has one owner and staleness has a hard bound.

Evidence note: this review is based only on the issue text and proposed approach. No repository, latency data, or write-path inventory was available.

## Value

- **The problem is stated, not shown.** "Cut latency" has no baseline (current p95/p99, where the time goes: DB query, serialization, network), no target, and no read/write ratio. A catalog is usually read-heavy and a good cache candidate, but that is an assumption until measured. If the time is spent in an unindexed query or an N+1 fetch, the cache hides a cheaper bug.
- **Beneficiaries are real but unquantified.** Shoppers and any service reading the catalog would benefit from faster, cheaper reads, and the DB would carry less load. How often latency actually hurts users, and whether it is worth doing now, depends on that baseline.
- **Freshness requirements are not stated.** Prices and stock tolerate seconds of staleness far less than descriptions and images. A single cache with one invalidation policy for the whole catalog assumes the strictest field applies to all of it.

## Cost

- **Per-write-path hooks scale with the codebase, not the problem.** Every write path — admin edits, imports, bulk jobs, pricing syncs, stock updates — must call the hook, and every future write path must remember to. A missed one produces silent stale data that no test catches unless each path has its own test.
- **Dual-write correctness is hard.** A write can succeed in the database while the invalidation fails, leaving stale entries until TTL. A concurrent read can repopulate the cache with the old value after the invalidation. Handling these needs retries, versioned keys, or an outbox — none of which the proposal mentions.
- **Permanent coupling.** Each write path gains knowledge of the cache layer. That is ongoing cost in review, testing, and onboarding, not a one-time addition.
- **New infrastructure.** Redis adds an operational dependency: availability, memory sizing, monitoring, and a fallback path when it is down. If the read path does not fall back to the database on cache failure, the cache becomes a new outage source.

## Impact

- **Correctness risk on customer-facing data.** Stale price or stock can mean wrong charges or overselling. This is the main reason to be conservative about invalidation design.
- **Affected modules:** catalog read path, every catalog write path, deployment configuration, monitoring, and tests for each write path.
- **Maintainability:** invalidate-on-write scattered across paths adds coupling and constraints to future development. The change improves read performance but makes the write side more fragile.
- **Compatibility:** the external API need not change; the operational dependency and failure behavior are the real compatibility surface.

## Better alternatives, cheapest first

1. **Measure.** Instrument the catalog read path, find the dominant cost, and state a target. This decides whether any cache is needed and what hit rate would justify it.
2. **Fix the query or the response path.** Indexes, removing N+1 queries, HTTP/CDN caching with ETag or short max-age often cut latency with no new consistency problem.
3. **Cache-aside with a short TTL and no write-path hooks.** Bounded staleness, one place to reason about, and no coupling to write paths. Viable wherever seconds of staleness are acceptable; possibly use a separate longer TTL for descriptive fields.
4. **If immediate invalidation is required, put it in one owner.** A single write choke point (repository or service layer that already owns catalog writes), or versioned cache keys bumped on write, or an outbox/event-driven invalidation. Keep a TTL as a safety net regardless. Do not add hooks to each path.

## Unresolved questions that decide the outcome

- What is the current latency, where is it spent, and what target is being missed?
- What is the read/write ratio and expected hit rate?
- Which fields need strong freshness (price, stock) and which tolerate staleness?
- How many catalog write paths exist, and do they already share a data-access layer?
- Who owns Redis operationally, and what happens to reads when it is unavailable?
