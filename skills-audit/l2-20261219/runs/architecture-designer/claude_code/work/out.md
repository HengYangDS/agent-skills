# URL Shortener: High-Level Architecture Brief

- **Status:** Proposed. Not yet reviewed with stakeholders; the open questions in section 11 must be answered before it is accepted.
- **Date:** 2026-12-19
- **Load target:** 100 million redirects per day

## 1. Summary

The service is a read-heavy key-value lookup with a small write side. The design keeps it that way:

- A stateless **redirect service** answers `GET /{code}` from a two-tier cache (in-process, then Redis) backed by PostgreSQL read replicas. It runs active in two regions, and each region is sized to carry all traffic alone.
- A separate **link API** creates and manages links, writing to one PostgreSQL primary in one region. Short codes are 7 random base62 characters, inserted with a conditional write.
- Redirects return **302**, so links can be edited, expired and taken down. Click events leave the redirect path asynchronously through a stream into a columnar store, and never block a redirect.
- At this load the database sees about 60 writes per second at peak and, behind the cache, a few hundred reads per second. No sharding or NoSQL store is needed now; section 9 names the measured triggers that would change that.

## 2. Requirements

### 2.1 Functional

| ID  | Requirement                                                                                    |
| --- | ---------------------------------------------------------------------------------------------- |
| F1  | Redirect `https://<short-domain>/{code}` to the stored long URL.                               |
| F2  | Create a short link from a long URL, through an authenticated API; optional custom alias.      |
| F3  | Optional expiry time per link; expired links return 410 Gone.                                  |
| F4  | Owners can change a link's destination or disable it; operators can block it (abuse takedown). |
| F5  | Per-link click counts over time (assumed requirement, see A5).                                 |

### 2.2 Non-functional

| Area                    | Target                                                                                                                                     |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Redirect throughput     | 100M/day: 1,160/s average, about 5,800/s at peak; each region sized for about 12,000/s                                                     |
| Redirect latency        | Server-side p99 under 20 ms; p50 under 5 ms on a cache hit                                                                                 |
| Redirect availability   | 99.99% (about 53 minutes of failed redirects per year), measured as non-5xx responses                                                      |
| Create API latency      | p99 under 300 ms, including the URL safety check                                                                                           |
| Create API availability | 99.9%; creation may pause during a regional failover                                                                                       |
| Durability              | A created link is never lost after an AZ failure (RPO 0); after a full region loss, RPO is seconds                                         |
| Recovery                | AZ failure: automatic, about 1–2 minutes for writes, none for redirects. Region loss: redirects shift automatically; writes RTO 30 minutes |
| Takedown propagation    | A blocked or edited link stops redirecting to the old target within 1 minute in all regions                                                |
| Retention               | Links are kept until deleted or expired; short codes are never reused                                                                      |
| Privacy                 | Click data stores no full IP address; raw events kept 90 days                                                                              |

### 2.3 Assumptions

Each assumption drives a number above. If one is wrong, the consequence named here applies.

| ID  | Assumption                                                        | If wrong                                                                                       |
| --- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| A1  | Peak is 5x the daily average                                      | Fleet size scales linearly; nothing structural changes                                         |
| A2  | Reads to writes are 100:1, so about 1M new links per day          | At 100x more writes, revisit ADR-003 (section 9)                                               |
| A3  | Average stored row is about 500 bytes, indexes included           | Storage estimate scales linearly                                                               |
| A4  | About 10M distinct links are clicked per day; Redis hit rate 95%+ | A flatter distribution means more replica reads; replicas are sized for 100% cache loss anyway |
| A5  | Click analytics is required                                       | Drop the stream, consumer and ClickHouse (section 4.7); 302 is still kept for takedown         |
| A6  | Users are global, so redirect latency matters on every continent  | One region is enough if users are concentrated; ADR-007 becomes optional                       |
| A7  | One cloud provider, managed services preferred over self-run      | Self-run equivalents (Postgres, Redis, Kafka) work; operations cost rises                      |
| A8  | One redirect instance (2 vCPU) serves about 2,000 redirects/s     | Conservative guess; must be load-tested before sizing the fleet                                |

## 3. Capacity estimates

| Quantity                   | Calculation                                          | Result                                                   |
| -------------------------- | ---------------------------------------------------- | -------------------------------------------------------- |
| Average redirect rate      | 100,000,000 / 86,400 s                               | 1,157/s                                                  |
| Peak redirect rate         | 1,157 × 5 (A1)                                       | about 5,800/s                                            |
| Per-region design rate     | Peak × 2 headroom, because one region must carry all | about 12,000/s                                           |
| Link creation              | 100M / 100 (A2) = 1M/day; / 86,400 s; × 5 at peak    | 12/s average, about 60/s peak                            |
| Links after 5 years        | 1M × 365 × 5                                         | 1.825 billion                                            |
| Link storage after 5 years | 1.825 × 10⁹ × 500 B (A3)                             | about 0.9 TB, before replication                         |
| Code space, 7 base62 chars | 62⁷                                                  | 3.52 × 10¹²                                              |
| Code space used at 5 years | 1.825 × 10⁹ / 3.52 × 10¹²                            | 0.05%, so a random code collides with probability 0.0005 |
| Cache hot set              | 10M links/day (A4) × 500 B                           | about 5 GB, fits one Redis node                          |
| Replica reads, normal      | 5,800/s × 5% miss rate (A4)                          | about 290/s                                              |
| Replica reads, Redis lost  | All peak traffic minus the in-process cache's share  | up to 5,800/s per region                                 |
| Redirect fleet per region  | 12,000/s / 2,000/s per instance (A8)                 | 6 instances, 2 per AZ                                    |
| Redirect egress            | 5,800/s × about 400 B per response                   | about 2.3 MB/s, negligible                               |
| Click events               | 100M × about 200 B                                   | about 20 GB/day raw                                      |

## 4. Architecture

### 4.1 Diagram

```mermaid
flowchart TD
    User["Browser or app"] --> Edge["Edge: CDN/WAF<br/>TLS, DDoS, origin failover<br/>(redirects not cached)"]
    Edge -->|"GET /{code}"| LBA["Load balancer<br/>Region A"]
    Edge -->|"GET /{code}"| LBB["Load balancer<br/>Region B"]
    Edge -->|"/api/*"| API["Link API<br/>Region A"]

    subgraph RA["Region A (write region), 3 AZs"]
        LBA --> RSA["Redirect service<br/>in-process LRU"]
        RSA --> RCA[("Redis<br/>primary + 2 replicas")]
        RSA -->|"cache miss"| PGRA[("PostgreSQL<br/>read replicas x2")]
        API --> PGP[("PostgreSQL primary<br/>+ sync standby")]
        API --> SB["URL safety check"]
        PGP --> PGRA
        IWA["Invalidation worker"] --> PGRA
        IWA --> RCA
    end

    subgraph RB["Region B (read region), 3 AZs"]
        LBB --> RSB["Redirect service<br/>in-process LRU"]
        RSB --> RCB[("Redis<br/>primary + 2 replicas")]
        RSB -->|"cache miss"| PGRB[("PostgreSQL<br/>cross-region replica")]
        IWB["Invalidation worker"] --> PGRB
        IWB --> RCB
    end

    PGP -->|"async replication"| PGRB
    RSA -->|"click events, async"| Stream[["Event stream"]]
    RSB -->|"click events, async"| Stream
    Stream --> Agg["Analytics consumer"]
    Agg --> OLAP[("ClickHouse")]
    API -->|"stats queries"| OLAP
```

### 4.2 Components

| Component           | Responsibility                                                          | Technology (section 6)        | Scaling                                     |
| ------------------- | ----------------------------------------------------------------------- | ----------------------------- | ------------------------------------------- |
| Edge                | TLS near the user, DDoS absorption, WAF rules, failover between regions | CDN/WAF with origin groups    | Provider-managed                            |
| Redirect service    | Resolve code, return 302, emit click event                              | Go, stateless container       | Horizontal; min 6 per region                |
| Link API            | Create, update, disable links; auth; rate limits; stats queries         | Same codebase, own deployment | Horizontal; 3 instances is ample            |
| Redis               | Shared read cache, including negative entries                           | Managed Redis                 | One primary per region; cluster mode at 10x |
| PostgreSQL          | System of record for links, owners, API keys                            | Managed PostgreSQL            | Vertical plus read replicas                 |
| Invalidation worker | Delete cache entries for links changed since its last poll              | Small process, one per region | Single active instance per region           |
| Event stream        | Buffer click events between redirect and analytics                      | Managed Kafka or Kinesis      | Partitions by short code                    |
| Analytics consumer  | Enrich (country, UA family), drop full IP, batch-insert                 | Same codebase, own deployment | Horizontal per partition                    |
| ClickHouse          | Store raw clicks 90 days and aggregates indefinitely                    | Managed ClickHouse            | Vertical first                              |

### 4.3 Redirect path

1. The edge terminates TLS and forwards `GET /{code}` to the nearest healthy region. It does not cache the response (ADR-004).
2. The redirect service rejects a code that does not match `^[0-9A-Za-z_-]{1,32}$` with 404, before any lookup.
3. It looks the code up in its in-process LRU (about 100k entries, 30 s TTL), then in the regional Redis (1 h TTL), then on a regional PostgreSQL replica. Concurrent misses for one code are coalesced into a single replica query, which stops a stampede when a link goes viral or Redis restarts. Not-found results are cached for 5 minutes, so scans for random codes do not reach the database.
4. If the link is active and not expired, it returns `302 Found` with `Location: <long URL>` and `Cache-Control: no-store` (ADR-005). Disabled or blocked links return 404, expired links 410.
5. It hands a click event to an in-memory buffer and returns. A background sender flushes the buffer to the stream. If the stream is unavailable and the buffer fills, events are dropped and counted; the redirect is never delayed (ADR-006).

### 4.4 Create and manage path

1. `POST /api/v1/links` with an API key or session token, body `{long_url, custom_alias?, expires_at?}`. Requests are rate-limited per key and per IP.
2. Validation: `http` or `https` only; at most 2,048 characters; a parseable host; not the service's own domain, which would create a redirect loop.
3. Safety check of the target against a malware and phishing list, with a 200 ms timeout. A match is refused. On timeout the link is created and queued for a full re-scan, which blocks it on a match.
4. The API generates 7 random base62 characters and runs `INSERT … ON CONFLICT (code) DO NOTHING`. If no row was inserted, it draws a new code; at the 5-year occupancy a third attempt is needed with probability about 3 × 10⁻⁷ (ADR-002). A custom alias uses the same insert and returns 409 on conflict.
5. Updates and disables change the row and set `updated_at`; section 4.6 covers how caches learn of it. Codes are never deleted for reuse: an old printed link must not start pointing somewhere new.

### 4.5 Data model

```sql
CREATE TABLE links (
    code        varchar(32) PRIMARY KEY,   -- 7 random chars, or a custom alias
    long_url    text        NOT NULL,      -- at most 2,048 chars, checked by the API
    owner_id    bigint      NOT NULL REFERENCES owners (id),
    status      smallint    NOT NULL,      -- active, disabled, blocked
    expires_at  timestamptz,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX links_owner_created ON links (owner_id, created_at DESC);  -- owner's link list
CREATE INDEX links_updated       ON links (updated_at);                 -- invalidation worker
```

`owners` and `api_keys` are ordinary small tables; API keys are stored as hashes. A cached entry holds only `long_url`, `status` and `expires_at`, so expiry is checked at read time without a database call.

### 4.6 Cache invalidation and takedown

Each region runs one invalidation worker. Every second it reads, from its own region's replica, the codes whose `updated_at` is newer than its last position, and deletes them from that region's Redis. It deletes each code a second time 5 seconds later, which closes the race in which a concurrent cache miss reads the old row from the replica and writes it back after the first delete. The 1 h Redis TTL bounds staleness if both deletes are missed.

Worst-case propagation is replica lag plus the 1 s poll plus the 30 s in-process TTL: within the 1-minute takedown target while cross-region lag stays under about 25 seconds. Replica lag therefore has an alert (section 8). This reuses the replication that already exists and avoids a second write path from the API into each region's Redis.

### 4.7 Analytics path (only if A5 holds)

Click events (`code`, timestamp, region, referrer host, user-agent family, country from a GeoIP lookup, IP truncated to /24 or /48) go to a stream partitioned by code. A consumer batch-inserts them into ClickHouse, which keeps raw rows 90 days and per-link hourly and daily aggregates indefinitely. The link API serves `GET /api/v1/links/{code}/stats` from the aggregates. Delivery is at-least-once; counts can be off by the few events dropped during a stream outage, which is acceptable for click statistics and is reported as a metric.

## 5. Key decisions

### ADR-001: Two deployables from one codebase, not a monolith or microservices

- **Status:** Proposed
- **Context:** The redirect path and the management path differ in load (5,800/s against 60/s), in latency needs and in blast radius. A bad API deploy must not break every short link.
- **Decision:** One repository and one data-access module, built into three deployments: redirect service, link API, analytics consumer.
- **Alternatives:** A single monolith deploys management changes onto the redirect fleet and scales both together. Separate microservices per concern (users, links, analytics, keys) add network hops and ownership boundaries a small team does not need.
- **Consequences:** Positive: the redirect fleet changes rarely and scales on its own; shared code stays consistent. Negative: a shared module change ships to all three, so the redirect service is canaried on every release.
- **Trade-off:** Some coupling is accepted in return for one codebase and few moving parts.

### ADR-002: 7-character random base62 codes with a conditional insert

- **Status:** Proposed
- **Context:** Codes must be short, unique and hard to enumerate. About 60 creations per second at peak.
- **Decision:** Draw 7 random base62 characters from a cryptographic random source; insert with `ON CONFLICT DO NOTHING`; retry on conflict.
- **Alternatives:** A global counter encoded in base62 gives the shortest codes but is enumerable, reveals volume and needs a coordinated sequence. A hash of the long URL needs collision handling and still a uniqueness check, and deduplicates links that owners want separate. A pre-generated key service guarantees uniqueness without retries but adds a stateful component to run.
- **Consequences:** Positive: no coordination between instances or regions; codes reveal nothing. Negative: a rare retry; 7 characters instead of a counter's 5–6.
- **Trade-off:** One extra character and a rare retry are accepted to avoid a coordinating component.

### ADR-003: Managed PostgreSQL as the system of record

- **Status:** Proposed
- **Context:** About 1.8 billion rows and 0.9 TB after 5 years; 60 writes/s at peak; primary-key reads behind a cache, a few hundred per second normally and up to 5,800/s per region if Redis is lost. The management side has relational needs: owners, API keys, listing an owner's links.
- **Decision:** Managed PostgreSQL: primary with a synchronous standby in another AZ, two read replicas in region A, one cross-region replica in region B.
- **Alternatives:** DynamoDB (or another managed key-value store) scales without limit and offers multi-region writes, but is provider-specific and makes the owner and listing queries awkward; it is the planned move if a section 9 trigger fires. Cassandra or ScyllaDB fit the access pattern but are a heavy operational load for this write rate. A sharded PostgreSQL is not needed below several terabytes or thousands of writes per second.
- **Consequences:** Positive: one familiar store for all data, transactional custom-alias checks, simple backups. Negative: writes live in one region; vertical growth has a ceiling, far above this load.
- **Trade-off:** Unlimited write scale and multi-region writes are given up, because the load does not need them.

### ADR-004: Two-tier read cache at the origin; no edge caching of redirects

- **Status:** Proposed
- **Context:** Reads are 99% of traffic and highly skewed; takedowns must take effect within a minute; analytics counts every click.
- **Decision:** In-process LRU (30 s TTL) in each redirect instance, then a regional Redis (1 h TTL), with request coalescing and negative caching. The CDN passes redirects through uncached.
- **Alternatives:** Caching redirects at the CDN for a short TTL would remove most origin load, but takedowns would need a CDN purge and clicks would have to be counted from CDN logs. Redis alone lets one viral link concentrate on a single Redis node; the in-process tier absorbs that.
- **Consequences:** Positive: every click reaches the service; takedown is a cache delete. Negative: origin carries all redirect traffic, which at about 12,000/s per region is small.
- **Trade-off:** Some origin load is accepted for control. Edge caching stays available as an emergency lever against a flood on a single link.

### ADR-005: Return 302, not 301

- **Status:** Proposed
- **Context:** Browsers cache a 301 indefinitely, so a 301 cannot later be edited, expired, blocked or counted.
- **Decision:** `302 Found` with `Cache-Control: no-store`.
- **Alternatives:** 301 cuts repeat traffic, but makes F3, F4 and F5 impossible for anyone who clicked before. 307 behaves like 302 for `GET` and gains nothing here.
- **Consequences:** Every click reaches the service, which the capacity plan already includes.
- **Trade-off:** Repeat traffic is accepted in return for control over every link.

### ADR-006: Click analytics through an asynchronous stream into ClickHouse

- **Status:** Proposed (only if A5 holds)
- **Context:** 100M events per day must not slow or break redirects.
- **Decision:** The redirect service writes events to a local buffer flushed to a managed stream; a consumer batch-inserts into ClickHouse.
- **Alternatives:** Incrementing a counter in PostgreSQL or Redis on every click puts 5,800 writes/s on the redirect path and couples its availability to the counter store. Writing log files to object storage for batch jobs is cheaper but gives stats hours late.
- **Consequences:** Positive: the redirect path is isolated from analytics failures. Negative: a stream and a column store to run; a few events may be lost in an outage.
- **Trade-off:** Exact counts are given up for redirect availability.

### ADR-007: Redirects active in two regions; writes in one

- **Status:** Proposed
- **Context:** Short links are printed and embedded everywhere, so a regional outage breaks them all at once; users are assumed global (A6). Creation is less critical than redirection.
- **Decision:** Region A holds the PostgreSQL primary and the link API. Region B runs the redirect fleet, Redis and a cross-region replica. The edge sends each redirect to the nearest healthy region; each region is sized for all traffic.
- **Alternatives:** A single region with three AZs is cheaper and simpler, but a regional outage stops every redirect; it fits if A6 is wrong and 99.95% is acceptable. Active-active writes need a multi-region-write store (ADR-003 alternatives) and conflict rules for custom aliases.
- **Consequences:** Positive: redirects survive a region loss with no action. Negative: twice the redirect fleet and cache; a manual, rehearsed promotion of region B's replica if region A is lost, with seconds of newly created links possibly lost.
- **Trade-off:** Write availability during a regional disaster is traded for a simpler write path.

## 6. Technology recommendations

| Need             | Recommendation                                                       | Alternatives                            | Reason                                                                               |
| ---------------- | -------------------------------------------------------------------- | --------------------------------------- | ------------------------------------------------------------------------------------ |
| Service language | Go                                                                   | Java, Kotlin, Rust                      | Low latency, small memory, mature Redis and PostgreSQL clients; choose by team skill |
| Runtime          | Containers on the provider's managed Kubernetes or container service | VMs with autoscaling groups             | Rolling and canary deploys, per-deployment autoscaling                               |
| Edge             | CDN with WAF and origin failover                                     | Provider's global anycast load balancer | TLS near users, DDoS absorption, region failover without DNS TTLs                    |
| Database         | Managed PostgreSQL (ADR-003)                                         | DynamoDB, Cassandra                     | Load fits one primary; relational management data                                    |
| Cache            | Managed Redis (or Valkey)                                            | Memcached                               | Replication across AZs, TTLs, mature clients                                         |
| Event stream     | Managed Kafka or Kinesis                                             | Pub/Sub                                 | Durable buffering, partitioning by code                                              |
| Analytics store  | Managed ClickHouse                                                   | BigQuery, Druid                         | Fast aggregation over time-series events, high compression                           |
| URL safety       | Google Web Risk or Safe Browsing, plus an internal blocklist         | Commercial threat feeds                 | Phishing and malware detection at creation and on re-scan                            |
| Observability    | OpenTelemetry, Prometheus, Grafana; structured logs                  | Vendor APM                              | Vendor-neutral; SLO dashboards and alerts                                            |

The provider's own performance and failover figures (for example, managed PostgreSQL failover time) are not verified in this brief and should be checked for the chosen provider.

## 7. Security and abuse

The largest threat to a shortener is abuse, not intrusion: phishing and malware links can get the whole short domain blocklisted by browsers and mail providers, which breaks every legitimate link.

- **Creation:** authenticated API only; per-key and per-IP rate limits; target scheme limited to `http` and `https` (no `javascript:` or `data:`); safety check at creation and periodic re-scans of active links.
- **Takedown:** an operator `blocked` status, effective in all regions within 1 minute (section 4.6), with an audit log of who blocked what and why.
- **Enumeration:** random codes (ADR-002), negative caching, and rate limits on 404s per IP at the edge.
- **Transport and data:** TLS everywhere, HSTS on the short domain; encryption at rest for the database, cache and analytics store; API keys stored hashed.
- **Privacy:** no full IP addresses in click data; 90-day raw retention; deletion of an owner's data on request.
- **Admin access:** operator tools behind SSO with MFA and role-based access; no direct database access from operator laptops.

## 8. Failure modes

| Failure                              | Impact                                      | Mitigation                                                                             |
| ------------------------------------ | ------------------------------------------- | -------------------------------------------------------------------------------------- |
| One redirect instance down           | None visible                                | Load-balancer health checks; at least 2 instances per AZ                               |
| Redis node lost                      | Higher latency for a few minutes            | Replica promotion; in-process cache and coalescing; replicas sized for full read load  |
| PostgreSQL primary lost              | Creation fails for about 1–2 minutes        | Synchronous standby, automatic failover; redirects unaffected                          |
| Read replica lost                    | Fewer database reads available              | Second replica in region A; region B can serve from cache while its replica is rebuilt |
| Replica lag grows                    | Edits and takedowns propagate late          | Alert when lag passes 10 s; page at 25 s, the takedown budget                          |
| Region A lost                        | Redirects move to region B; creation stops  | Edge failover automatic; promote region B replica by rehearsed runbook, RTO 30 minutes |
| Event stream down                    | Click events dropped after the buffer fills | Redirects unaffected; dropped-event counter and alert                                  |
| Viral link (one hot code)            | Load on one cache key                       | In-process cache serves it from every instance; edge caching as an emergency lever     |
| Bad redirect-service deploy          | Failed redirects                            | Canary per region with automatic rollback on 5xx rate or p99 latency                   |
| Code collision on insert             | None visible                                | Conditional insert and retry (ADR-002)                                                 |
| Short domain blocklisted by browsers | All links show warnings or fail             | Abuse controls in section 7; monitor blocklist status of the domain; fast takedown     |

## 9. Operations

- **SLOs and alerts:** redirect success rate (non-5xx) and server-side p99 latency per region; create API success rate; Redis hit rate; replica lag; stream backlog and dropped events; safety-check timeout rate.
- **Deployment:** canary per region for the redirect service; region B before region A for redirect changes, since region A also hosts writes.
- **Rehearsals:** a regional failover drill each quarter, including promotion of region B's replica; restore of a database backup into a scratch instance each month.
- **Backups:** continuous PostgreSQL backups with point-in-time recovery, copied to the second region.
- **Cost drivers:** priced per provider, not here. The variable lines most likely to dominate are the edge's per-request fees (about 3 billion requests a month) and the analytics path; the redirect fleet, Redis and PostgreSQL at this size are modest. Price both before committing, and keep the analytics path removable (A5).
- **Team:** the design has two critical stateful services (PostgreSQL, Redis) and two analytics ones (stream, ClickHouse). Managed offerings keep the on-call load within reach of a small team.

### Scaling path

| Trigger, measured                                               | Change                                                                                         |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Redirects reach 10x (1 billion/day)                             | More redirect instances; Redis in cluster mode; more replicas                                  |
| Sustained writes above about 2,000/s, or data above about 10 TB | Move links to a key-value store (DynamoDB or Cassandra), keeping owners and keys in PostgreSQL |
| Creation must survive a region loss without action              | Multi-region-write store and alias conflict rules (ADR-007 alternative)                        |
| Users concentrate in a third continent                          | Third read region, same shape as region B                                                      |

## 10. Risks and mitigations

| Risk                                                | Likelihood | Impact | Mitigation                                                                       |
| --------------------------------------------------- | ---------- | ------ | -------------------------------------------------------------------------------- |
| Short domain blocklisted because of abuse           | Medium     | High   | Safety checks, re-scans, rate limits, takedown SLO, domain reputation monitoring |
| Regional failover fails when needed                 | Medium     | High   | Quarterly drills; runbook owned by on-call                                       |
| Load assumptions wrong (A1, A4, A8)                 | Medium     | Medium | Load test before launch; autoscaling; replicas sized for cache loss              |
| Takedown slower than 1 minute under replica lag     | Low        | Medium | Lag alerts; operator can also delete the key in each Redis directly              |
| Analytics cost grows faster than value              | Medium     | Low    | Path is isolated and removable; aggregate-only retention if needed               |
| Personal data in click logs breaches a privacy rule | Low        | High   | IP truncation at the consumer, 90-day retention, legal review before launch      |

## 11. Open questions for stakeholder review

1. Is click analytics required (A5)? If not, section 4.7 and ADR-006 go away.
2. What are the real read-to-write ratio and peak factor (A1, A2)?
3. Where are users (A6)? This decides whether the second region (ADR-007) is needed at launch.
4. Is 99.99% for redirects a contractual commitment, or an internal goal?
5. Are custom domains per customer needed? They add certificate management at the edge.
6. Which cloud provider, and is there a budget ceiling?
7. Which privacy regimes apply to click data (GDPR or others), and in which regions must data stay?

## 12. Out of scope

Link previews and QR codes; deduplicating identical long URLs per owner; user-facing dashboards beyond the stats endpoint; billing and plans; bulk import. None changes the core design; each can be added on the link API.
