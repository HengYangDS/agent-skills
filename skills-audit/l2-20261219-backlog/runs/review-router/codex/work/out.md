# Review routing: login endpoint, database migration, and cache

Require **correctness, security, and performance** review. Limit **UX** to the login contract unless the client experience changes. Defer **simplification** until blockers are resolved.

This is a plan, not approval. No repository or diff was available. Before review, the lead (`code-reviewer`) should confirm the base revision, full change set, affected callers, and project requirements. Trace what the cache stores and whether login uses it.

## Required reviews

- **Login endpoint — backend API reviewer (`code-reviewer`) for correctness; authentication specialist (`security-and-hardening`) for security.** Trace successful, rejected, and unavailable responses through the caller. Check that only successful authentication creates a session, credentials stay out of logs, and rate limits and error responses protect account privacy.
- **Database migration — database specialist (`deprecation-and-migration`) for correctness and rollout safety.** Check existing rows against new constraints, compatibility with both app versions during rollout, and recovery after partial failure. Ask the database performance reviewer to assess lock duration and backfill cost at representative table sizes. Include the security specialist if sensitive data or permissions change.
- **Cache — caching specialist (`performance-optimization`) for performance; backend reviewer for consistency.** Compare tail latency and database load on hits, cold misses, and concurrent expiry. Trace invalidation after writes and fallback during outages. Have the security specialist check key isolation and sensitive values. If login reads cached state, verify that disabling an account takes effect as required even with a warm cache.

## Cross-cutting checks

- **Test reviewer (`pr-test-analyzer`):** Inspect behavioral assertions even if no tests changed. Look for rejected logins without sessions, migration of populated data, and concurrent cache reads during invalidation.
- **Error-handling reviewer (`silent-failure-hunter`):** Trace dependency failures and retries. Check that migration failures surface, cache fallback follows policy, and authentication never treats an unavailable dependency as proof of identity.

## What to skip or defer

- **UX:** The API reviewer checks that clients can distinguish retryable failures from rejected credentials without revealing whether an account exists. Skip a separate visual and accessibility pass unless the login flow, copy, or interface changes; then involve a UX and accessibility specialist.
- **Simplification:** Ask `code-simplifier` for advisory suggestions only if duplicate checks or confusing fallback branches remain. Skip cosmetic rewrites.
- **Types and documentation:** Skip dedicated passes unless domain types or explanatory claims change. Route those to `type-design-analyzer` or `comment-analyzer`, respectively.

The lead consolidates duplicate findings into one prioritized report. Give each issue a `file:line`, evidence, user impact, owner, and next action. Separate merge blockers from advice and flag unverified risks. After fixes, recheck only the affected behavior and its tests.
