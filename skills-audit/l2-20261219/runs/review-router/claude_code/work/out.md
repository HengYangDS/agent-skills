# Review routing plan: login endpoint, DB migration, caching layer

Scope assumed: one change adding (a) a login endpoint, (b) a database migration, and (c) a caching layer. No diff, repository, or test files were supplied, so this is a routing plan only; it is not a review, and each assignment below still has to be run against the actual change.

## Lenses to use

| Lens | Use it? | Why | Specialist / source |
| --- | --- | --- | --- |
| Correctness | Yes — primary | New auth path, schema change, and cache all change runtime behavior; wrong behavior here is user-visible or corrupts data. | `code-reviewer` lens (whole change, including callers and project rules), then `pr-test-analyzer` for behavioral coverage. `silent-failure-hunter` on the cache layer and migration error paths. |
| Security | Yes — primary | A login endpoint is an authentication boundary; the migration touches credential data; a cache can store or leak session/credential material. | Security specialist: `security-review` (pending changes on the branch) with the `security-and-hardening` skill's OWASP-oriented checklist. If no separate security reviewer is available, the same pass runs directly and is disclosed as not independent. |
| Performance | Yes — targeted | The caching layer exists for performance, so its hit/miss behavior, invalidation, and stampede handling must be checked; the migration can lock or scan a large table. | `performance-optimization` skill / specialist. Narrow to: cache effectiveness and TTL, invalidation on login/logout, query plan and index creation for the migration, hashing cost on login. |
| UX | Conditional — mostly skip | The change is described as an endpoint, migration, and cache, with no UI mentioned. User-facing surface is limited to login error responses. | Only if the change also alters a login screen or client: `accessibility-audit` for the screen, and a UX check on login error copy, account-enumeration wording, and lockout/retry feedback. Otherwise skip and fold error-message clarity into Security and Correctness. |
| Simplification | Yes — last | After correctness and security findings are settled, trim any unnecessary cache abstraction or migration complexity. | `code-simplifier` (advisory, behavior-preserving; no automatic rewrite). |

## Part-by-part assignment

| Part of the change | Lens | Specialist | Focus |
| --- | --- | --- | --- |
| Login endpoint | Correctness | `code-reviewer` | Request validation, session/token lifecycle, callers, repository conventions. |
| Login endpoint | Security | Security specialist (`security-review`) | Password verification and hashing, credential stuffing / rate limiting, session fixation, token storage, timing and error-message differences that allow account enumeration, injection in queries, secrets in logs. |
| Login endpoint | Tests | `pr-test-analyzer` | Negative cases: wrong password, unknown user, locked/disabled account, expired token, rate-limit boundary, malformed input. |
| Login endpoint | Performance | `performance-optimization` | Hash cost per request, rate-limit store lookups; keep brief. |
| Database migration | Correctness | `code-reviewer` | Reversibility/rollback, backfill correctness, nullability and defaults, data preservation. |
| Database migration | Security | Security specialist | Least-privilege DDL, no plaintext secrets or hashes exposed in new columns, permissions on new tables/indexes. |
| Database migration | Performance | `performance-optimization` | Lock duration, index build strategy on large tables, online vs blocking migration, backfill batching. |
| Database migration | Tests | `pr-test-analyzer` | Migration up/down test, existing-data preservation, constraint violations. |
| Caching layer | Correctness | `code-reviewer` | Cache key construction, invalidation on login/logout/password change, consistency with source of truth. |
| Caching layer | Errors | `silent-failure-hunter` | Swallowed cache errors, unjustified fallback to stale or mock data, error propagation, logging with context. |
| Caching layer | Security | Security specialist | Caching of credentials, tokens, or per-user data without isolation; cache key collisions across users; sensitive values in cache dumps/logs; TTL on auth data. |
| Caching layer | Performance | `performance-optimization` | Hit ratio assumptions, TTL, stampede/thundering-herd protection, memory bounds, eviction. |
| Caching layer | Tests | `pr-test-analyzer` | Cache miss/hit, invalidation, concurrent access, expiry boundary. |
| Cross-cutting | Types | `type-design-analyzer` | Only if new domain types are added (e.g. session token, cache key, credential record): invariants and encapsulation. |
| Cross-cutting | Simplification | `code-simplifier` | After the above: remove speculative cache options or wrapper layers, keep behavior unchanged. |

## What can be skipped

- **UX** as a standalone lens unless a login UI or client flow is part of the change; error wording is covered under Security (enumeration) and Correctness.
- **`comment-analyzer`** unless the change adds or edits comments/docs; run only on new comments if present.
- **`type-design-analyzer`** if no new types are introduced.
- **`accessibility-audit`** unless a login screen is changed.
- **Full `code-simplifier` pass before correctness/security findings are resolved**; it is last and advisory.
- **Static visual review**: no UI change described.

## Order and notes

1. Security and Correctness in parallel on the login endpoint and migration (highest risk).
2. `silent-failure-hunter` and `pr-test-analyzer` alongside or immediately after.
3. Performance on the cache and migration.
4. `code-simplifier` last.
5. Deduplicate shared evidence: a finding found by both `code-reviewer` and the security pass is reported once under its highest-severity lens.
6. Re-review the changed acceptance boundary after fixes, rather than rerunning every lens.

## Unproved / limits

- No change diff, repository rules, or tests were available, so specialist names and focus areas are recommendations, not findings.
- Whether a dedicated security specialist is available in this consumer is unconfirmed; if not, run the security pass directly and label it as not independent.
- The existence of a login UI, new types, or new comments is unknown; the conditional lenses above are pending that check.
