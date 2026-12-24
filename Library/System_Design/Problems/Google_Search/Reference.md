# Topic {{ID}} Reference: Google Search

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Scope? | Web search: crawl the public web, index it, serve ranked results (top 10 + snippets). Autocomplete is a **stretch**. Images/ads/maps out. |
| Index size? | **~10B pages** in the index |
| Query volume? | **~100k QPS** average, ~3× at peak |
| Latency? | p50 ~200 ms, **p99 < 500 ms** end to end |
| Freshness? | News sites reflected within **minutes**; typical pages within **days to weeks** |
| Ranking depth? | Text relevance + link-based authority is enough; mention ML re-ranking as an extension |
| Languages? | English-first; mention tokenization differences as an extension |

**If the candidate asks which part to go deep on:** "Your call. Tell me which one you think is hardest and why." (Good answers: query serving for latency/fan-out, or the indexing pipeline.)

### Chaos constraints (inject in order)
1. **Politeness:** your crawler takes down a small nonprofit's website. *Looking for:* per-host queues, one connection per host, `robots.txt` + crawl-delay, adaptive rate from response times.
2. **Spider trap:** a calendar site generates infinite URLs (`/2026/10/05`, `/2026/10/06`, …). *Looking for:* URL normalization, per-host page budgets, depth limits, near-duplicate detection (SimHash).
3. **Tail latency:** the query fans out to 1,000 index shards and one shard is in a GC pause. p99 explodes. *Looking for:* replicas + hedged requests, deadlines with partial results, the observation that the probability of hitting a slow shard grows with fan-out.
4. **Breaking news:** a term that didn't exist an hour ago is now the top query. *Looking for:* a real-time / fresh index tier merged at query time; short result-cache TTL for trending queries.
5. **Bad index push:** a new index build has a bug and ranks spam first. *Looking for:* versioned immutable index segments, canary on a fraction of traffic with quality metrics, instant rollback.

### Immediate challenges (push back as soon as you hear these)
- If they try to design all of Google in depth, push them to prioritize.
- Demand the actual data structure (inverted index, posting lists), the index partitioning scheme, and failure behavior.

### Grading signals
- **Strong:** scopes deliberately; explains the **inverted index** (term → posting list of docIDs); chooses **document-partitioned** sharding and explains scatter-gather vs term partitioning; separates offline (crawl/index) from online (serve); result cache for head queries; tail latency mitigation; crawler politeness and dedupe.
- **Weak:** "store pages in a DB and run LIKE queries"; no partitioning plan for the index; ignores politeness; ranking = magic box.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **FR:** (a) crawl and refresh the public web; (b) build a searchable index; (c) answer keyword queries with the top 10 ranked results (title, URL, snippet); (d) stretch: autocomplete.
- **NFR:** p99 < 500 ms; 100k QPS avg; 99.99% availability on serving (degraded results beat no results); index freshness tiers (minutes for news, days otherwise); the crawler is polite and robust to hostile content.
- **Scoping statement:** *"These are three systems with very different profiles. Crawl and index are offline, throughput-bound batch/stream systems. Serving is online and latency-bound. I'll sketch all three, then go deep on serving, because that's where the latency and scale constraints bite. OK?"*

### 2. Estimates
- Raw pages: 10B × 100 KB = **1 PB** raw (≈200 TB compressed), stored in a distributed doc store.
- Inverted index: 10B docs × ~500 unique terms × ~8 B per posting ≈ **40 TB** (more with positions) → ~1,000 shards × ~40 GB, each fitting in RAM/SSD.
- Crawl rate: refresh 10B pages, average every ~10 days → 1B/day ≈ **~12k pages/s**, ~1.2 GB/s inbound.
- Serving: 100k QPS × fan-out to every shard → each shard replica set sees 100k QPS. At ~1k QPS per leaf replica, that's ~100 replicas per shard. (*Napkin. State it as an assumption.*)
- ⇒ **Index must be sharded and replicated; serving must be scatter-gather; the result cache matters because head queries repeat.**

### 3. API
```
GET /search?q=acme+careers&start=0&num=10&lang=en
→ { results: [{ url, title, snippet, score }], total_estimate, spell_suggestion? }

GET /complete?prefix=acm → { suggestions: ["acme", "acme careers", ...] }
```
Internal: `Leaf.Search(query_terms, k, deadline) → [(doc_id, score)]`; `DocServer.GetSnippets(doc_ids, query) → [{title, url, snippet}]`.

### 4. Data Model
| Data | Store | Shape |
| :--- | :--- | :--- |
| URL frontier | Distributed priority queues (Kafka + per-host queues) | `(url, priority, next_fetch_at)` |
| URL-seen set | Bloom filter + KV (Bigtable/HBase) | `hash(normalized_url)` |
| Raw docs | Bigtable / HBase / S3, keyed by `url_hash` | raw HTML, fetch time, content hash, SimHash |
| Link graph | Bigtable / files for batch | `doc_id → [outlink doc_ids]` |
| Forward index (intermediate) | Files (Parquet) | `doc_id → [(term, tf, positions)]` |
| **Inverted index** (serving) | Immutable segment files per shard, in RAM/SSD | `term → posting list [(doc_id, tf, positions)]`, sorted by doc_id, **delta + varint compressed** |
| Doc metadata (for snippets) | Doc servers, sharded by doc_id | title, URL, cleaned text |
| Static scores | Per-doc array in leaf memory | PageRank, quality, spam score |

### 5. High-Level Design
```
 ── OFFLINE: CRAWL ───────────────────────────────────────────────────────────────
 [Seed URLs] ─▶ [URL Frontier: priority queues → per-host politeness queues]
                    ▲                                   │
                    │ new URLs (dedup: Bloom/URL-seen)  ▼
              [Link Extractor] ◀── [Parser] ◀── [Fetchers (async, robots.txt cache, DNS cache)]
                                       │
                                       ▼ dedupe (checksum / SimHash)
                                [Raw Doc Store (Bigtable/S3)]
 ── OFFLINE: INDEX ───────────────────────────────────────────────────────────────
 [Raw Doc Store] ─▶ [Batch pipeline (Spark/MapReduce)]: tokenize → forward index → invert
                         │                    └─▶ [PageRank over link graph (iterative)]
                         ▼
                [Index Builder] ─▶ versioned shard segments ─▶ [Blob store] ─▶ push to leaves
 [Fresh docs stream] ─▶ [Real-time indexer] ─▶ small "fresh" index shards (minutes old)
 ── ONLINE: SERVE ────────────────────────────────────────────────────────────────
 User ─▶ [GeoDNS/Anycast] ─▶ [Frontend] ─▶ [Query Understanding: spell, synonyms, tokenize]
                                │
                                ├─▶ [Result Cache (Memcache), key = normalized query] ─hit─▶ return
                                ▼ miss
                          [Root Aggregator] ─scatter─▶ [Mid Aggregators] ─▶ [Leaf shards ×1000 (×replicas)]
                                │                     ◀── top-k (doc_id, score) per shard
                                ├─ merge global top-k ─▶ [ML re-ranker (optional)]
                                └─▶ [Doc Servers] fetch title/snippet for top 10 ─▶ response
```

### 6. Deep Dives

**6a. Inverted index & leaf query evaluation**
- Query "acme careers" → posting lists for `acme` and `careers` → **intersect** (both sorted by doc_id; use skip pointers) → score candidates with **BM25** (term frequency, inverse document frequency, length normalization) combined with static scores (PageRank, quality) → keep top-k with a min-heap.
- Optimization: order each shard's doc_ids by static quality so high-quality docs come first, enabling early termination (WAND / max-score pruning).

**6b. Index partitioning: by document vs by term**
| | **Document-partitioned** ✅ | Term-partitioned |
| :--- | :--- | :--- |
| Each shard holds | Full index for a subset of docs | Full posting lists for a subset of terms |
| Query | Scatter to all shards, each returns top-k, merge | Only shards owning the query terms, but must ship big posting lists to intersect |
| Load balance | Even | Hot terms → hot shards |
| Failure | Lose a shard → slightly incomplete results | Lose a shard → whole terms disappear |
| Updates | Add docs to one shard | Update many shards per doc |

**6c. Crawler (Mercator-style frontier)**
- **Front queues** by priority (PageRank, change frequency, news sites first). **Back queues**, one per host, so each host gets at most one connection at a time. A **min-heap of `next_allowed_fetch_time` per host** decides which back queue to pull from.
- Respect `robots.txt` (cached per host, refreshed daily) and crawl-delay; adapt the rate to server response time.
- **Recrawl scheduling:** estimate per-page change frequency from history; news homepages every few minutes, static pages monthly.
- **Dedupe:** URL normalization (lowercase host, strip fragments and tracking params, sort query params) + Bloom filter; exact content dupes via checksum, near-dupes via **SimHash** (Hamming distance ≤ 3).

**6d. Autocomplete (stretch)**
- Offline: aggregate query logs → top-k completions per prefix (with decay for recency) → build a **trie** (or a prefix → top-10 map) → shard by prefix → serve from memory, p99 ~10s of ms. Rebuild hourly/daily; filter offensive or PII-looking completions.

### 7. Scalability Pass
- **Result cache** for head queries (search traffic is heavily Zipfian). TTL minutes, shorter for trending.
- **Replicas per shard** scale QPS; **more shards** scale corpus size. Independent knobs. State this.
- **Multi-level aggregation** (root → mid → leaf) keeps per-node fan-in bounded (e.g., 1 root → 30 mids → ~33 leaves each).
- **Tiered index:** small fresh index (minutes) + large base index (rebuilt daily/weekly), merged at query time.
- **Crawler:** horizontally scaled fetchers partitioned by host hash (so politeness state is local to one fetcher); async I/O; DNS cache.
- **Indexing:** embarrassingly parallel MapReduce/Spark; PageRank as an iterative batch job (Pregel-style).

### 8. Reliability Pass
- **Tail latency at scale:** with 1,000 shards, if each has a 1% chance of being slow, *most* queries hit at least one slow shard (1 − 0.99¹⁰⁰⁰ ≈ 99.996%). Mitigations: **hedged requests** (send to a second replica after p95 delay), **deadlines with partial results** (return when 99% of shards have answered; quality barely changes), keep leaves memory-resident, and isolate GC.
- **Leaf failure:** replicas behind the aggregator; health checks; a lost shard means slightly incomplete results, never an error page.
- **Bad index push:** index versions are immutable. Canary a new version on 1% of traffic and compare quality metrics (click-through, abandonment), then roll forward or roll back instantly by switching the version pointer.
- **Crawler failures:** fetch timeouts, retries with backoff per host, give up and reschedule; the frontier is durable (Kafka/DB), so a fetcher crash loses nothing.
- **Datacenter loss:** full serving stacks in multiple regions; GeoDNS/Anycast routes away.

### 9. Security Pass
- **Crawler fetches hostile content:** parse in sandboxed processes with size/time limits; never execute page JS outside a hardened renderer sandbox; malware-scan.
- **Crawler SSRF:** resolve DNS and **block private/internal IP ranges** and cloud metadata endpoints (re-check after redirects; DNS rebinding).
- **SEO spam / link farms:** spam classifiers, link-graph analysis (TrustRank-style), demotion; manual-action tooling with audit.
- **Serving abuse:** rate limits and bot detection for result scraping; CAPTCHA on anomalous clients; DDoS absorption at the Anycast edge.
- **User privacy:** queries are sensitive. TLS; logs pseudonymized (IP truncation, rotating identifiers); retention limits; strict access control and audit on query-log access.
- **Safe results:** SafeSearch filtering; malware/phishing site warnings in results.

### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Index partitioning | By document | By term | Even load, graceful degradation, simple updates |
| Freshness | Fresh tier + base tier | Rebuild one index constantly | Keeps the big index immutable and efficient |
| Latency vs completeness | Partial results at deadline | Wait for all shards | p99 SLO; marginal quality loss |
| Repeated queries | Result cache | Recompute | Zipfian traffic; huge savings |

### 11. Wrap Script
> "Biggest risk is tail latency from wide fan-out, handled with replicas, hedging, and deadlines. Second is index quality regressions, handled with versioned indexes and canaries. Next: ML re-ranking (learning-to-rank on click signals), personalization, and multilingual tokenization."

### 12. Common Traps
- "Postgres full-text search" at 10B docs.
- Forgetting politeness and dedupe in the crawler.
- No plan for tail latency in scatter-gather.
- Designing everything shallowly with no deep dive.
