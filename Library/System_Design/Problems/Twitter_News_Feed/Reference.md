# Topic {{ID}} Reference: Twitter / Home Timeline

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Features? | Post (280 chars + optional media), follow/unfollow, **home timeline**, user/profile timeline, like. Search **only if time permits**. No DMs/ads/trends. |
| Scale? | **200M DAU**, **100M tweets/day**, each user loads home timeline **~10×/day** |
| Followers? | Average **~200**; celebrities up to **100M+** |
| Timeline order? | Reverse-chronological for V1 (ranking = stretch) |
| Latency? | Home timeline p99 **< 200 ms** |
| Consistency? | A tweet appearing in followers' timelines within **~5 s** is fine. The author must see their own tweet immediately. |
| Media? | ~10% of tweets have images; video exists |

### Chaos constraints (inject in order)
1. **Celebrity tweet:** an account with **100M followers** tweets. Pure fan-out-on-write means 100M inserts. *Looking for:* hybrid (no fan-out for high-follower accounts; merge at read time).
2. **Redis timeline shard dies** and its timelines are gone. *Looking for:* timeline cache is a *derived* view, rebuilt from source on miss (pull from followees' user timelines); replicas; no data loss because tweets live in the durable store.
3. **Block / delete:** a user deletes a tweet (or blocks someone) and it must not keep appearing in timelines. *Looking for:* filter at read/hydration time (tombstones, block lists), lazy cleanup of caches; don't try to synchronously purge 100M timelines.
4. **Fan-out worker retried mid-batch** after a crash. *Looking for:* idempotent timeline inserts (`ZADD` of the same member is idempotent; `LPUSH` would duplicate).
5. *(Stretch)* **Search:** "find tweets containing 'outage' from the last hour." *Looking for:* Kafka → indexer → time-partitioned inverted index (Elasticsearch / Earlybird-style), not `LIKE '%outage%'`.

### Grading signals
- **Strong:** does the fan-out math (20B inserts/day); names push vs pull with tradeoffs; proposes hybrid with a follower threshold; timeline cache stores **ids**, not full tweets (hydrate on read); separates media; idempotent fan-out; runs all three passes.
- **Weak:** `SELECT * FROM tweets WHERE author IN (followees) ORDER BY time` at read time with no caching; ignores celebrities; stores full tweet copies per follower; no thought on deletes/privacy.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **FR:** post tweet (text + media), follow/unfollow, home timeline (reverse-chron, paginated), user timeline, like.
- **NFR:** timeline p99 < 200 ms; high availability over strict consistency (AP); fan-out visible within ~5 s; read-your-own-writes for the author; durable tweets.
- **Out:** DMs, ads, trends, ranking (mention as extension).

### 2. Estimates
- Tweets: 100M/day → **~1.2k/s** avg, ~5k/s peak (events spike much higher).
- Timeline reads: 200M × 10 = 2B/day → **~23k/s** avg, **~100k/s** peak. **~20:1 read-heavy.**
- Fan-out inserts: 100M × 200 = **20B/day ≈ 230k/s** avg.
- Tweet storage: 100M × ~1 KB (with metadata) = **100 GB/day** ≈ 36 TB/yr. Media: 10M images × ~500 KB = 5 TB/day → S3 + CDN.
- Timeline cache: 200M active users × 800 tweet ids × 8 B ≈ **1.3 TB** of RAM → a Redis cluster of tens of nodes. Feasible.
- ⇒ **Precompute timelines (fan-out on write) for normal users; cache ids; media via CDN; special-case celebrities.**

### 3. API
```
POST /v1/tweets               { text, media_ids?[] }           → 201 { tweet_id, created_at }
GET  /v1/timeline/home?cursor=<tweet_id>&limit=50              → { tweets: [...], next_cursor }
GET  /v1/users/{id}/tweets?cursor=&limit=                      → user timeline
POST /v1/users/{id}/follow    | DELETE /v1/users/{id}/follow
POST /v1/tweets/{id}/like
POST /v1/media (→ presigned S3 upload URL)                     → { media_id, upload_url }
```
**Cursor pagination** by `tweet_id` (Snowflake ids are time-sortable), never offset.

### 4. Data Model
| Store | Key | Contents | Why |
| :--- | :--- | :--- | :--- |
| **Tweets** (Cassandra or sharded MySQL) | `tweet_id` (Snowflake) | author_id, text, media_ids, created_at, deleted | Durable source of truth; point lookups by id |
| **User timeline** (Cassandra) | partition `author_id`, clustering `tweet_id DESC` | tweet ids by author | "Tweets by user X" query; used for pull and rebuild |
| **Social graph** (sharded MySQL/Cassandra) | `followers(user_id → follower_id)` and `following(user_id → followee_id)` | both directions stored | Fan-out needs followers; read-time merge needs following |
| **Home timeline cache** (Redis Cluster) | `timeline:{user_id}` ZSET (score = `created_at` ms, member = tweet_id), capped ~800 | ids only | O(log N) inserts, idempotent `ZADD`, range by cursor. *Detail worth saying:* ZSET scores are doubles (53-bit precision), so a 64-bit Snowflake id can't be the score without losing precision. Use the ms timestamp as the score and the id as the member. |
| **Tweet cache / User cache** (Redis / Memcached) | `tweet:{id}`, `user:{id}` | hydrated objects | Hydration via multi-get |
| **Counters** | `likes:{tweet_id}` | Redis `INCR` → periodic flush to DB | Hot write counters off the DB |
| **Media** | S3 key | bytes; transcoded variants | CDN delivery |

### 5. High-Level Design
```
 Client ─▶ [CDN: media] 
   │
   ▼
 [L7 LB / API GW: authN, rate limit]
   ├──▶ [Tweet Svc] ──write──▶ [Tweets DB] + [User Timeline]
   │         └──outbox──▶ [Kafka: tweet_created (key=author_id)]
   │                              │
   │                              ▼
   │                      [Fan-out Workers] ──read followers──▶ [Social Graph Svc]
   │                              │
   │                              └──ZADD + ZREMRANGEBYRANK (cap)──▶ [Redis: timeline:{follower}]
   │
   └──▶ [Timeline Svc] ─▶ ZREVRANGEBYSCORE timeline:{me}  ─┐
                       ─▶ merge celebrity tweets (pull)    ├─▶ hydrate via [Tweet cache]/[User cache]
                       ─▶ filter deleted / blocked / muted ─┘        ─▶ response
```
**Walk (post):** Tweet Svc writes the tweet + an outbox row in one transaction → relay publishes `tweet_created` → fan-out workers page through followers (e.g., 5k per page) → `ZADD` into each active follower's timeline, then cap it. The author's own timeline is updated synchronously (read-your-writes).
**Walk (read):** get ~50 ids from the ZSET → merge in recent tweets from followed celebrities → multi-get hydrate → filter → return.

### 6. Deep Dive: Fan-out Strategy
| | Fan-out on **write** (push) | Fan-out on **read** (pull) | **Hybrid** ✅ |
| :--- | :--- | :--- | :--- |
| Read cost | 1 cache read | N followee queries + merge | 1 cache read + merge of a few celebrities |
| Write cost | followers × insert | 1 write | followers × insert, **except** for celebrities |
| Celebrity problem | 100M inserts per tweet | fine | celebrities are pulled |
| Inactive users | wasted work | none | skip users inactive > 30 days; rebuild on return |

**Threshold:** accounts with > ~100k followers (tunable) are "celebrities" and don't fan out. At read time the Timeline Svc fetches the last N tweets from each followed celebrity's user timeline (heavily cached: celebrity user timelines are hot keys and replicated) and merges them by time (Snowflake ids sort by time too).

**Follow / unfollow:** follow → async backfill of the followee's recent ~50 tweets into my timeline. Unfollow → filter at read time + lazy removal.

### 7. Scalability Pass
- **Timeline reads (100k/s):** Redis cluster sharded by `user_id` (consistent hashing); each read is one ZSET range + one multi-get. Hydration caches have ~99% hit rate on recent tweets.
- **Fan-out (230k inserts/s avg):** Kafka partitioned by author_id; fan-out workers autoscale on consumer lag; batch `ZADD`s with Redis pipelining. Celebrity exclusion removes the worst spikes.
- **Tweets store:** shard by tweet_id; user-timeline partitioned by author_id (watch for huge partitions from prolific accounts → time-bucket the partition key).
- **Hot tweet reads** (viral tweet hydrated by millions): tweet cache, replicated hot keys, local in-process cache.
- **Like counters:** Redis `INCR`, periodic flush; display approximate counts.
- **Media:** presigned upload to S3 → async transcoding pipeline → CDN.

### 8. Reliability Pass
- **Tweet write path** must not depend on fan-out: write + outbox commit = success. Fan-out lag just delays visibility.
- **Redis node loss:** replicas with failover; if a timeline is lost, rebuild on the next read by pulling from followees' user timelines (slow first load, correct result). **Redis is a cache here, never the source of truth.**
- **Fan-out worker crash:** Kafka redelivers from the last committed offset; `ZADD` with member = tweet_id is idempotent, so no duplicates.
- **Social graph service down:** fan-out pauses (lag grows) and resumes; timelines serve the existing cache.
- **Degradation:** if the hydration cache is degraded, serve fewer tweets; if fan-out lags badly, temporarily switch more users to pull.
- **Multi-region:** active-active for reads; each user homed to a region for writes; cross-region replication of tweets via Kafka MirrorMaker / Cassandra multi-DC.

### 9. Security Pass
- **AuthN:** OAuth 2.0 (first-party apps use authorization code + PKCE); third-party API via OAuth tokens with scopes.
- **AuthZ / privacy:** **protected accounts** fan out only to approved followers, *and* the read path re-checks visibility (defense in depth). Block/mute lists are applied at hydration. Deleted tweets get tombstones checked at read.
- **Abuse:** rate limits on posting/following (spam, follow-bots); bot detection; async content moderation pipeline (ML classifiers + human review); media scanning (perceptual hashing for known illegal content).
- **Scraping / enumeration:** API rate limits per token and IP; no sequential user ids exposed for bulk crawling.
- **Data:** TLS everywhere; encryption at rest; PII (email/phone) in a separate, access-controlled store; audit logs on admin access ("god mode" tools are a real historical risk).
- **Media URLs:** public tweets → CDN; protected → signed, expiring URLs.

### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Timeline build | Hybrid fan-out | Pure push / pure pull | Fast reads for most; bounded write amplification for celebrities |
| Timeline cache content | Tweet ids | Full tweet copies | 1.3 TB vs 100+ TB; edits/deletes stay consistent |
| Cache structure | ZSET | List | Idempotent inserts, cursor range queries |
| Consistency | Eventual (≤5 s) + read-your-writes for the author | Strong | Availability and latency matter more |

### 11. Wrap Script
> "Biggest risk is fan-out lag during global events. Kafka absorbs it, and we can shift users to pull under load. Next: ranking (a candidate-generation + ML scoring stage on top of the same candidate set), search via a time-partitioned inverted index, and notifications."

### 12. Common Traps
- No celebrity handling.
- Offset pagination (`?page=37`) on a constantly changing feed. Use cursors.
- Synchronous fan-out in the POST request.
- Treating the Redis timeline as the source of truth.
