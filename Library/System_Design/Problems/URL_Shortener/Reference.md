# Topic {{ID}} Reference: URL Shortener

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Scale? | **500M new links/month**, read:write **100:1** |
| Retention? | Links live **5 years** by default; optional expiry set by the creator |
| Custom aliases? | **Yes** (`bit.ly/acme-careers`) |
| Accounts? | Anonymous creation allowed; business customers use **API keys** and want **click analytics** |
| Latency? | Redirect p99 **< 50 ms** server-side |
| Availability? | Redirects **99.99%** (a broken link is a broken customer campaign); creation 99.9% |
| Can a long URL get multiple short codes? | Yes (each creation can be distinct; dedupe is optional) |

### Chaos constraints (inject in order)
1. **Viral link:** one link gets **1M clicks/minute** for an hour (Super Bowl ad). *Looking for:* CDN/edge caching, in-process cache, hot-key awareness; the **301 vs 302** tradeoff (301 is cached by browsers, which kills analytics accuracy).
2. **Duplicate codes:** two app servers generate the same random code at the same moment. *Looking for:* conditional write (`attribute_not_exists`) or a unique constraint, or a collision-free generator (counter ranges).
3. **Phishing abuse:** attackers mass-create links to phishing pages, and someone enumerates sequential codes to discover private links. *Looking for:* non-sequential codes, rate limits per IP/key, async Safe Browsing / malware scanning, interstitial warning, takedown.
4. **Region outage** with DynamoDB Global Tables: two users claim the same custom alias in two regions at once. *Looking for:* LWW conflict recognition → route alias claims to a single home region (or a strongly consistent store).

### Grading signals
- **Strong:** asks scale first; concludes "read-heavy → cache + CDN"; compares ≥2 id-generation schemes with collision math; separates analytics from the redirect hot path (async); notices 301/302; runs all three passes unprompted.
- **Weak:** MD5-truncate with no collision handling; synchronous analytics write on redirect; Postgres auto-increment exposed as codes (enumerable); no abuse story.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **Functional:** create a short link (optional custom alias, optional expiry); redirect; analytics for API customers (clicks by day/country/referrer); disable a link (abuse takedown).
- **Non-functional:** redirect p99 < 50 ms, 99.99% availability on redirect; 5-year durability; codes not guessable; eventual consistency OK for analytics.
- **Out of scope:** link editing after creation, QR codes, A/B routing.

### 2. Estimates
- Writes: 500M / 2.6M s ≈ **~200/s** (peak ~1k/s).
- Reads: **~20k/s** avg, peak ~100k/s (and one viral link can be most of it).
- Storage: 6B links/yr × 5 yrs = 30B × ~500 B = **~15 TB**.
- Code space: 62⁷ ≈ **3.5 trillion**. 30B used is ~1% of the space.
- ⇒ **Read path dominates; a KV store suffices; cache aggressively.**

### 3. API
```
POST /v1/links            (API key optional)
  { "long_url": "https://...", "custom_alias": "acme-careers"?, "expires_at": "2027-01-01T00:00:00Z"? }
  → 201 { "code": "aZ3kP9q", "short_url": "https://sho.rt/aZ3kP9q" }
  409 if alias taken; 400 if URL invalid or blocked

GET /{code}               → 302 Location: long_url   (404 if unknown, 410 if expired/disabled)
GET /v1/links/{code}/stats?from=&to=   (owner only) → { clicks_by_day: [...], top_countries: [...] }
DELETE /v1/links/{code}   (owner or abuse team) → soft-disable
```

### 4. Data Model
**`links`** (DynamoDB, partition key `code`):
`code (PK) | long_url | owner_id? | created_at | expires_at? | status (ACTIVE|DISABLED) | is_custom`

Access pattern: 99.9% is `GET by code`, so this is a pure KV workload. (Add a GSI on `owner_id` for "my links.")

**Analytics:** `click_events` stream → aggregated table `clicks_daily(code, day, country, count)` in ClickHouse.

### 5. High-Level Design
```
                     ┌──────────── CDN (CloudFront) ─────────────┐
 Browser ──GET /x──▶ │ cache 302s for hot codes (short TTL)      │
                     └───────────────┬───────────────────────────┘
                                     ▼
                              [L7 ALB, multi-AZ]
                          ┌──────────┴───────────┐
                          ▼                      ▼
                  [Redirect Svc]           [Create Svc] ──▶ [ID Range Allocator]
                  in-proc LRU                   │              (counter rows in DDB)
                     │      │                   ▼
                     ▼      └─(miss)──▶ [Redis] ─(miss)─▶ [DynamoDB: links]
                     │
                     └─(async, non-blocking)─▶ [Kafka: click_events] ─▶ [Flink agg] ─▶ [ClickHouse]
```
**Walk (redirect):** CDN miss → ALB → Redirect Svc checks in-process LRU → Redis → DynamoDB → returns 302 → fires a click event to a local buffer → Kafka (fire-and-forget; never blocks the redirect).

### 6. Deep Dive: Code Generation (the core tradeoff)
| Option | How | Pros | Cons |
| :--- | :--- | :--- | :--- |
| **Hash + truncate** | base62(SHA-256(long_url + salt))[:7] | Stateless; same URL can map to same code | Collisions → check-and-retry with a new salt; dedupe semantics leak (anyone can tell a URL was shortened) |
| **Random 7 chars + conditional put** | `PutItem ... ConditionExpression attribute_not_exists(code)` | Unguessable, stateless | Retry on collision (probability ≈ used/space ≈ 1% late in life → fine) |
| **Counter + base62** | Global counter → base62 | No collisions | **Sequential = enumerable**; the counter is a bottleneck/SPOF |
| **Counter ranges + bijective scramble** | Each Create Svc instance leases 1M ids from an allocator row (atomic `ADD`); encode each id through a keyed permutation (e.g., Feistel cipher over the id space) then base62 | No per-request coordination, no collisions, **non-sequential output** | More complex; lost ranges on crash (fine) |

**Pick:** *random + conditional put* for simplicity, or *ranges + scramble* if the interviewer pushes on collisions at scale. **Custom aliases** always go through a conditional put (409 on conflict), and reserved words (`admin`, `api`, `login`) are blocklisted.

**301 vs 302:** 301 (permanent) lets browsers cache it forever, which is cheaper but means clicks never hit us again (analytics breaks, disabling a link can't take effect for cached users). **302** keeps control and analytics accurate. ⇒ **302** + CDN cache with a short TTL (e.g., 60s) for hot codes.

### 7. Scalability Pass
- **Read path:** the CDN absorbs viral links; the in-process LRU (~100 MB per pod) catches the hot set; a Redis cluster holds the warm set; DynamoDB handles misses. With a random partition key there are no hot partitions in DDB. The hot *item* is handled by the cache layers in front of it.
- **Write path:** ~1k/s peak is trivial. The range allocator is touched once per 1M creations.
- **Analytics:** the Kafka partition key is `code`, so a viral link creates a hot partition. Use `code + random(0..9)` salting, or pre-aggregate in the redirect service (count locally, flush every 5s).

### 8. Reliability Pass
- **Redirect Svc** is stateless and multi-AZ. **Redis down:** fall through to DDB (capacity-plan DDB for that, or the in-process LRU keeps us alive). **DDB regional outage:** Global Tables replica in a second region; redirects are read-only, so multi-region **reads** are safe.
- **Writes multi-region:** codes are random so collisions across regions are negligible, but **custom aliases are not**. LWW would silently give the alias to the last writer. ⇒ Route custom-alias creation to a single home region (strongly consistent conditional put).
- **Kafka down:** the redirect must not fail. Buffer in memory and drop on overflow (analytics is best-effort; state it).
- **Expiry:** check `expires_at` on read (DDB TTL deletion is lazy).
- **Deploys:** canary the Redirect Svc; it's the 99.99% path.

### 9. Security Pass
- **Abuse is the main threat.** Rate limit creation per IP and API key (token bucket in Redis); scan long URLs against Google Safe Browsing / internal lists **asynchronously** and disable on hit; interstitial "you're leaving to X" page for flagged domains; report + takedown flow; block shortening our own domain (redirect loops).
- **Enumeration:** non-sequential codes. If "private" links exist, they need ≥ 10 chars of randomness or an auth check (7 chars is guessable at scale).
- **Open redirect** concerns are inherent to the product. Mitigate with scanning and interstitials.
- **API keys:** stored hashed, scoped; stats endpoints check `owner_id == caller` (**no IDOR** on `/stats`).
- **Edge:** TLS, WAF, DDoS via the CDN.
- **Privacy:** click events contain IP/UA, so truncate IPs, set a retention TTL, and keep them out of app logs.

### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Store | DynamoDB | Postgres | Pure KV access, effortless scale, multi-region reads |
| Redirect | 302 + short CDN TTL | 301 | Analytics accuracy and takedown ability |
| Codes | Random / scrambled ranges | Sequential counter | Unguessable |
| Analytics | Async Kafka → ClickHouse | Sync DB increment | Never slow or fail the redirect for analytics |

### 11. Wrap Script
> "Biggest risk: abuse. A shortener is a phishing tool if unmanaged, so scanning and takedown are first-class. Second: hot keys on viral links, handled by CDN + in-process cache. Next I'd build per-customer custom domains and link-level access control."

### 12. Common Traps
- MD5-truncate with no collision handling.
- `UPDATE links SET clicks = clicks + 1` on every redirect (a hot-row write on the read path).
- Exposing auto-increment ids.
- Forgetting custom-alias conflicts under multi-region LWW.
