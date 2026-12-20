# Architecture Brief: URL Shortener at 100M Redirects/Day

## 1. Requirements

### Functional

- Create a short link for a long URL; optional custom alias, expiry and TTL.
- Resolve `GET /{code}` to a `302` (or `301`) redirect to the target.
- Edit or delete links owned by the creator; revoke an alias.
- Click analytics: count, referrer, coarse geography and time bucket, near-real-time but never in the redirect path.
- Abuse handling: blocklist, rate limits, malware/phishing scan of targets before activation.

### Non-Functional (assumed unless the product says otherwise)

| Area | Target | Note |
| --- | --- | --- |
| Load | 100M redirects/day | 100e6 / 86,400 ≈ 1,160 rps average; design for 5× peak ≈ 6k rps, headroom to 10k |
| Writes | ~1M creates/day (~12 rps avg) | Assumes a 100:1 read/write mix; verify with product |
| Redirect latency | p99 < 50 ms server-side, < 100 ms end-to-end | Cache hit is the common path |
| Availability | 99.99% on the redirect path (~53 min/year) | Creation and analytics may be 99.9% |
| Durability | No lost link after a 201 response | RPO 0 for committed links; analytics may lose seconds |
| Storage | ~100M links/year, ~0.5 KB each → ~50 GB/year | Metadata only; analytics in a separate store |
| Security | TLS everywhere, no open-redirect abuse | Rate limit creates and redirects per IP/key |

### Constraints

- Redirect path must keep working when analytics or the admin plane is down.
- No requirement for global sub-100 ms yet; single region first, multi-region is a later extension.

## 2. High-Level Architecture

```mermaid
graph TD
    U["User / browser"] --> CDN["CDN edge (TLS, cache, WAF)"]
    U --> LB["Global load balancer"]
    CDN --> RS["Redirect service (stateless, N pods)"]
    LB --> RS
    RS --> L1["In-process LRU cache"]
    RS --> RC["Redis cluster (shared cache)"]
    RS --> DB[("Link store (PostgreSQL, primary + replicas)")]
    RS -. async .-> Q["Event stream (Kafka / Kinesis)"]
    Q --> AN["Analytics consumer"]
    AN --> OLAP[("Analytics store (ClickHouse)")]
    C["Creator / API client"] --> API["Management API"]
    API --> KS["Key service (ID allocator)"]
    API --> DB
    API --> SCAN["URL safety scanner"]
    API --> BILL[("Accounts / billing DB")]
```

### Components

- **CDN edge** — terminates TLS, applies WAF and rate limits, caches popular redirects for a short TTL. Absorbs the hot keys (viral links) so the origin sees a fraction of traffic. Extension point for multi-region.
- **Redirect service** — stateless, horizontally scaled; one job: code → target URL. Lookup order: in-process LRU → Redis → link store. Emits one fire-and-forget event per click. Never blocks on analytics.
- **Key service** — allocates short codes. Pre-generates codes in blocks and hands them out, so no coordination per create and no collision on the normal path. Custom aliases are checked by a unique constraint in the link store.
- **Management API** — create/edit/delete, auth, ownership, quota. Calls the safety scanner before activating a link.
- **Link store** — PostgreSQL: `links(code PK, target_url, owner_id, created_at, expires_at, status, is_custom)`. Primary handles writes; read replicas serve misses. One table is enough at this scale (~50 GB/year).
- **Redis cluster** — shared second-level cache, `code → target_url` with TTL. Holds the working set (hot 20% ≈ millions of keys, a few GB).
- **Event stream + analytics** — click events go to a durable queue, a consumer aggregates into ClickHouse. Losing a few events is acceptable; losing a redirect is not.
- **Safety scanner** — checks target against blocklists and phishing feeds at create time and on a periodic re-scan.

## 3. Key Decisions (ADRs)

### ADR-001: Short codes from a pre-allocated block counter, base62, 7 characters

**Context.** 62^7 ≈ 3.5 trillion codes, enough for decades at 100M links/year. Random codes need collision checks; sequential codes are guessable and leak volume.

**Decision.** Key service hands out blocks of IDs from a database sequence (or a leased counter). Encode with base62 after a bit-shuffle/offset so codes look random and are non-enumerable. 7 chars at 100M/year lasts ~35,000 years; 6 chars (56B) also suffices, 7 gives headroom and fixed width.

**Alternatives.** Hash of URL (needs collision handling, same URL can't get distinct codes); UUID (too long); random 7-char with retry (fine, but wastes writes on collision as the space fills).

**Trade-off.** Codes are opaque, not human-memorable; custom aliases cover that need.

### ADR-002: PostgreSQL for links, not a sharded KV, at this scale

**Context.** ~1M writes/day and ~1.2k rps reads. That is small for one primary with caching.

**Decision.** One PostgreSQL primary with read replicas and synchronous or near-synchronous standby. Writes are tiny and rare. Redirect reads are served by cache; misses hit replicas.

**Alternatives.** DynamoDB/Cassandra: better for 10× growth and multi-region writes, but more operational surface than needed now. A sharded KV is the documented extension point when a single primary's write or storage ceiling is actually approached (roughly 10× current volume or > 1 TB).

**Trade-off.** Write availability depends on one primary; mitigated by automated failover (managed HA) and by the fact that redirects keep serving from cache/replicas during a primary outage. Creates fail during failover — acceptable at 99.9% for the admin plane.

### ADR-003: Three-tier cache with short TTL, 302 by default

**Context.** Most traffic is a small set of hot links. Caching at the edge cuts origin load and latency. But cached redirects make edits and expiry take time to take effect, and `301` is cached aggressively by browsers.

**Decision.** Default `302` (or `307` when method preservation matters). Edge cache TTL 60 s, Redis TTL 1 h, in-process LRU 30 s. Edits/deletes publish an invalidation to Redis and the edge (purge by URL); expiry is enforced on every cache miss and by TTL. `301` only on explicit opt-in for links the owner promises never to change.

**Trade-off.** Up to ~60 s of stale redirect after an edit unless purge succeeds; acceptable, and a delete with legal urgency can force a synchronous purge.

### ADR-004: Analytics off the critical path

**Decision.** The redirect handler writes an event to an in-memory buffer flushed to the queue asynchronously, then returns. If the queue is unavailable, events are dropped and counted, not retried in the request path.

**Trade-off.** Counts are approximate (at-least-once, some loss under outage), which is fine for click counts and geography.

### ADR-005: Single region first, edge cache as the multi-region step

**Decision.** One region with a managed HA database and CDN edge in front. If latency SLOs later require origin reads in several regions, add read replicas per region; the redirect service is already stateless and the cache keys are region-agnostic.

## 4. Request Flows

**Redirect.** `GET /{code}` → CDN (hit: return) → redirect service → LRU → Redis → replica → `302 Location: target`. Unknown code → `404` with a short negative cache (5 s) to stop enumeration and repeated misses. Expired or disabled → `410`/`404`. Then emit click event.

**Create.** `POST /links` → auth, quota, rate limit → safety scan → key service block (or custom alias uniqueness check) → insert row → `201 {code, short_url}`. New codes are not pre-warmed; the first click warms the cache.

## 5. Failure Modes

| Failure | Impact | Mitigation |
| --- | --- | --- |
| Redis down | Higher latency, more DB load | LRU still serves hottest; replicas absorb rest; circuit breaker to DB |
| Primary DB down | Creates fail; redirects continue | Managed failover; reads from replicas/cache; admin plane returns 503 |
| Replica lag or down | Some cache misses fail | Route misses to primary on replica error; bounded retry |
| Event stream down | Analytics gaps | Drop and count events; never block redirect |
| CDN purge failure | Stale redirect up to TTL | Short TTL bounds exposure; retry purge; manual purge tool |
| Hot-key storm (one viral link) | Origin overload | Edge cache absorbs; per-key request coalescing in the redirect service |
| Key service down | Creates fail, redirects fine | Lease blocks of IDs in advance; buffer of pre-allocated codes |

## 6. Security and Abuse

- Rate limits: per IP on redirects (generous, e.g. 100 rps) and per account on creates.
- Create-time validation: scheme allowlist (`http`, `https`), block private/link-local addresses and the service's own domain (SSRF and redirect loops), blocklist and phishing-feed check before activation.
- Codes are non-enumerable; custom aliases cannot shadow reserved paths (`api`, `admin`, `health`).
- Auth for the management plane via OAuth/OIDC; redirects are public and unauthenticated by nature.
- Logs never contain full target URLs with query tokens; hash or truncate.

## 7. Observability

- Metrics: redirect rps, cache hit ratio (LRU, Redis, CDN), p99 latency, 4xx/5xx, event-drop count, replica lag, key-service block exhaustion.
- Alerts on redirect availability, p99 latency, cache hit ratio drop, primary failover, event-drop rate.
- Tracing sampled (1%) on the redirect path; structured logs with `code` but not full URLs.

## 8. Capacity Summary

| Resource | Estimate |
| --- | --- |
| Redirect service | ~6k rps peak; ~10–20 pods of 1k rps each, stateless |
| Redis | working set of hot codes, a few GB; 3-node cluster for HA |
| PostgreSQL | ~50 GB/year of links; one primary + 1–2 replicas |
| ClickHouse | 100M events/day × ~200 B ≈ 20 GB/day raw, compressed far less |
| Event stream | 100M events/day ≈ 1.2k msg/s avg, ~6k/s peak |

## 9. Open Questions (need product answers before build)

- Read/write ratio and expected number of links per day (drives ADR-002 sizing).
- Whether links must be editable after creation (drives 301 vs 302 default and purge design).
- Retention: do expired links and their analytics get deleted, and after how long?
- Regional latency requirement (drives when the multi-region extension is needed).
