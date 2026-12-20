# URL shortener for 100 million redirects a day

**Proposed architecture** · 19 December 2026

Run one stateless application across three availability zones in one region. Managed PostgreSQL owns the link directory. Each instance caches popular links in memory. **Size the database for a cold cache** so the service can handle a restart or a day of mostly unique visits.

## Demand and service targets

The daily redirect count is the stated requirement. The peak multiplier, creation rate, record size and service targets below are planning assumptions to validate before launch.

| Workload       | Calculation                                                                                     | Design implication                                                                                                   |
| -------------- | ----------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Redirects      | 100,000,000 ÷ 86,400 ≈ 1,157/s on average. A 10× peak gives 11,574/s.                           | Round up to 12,000/s. Keep at least 6,000/s of tested application capacity per zone so two zones can carry the peak. |
| Database reads | At peak, 90% cache hits leave 1,200 lookups/s. With zero hits, all 12,000/s reach storage.      | Benchmark both cases against a full-size index. Reserve separate connections for writes.                             |
| New links      | One creation per 1,000 redirects gives 100,000/day, or 1.16/s on average and about 12/s at 10×. | Keep writes on one primary. Collect usage metrics outside the redirect path.                                         |
| Storage        | 100,000 × 365 × 1,000 bytes per record ≈ 36.5 GB/year.                                          | Budget separately for indexes, replicas, backups and retained history.                                               |

Target **99.95% correct redirects per month** for valid, active links and **p99 under 100 ms** from load balancer receipt to response headers. The client makes the onward request, so destination latency falls outside this budget.

## Request paths

```mermaid
flowchart LR
    Reader -->|GET or HEAD| LB[HTTPS load balancer]
    Owner -->|Create or disable| LB
    subgraph Service[Stateless instances across three zones]
        Resolve[Resolve with local cache]
        Manage[Manage links]
    end
    LB --> Resolve
    LB --> Manage
    Resolve -->|Cache miss| DB[(PostgreSQL primary)]
    Manage -->|Commit| DB
    DB -->|Synchronous replication| Standby[(Standby in another zone)]
    Reader -->|Follow 302| Destination[Destination site]
```

1. **Create.** An authenticated owner sends `POST /links` with a request ID, destination and optional expiry. Accept absolute HTTP(S) URLs with a host, enforce a length limit and reject links back to the short domain. The service never fetches the destination.
2. **Allocate.** Draw eight uniformly random, case-sensitive Base62 characters. Store the code as the primary key alongside the destination, owner, request ID and timestamps for creation, expiry and revocation. Retry code collisions up to a fixed limit. Enforce uniqueness on the owner and request ID pair so a retry returns the original link. Return `201` with the short URL after both primary and standby persist the commit.
3. **Resolve.** For `GET /{code}` or `HEAD /{code}`, check the bounded local cache. On a miss, combine concurrent lookups for that code within the instance and read the primary. Cache only active mappings so an earlier miss cannot hide a new link. Return `302` with the stored `Location` for active links, `404` for unknown codes and `410` for expired or disabled links. Send `Cache-Control: no-store` on all lookup responses.
4. **Disable.** The owner or an authorized moderator can revoke a link. Keep each code bound to one destination for life. Cap cache validity at the earlier of link expiry and 30 seconds from the start of the database read. Check that deadline on every use, including slow fills. A revoked link can still redirect for up to 30 seconds after commit.

## Architecture decision records

All decisions are proposed. Review them against the measured traffic mix and the acceptable delay for takedowns.

| Decision                                       | Why it fits                                                                                                    | Alternative and trade-off                                                                                                                                    |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| ADR-01 · One regional application              | Both paths share a simple mapping. Separate request budgets protect redirects from bursts of creation traffic. | Separate services scale independently but add deployments. A second region would improve outage coverage at the cost of coordinating writes and revocations. |
| ADR-02 · PostgreSQL with a synchronous standby | Unique inserts settle races. Cross-zone durability costs an extra network round trip on infrequent writes.     | A partitioned key-value store scales point reads horizontally. Revisit it if cold reads exceed the tested capacity of a single primary.                      |
| ADR-03 · Random codes                          | The space of 62⁸ ≈ 218 trillion codes needs no central ID allocator. The database resolves collisions.         | Encoded sequences are shorter at first but expose issuance order. Treat every short URL as public.                                                           |
| ADR-04 · Local cache and temporary redirects   | Popular codes spread across instances. Short lifetimes bound stale results without an invalidation service.    | A shared cache reduces duplicate fills but adds a network hop. Permanent redirects can outlive a takedown in client caches.                                  |

## Failure handling and launch checks

- **Traffic spikes.** Limit creation per account and throttle clients making excessive requests for unknown codes. Bound database concurrency and queue time. Return `503` on saturation or lookup timeout. Scale instances on request concurrency while keeping the total connection budget fixed.
- **Database or zone loss.** Route around unhealthy instances. Isolate a failed primary before promoting its synchronized standby. Continue serving valid cache hits. Return `503` for unresolved reads and pause writes until synchronous replication recovers. A regional outage interrupts service. Keep encrypted backups off-region and rehearse restoration before launch.
- **Abuse and privacy.** Use TLS, encrypt stored mappings, screen destinations against a domain denylist and audit takedowns. Omit full URLs from logs. Export aggregate metrics asynchronously so a telemetry outage cannot stall redirects.

**Capacity test.** Seed 36.5 million mappings. Drive 12,000 redirects/s alongside 12 creates/s with a 90% hit rate, all distinct codes, then one viral link. Repeat with one application zone offline. Require the latency and correctness targets in each run, with zero wrong destinations. Track cache hits, connection waits, database I/O and cost per million redirects. Use the results to size the fleet. Monitor the monthly target separately in production.

**Recovery test.** Force a primary failover and verify that all acknowledged links survive. Revoke a hot link during a cache fill and verify every instance stops redirecting within 30 seconds.
