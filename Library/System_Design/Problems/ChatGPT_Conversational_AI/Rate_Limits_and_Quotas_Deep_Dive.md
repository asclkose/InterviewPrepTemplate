# Topic {{ID}}.1: Rate Limits & Quotas in the ChatGPT Design (Deep Dive)

> **Example of a spawned deep dive:** it came out of a mock review question, *"Explain in more detail how the rate limits are implemented."*
> **Starts from a typical mock answer** (`{{ID}}_{{NAME}}.md`): quota counted in **tokens**, per **tier**, **check before / deduct actual after** with an atomic `DECRBY`, **one overage allowed**, **retries not charged**, plus **lazy refill** and **fail open** from the debrief. This file explains the full mechanism and fixes one hole in the "check before, deduct after" version.

---

## 1. The Bottom Line

"Rate limiting" in this design is **three separate checks**, each protecting something different. Keep them apart; interviewers notice when candidates blur them.

| Layer | Protects | Unit | Window | Where | Decision |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Edge rate limit** | Our servers from abuse and floods | **Requests** per second | Seconds | API Gateway | 429 + `Retry-After` |
| **2. Per-user quota** | Fairness and cost: each user's share of the product | **Token cost units** | Hours (e.g. 3 h) or a month | Chat Orchestrator → Redis | 429 "limit reached, resets at …" (or downgrade to the small model) |
| **3. Admission control** | The fixed GPU fleet and the TTFT SLO, globally | **Estimated GPU work** vs deadline | Right now | Inference Gateway | Enqueue / downgrade Free / 429 "at capacity" |

**The sentence to say:** *"Three layers: a cheap request-rate limit at the edge against abuse; a per-user token quota with lazy-refill token buckets in Redis, using reserve-then-settle because output length isn't known up front; and admission control in the inference gateway, which is global and protects the GPU fleet. A user can have quota left and still be turned away when the fleet is full, and the reverse."*

---

## 2. Layer 1: Edge Rate Limit (API Gateway)

- **Job:** stop floods, scripts, and credential-stuffing *before* they cost anything. It's cheap and dumb on purpose.
- **Key:** the **authenticated identity** (user ID, API key, org) from the token, never a header the client sets. Per **IP** only for unauthenticated routes (login, signup).
- **Limit (assumption):** ~10 requests/s per user, burst 20; API keys get documented **RPM** (requests/min) limits per tier.
- **Algorithm:** token bucket. A local in-process bucket on each gateway node handles most traffic; a shared Redis bucket is needed only where the limit must be exact across nodes.
- **Response:** `429 Too Many Requests` + `Retry-After`.
- **Failure:** fail **open** (a limiter outage must not take chat down), falling back to per-node local limits.
- **Why requests are the wrong unit for anything else:** a 10-token "thanks!" and a 100k-token pasted document are both "1 request." That's why Layer 2 exists.

---

## 3. Layer 2: Per-User Token Quota (the core)

### 3.1 What's counted: cost units, not raw tokens
Tokens aren't equally expensive (your own mock insight):
- **Input (prefill)** is processed in parallel and benefits from prompt caching: cheaper per token.
- **Output (decode)** is generated one token at a time and limited by memory bandwidth: more expensive per token.
- **Model size** multiplies everything.

So charge **cost units**, for example:
```
units = model_weight × (input_tokens + 4 × output_tokens)      # weights are assumptions; tune from GPU cost data
model_weight: small = 1, large = 5
```

### 3.2 Tiers live in config, not code
```
tier_limits (Postgres, cached in every orchestrator, hot-reloaded)
  tier   | capacity (units) | refill window | max_concurrent_streams | max_output_tokens | models
  free   |  40,000          | 3 h           | 1                      | 1,000             | small (large if capacity)
  paid   | 400,000          | 3 h           | 5                      | 4,000             | small, large
```
Refill **rate** = capacity ÷ window. Free: 40,000 ÷ 10,800 s ≈ **3.7 units/s**.

### 3.3 Algorithm: token bucket with lazy refill
**Token bucket:** each user has a bucket with a **capacity** and a **refill rate**. A request needs enough tokens in the bucket; capacity sets the allowed burst.

**Lazy refill (the fix from your debrief):** there is **no timer** topping up 50M buckets. Each bucket stores two numbers, `tokens` and `ts` (when it was last updated). On every check:
```
tokens = min(capacity, tokens + rate × (now − ts))
```
That's the refill, computed only when the user actually shows up.

**Two tricks that make it cheap:**
- **A missing key means a full bucket.** New or idle users have no Redis key at all.
- **Expire the key when it would be full again:** `PEXPIRE key (capacity − tokens) ÷ rate`. Redis memory then holds only users who've used quota recently.

**Alternatives (name them, then commit):**
| Algorithm | Behavior | Why not here |
| :--- | :--- | :--- |
| Fixed window ("40k per 3 h, resets at 3:00") | Simple counter + TTL | A user can burn 40k at 2:59 and 40k again at 3:00: a 2× burst at the boundary |
| Sliding-window log | Exact | Stores every event: memory grows with usage |
| Sliding-window counter | Weighted blend of two windows, O(1) | Fine too; slightly less intuitive "resets in…" messaging |
| **Token bucket (lazy)** ✅ | Smooth refill, bounded burst, 2 fields per user | — |
| GCRA | Same behavior as a token bucket with one stored timestamp | Equivalent; mention if asked |

### 3.4 The hole in "check before, deduct after," and the fix: reserve, then settle
**A common mock answer:** check the quota is positive → run the turn → `DECRBY` the actual tokens when it finishes.

**The problem: concurrency.** The deduct happens *seconds later*, after streaming ends. A user with 4,000 units left opens **20 tabs** and sends at once. All 20 checks see "4,000 > 0" before any deduct lands, so all 20 run. At ~5,200 units each that's **104,000 units: 26× over the limit.** On the API, a script does this on purpose.

**Fix: reserve an estimate up front, settle the difference at the end.**
1. **Estimate:** input tokens are known exactly (the context builder already counted them). Output is unknown, so estimate it: the user's recent average, or a tier default (e.g. 500), capped by `max_output_tokens`.
2. **Reserve (atomic):** refill lazily, check, subtract the estimate, record a reservation keyed by the message ID.
3. **Run** the turn.
4. **Settle (atomic):** on completion, charge or refund the difference between actual and reserved. On a failure before any output, **refund the whole reservation** (your "retries aren't charged" rule).

Plus a **concurrency cap** per tier (Free: 1 active stream, Paid: 5), tracked with a small counter that's incremented at reserve and decremented at settle.

**Worked example (Free user, small model, weight 1):**
| Step | Math | Bucket |
| :--- | :--- | :--- |
| Start | — | 40,000 |
| Reserve | input 2,000 + 4 × estimated 500 = **4,000** | 36,000 |
| Turn finishes with 800 output tokens | actual = 2,000 + 4 × 800 = **5,200** | — |
| Settle | 4,000 reserved − 5,200 actual = **−1,200** more | **34,800** |
| Same 20-tab attack with 4,000 left | first reserve takes 4,000 → 0; the other 19 are rejected (and the concurrency cap rejects them anyway) | 0 |

**"One overage allowed" still works:** the policy can let a reservation go through whenever the bucket is **above zero**, and let settle push it negative. The next request then waits for the refill. With reservations and the concurrency cap, the overage is bounded to one turn instead of unbounded.

### 3.5 Making it atomic: a Redis Lua script
Redis runs each Lua script **atomically** (single-threaded command execution), so refill + check + reserve can't interleave with another request. That's the same check-then-act race from your 1.5 rate-limiter mock, solved at the data store.

```lua
-- reserve.lua   KEYS[1] = quota:{u123}   KEYS[2] = res:{u123}:msg_456   (same {hash tag} → same Cluster slot)
-- ARGV: capacity, rate_per_ms, cost
local cap, rate, cost = tonumber(ARGV[1]), tonumber(ARGV[2]), tonumber(ARGV[3])
if redis.call('EXISTS', KEYS[2]) == 1 then return {1, -1} end         -- retry of the same message: already reserved
local t = redis.call('TIME'); local now = t[1] * 1000 + math.floor(t[2] / 1000)  -- one clock for all servers
local b = redis.call('HMGET', KEYS[1], 'tokens', 'ts')
local tokens = tonumber(b[1]) or cap                                   -- missing key = full bucket
local ts = tonumber(b[2]) or now
tokens = math.min(cap, tokens + (now - ts) * rate)                     -- lazy refill
if tokens <= 0 then                                                    -- policy: allow while > 0 ("one overage")
  return {0, math.ceil(-tokens / rate) + 1}                            -- rejected; ms until positive again → Retry-After
end
tokens = tokens - cost
redis.call('HSET', KEYS[1], 'tokens', tokens, 'ts', now)
redis.call('PEXPIRE', KEYS[1], math.max(1, math.ceil((cap - tokens) / rate)))  -- disappears once full again
redis.call('SET', KEYS[2], cost, 'PX', 600000)                          -- reservation record, 10-min TTL
return {1, tokens}
```
```lua
-- settle.lua   KEYS[1] = quota:{u123}   KEYS[2] = res:{u123}:msg_456   ARGV: actual_cost
local reserved = tonumber(redis.call('GET', KEYS[2]))
if not reserved then return 0 end                                      -- already settled: idempotent
redis.call('HINCRBYFLOAT', KEYS[1], 'tokens', reserved - tonumber(ARGV[1]))  -- refund (+) or extra charge (−)
redis.call('DEL', KEYS[2])
return 1
```
Details worth saying out loud:
- **Hash tags** (`{u123}`) put the user's keys in the same Redis Cluster slot; multi-key scripts require it.
- **`redis.call('TIME')`** gives one clock, so orchestrators with skewed clocks can't over-refill.
- **Idempotency:** the reservation is keyed by the turn's message ID (from the client's `Idempotency-Key`), so a client retry doesn't reserve twice, and a duplicate settle is a no-op.
- **Cost of each check:** one Redis round trip, ~0.5–1 ms. It's not "nanoseconds" (a common mock mistake).

### 3.6 Sizing it
```
Peak turns:  ~90k/s × 2 scripts (reserve + settle) ≈ 180k Redis ops/s
Redis node:  ~100k+ simple ops/s → a few shards; plan 6+ primaries with replicas for headroom
Memory:      active users only (keys expire when full): ~10M × ~150 B ≈ 1.5 GB
⇒ A small Redis Cluster sharded by user (hash slots). No hot key, because every key is per user.
```

### 3.7 Redis isn't the bill
- Redis can lose ~1 s of writes on failover (async replication; AOF `fsync` every second). That's acceptable for **enforcement**, not for **billing**.
- Each settle also emits a **usage event** (user, message ID, model, input/output tokens, units) to Kafka → a **usage ledger** (Postgres or ClickHouse), deduped on message ID. Billing, monthly caps, and the "you've used X this month" page read from the ledger.
- A periodic job compares the ledger to Redis; drift is expected to be small and is never billed from Redis.

### 3.8 Failure modes
| Failure | Behavior |
| :--- | :--- |
| Redis down or slow (> ~5 ms timeout) | **Fail open** with a conservative per-orchestrator local bucket (tier limit ÷ number of nodes). Chat stays up; the quota is approximate for a few minutes. |
| Orchestrator crashes mid-stream (no settle) | The reservation key expires after 10 min; the user stays charged the estimate. The usage pipeline (or a reconciliation job) refunds or corrects it. |
| GPU node dies before any output | Settle with actual = 0 → full refund. A retry with the same message ID reserves again cleanly. |
| Admission control rejects after the reserve | Refund the reservation immediately (Layer 3 runs after Layer 2). |
| Multi-region | Users are homed to one region, so their bucket lives in that region's Redis. A request landing in another region forwards the quota call home, or uses a small per-region slice of the budget. |

### 3.8b Durability: "Redis is fast, but is it durable enough?" (a common follow-up)
**Answer first:** for quota *enforcement*, Redis's durability is good enough, because losing it fails in the cheap direction (users briefly get a little extra quota) and the durable record lives elsewhere (the usage ledger). Durability matters for the **bill**, not for the **bucket**.

**Ask "what's lost, and what does it cost?"**
| What's lost | How | Effect | Acceptable? |
| :--- | :--- | :--- | :--- |
| Last ~1 s of reserve/settle writes | Async replication or AOF `everysec` on failover | A few users' recent deductions vanish → they get one or two turns of free quota | ✅ bounded, rare |
| A whole shard | Primary and replicas gone | Those users' keys are missing → "missing key = full bucket" → they get a fresh bucket | ✅ for the app (fail open); ⚠️ for hard paid caps → see the rebuild below |
| The usage ledger | — | Can't bill | ❌ must be durable: Kafka (replicated, acks=all) → Postgres/ClickHouse |

**Contrast with 2.10 payments:** a lost ledger write there means money is created or lost, so it needs Postgres with a synchronous replica (RPO 0). Here a lost write means someone got ~5k extra tokens once. **Match durability to the cost of being wrong.**

**Ways to make Redis more durable (and what each costs):**
| Option | Loss window | Cost |
| :--- | :--- | :--- |
| Replicas + AOF `appendfsync everysec` (default choice) ✅ | ≤ ~1 s on failover | Almost free |
| AOF `appendfsync always` | ~0 on a single node | Every write waits for disk; throughput drops a lot |
| `WAIT 1 5` after the script (wait for 1 replica, 5 ms max) | Smaller, still not guaranteed | Adds latency to every check |
| A durable in-memory store (e.g. AWS MemoryDB: Redis API + multi-AZ transaction log) | ~0 | Higher write latency (low ms) and cost |
| DynamoDB atomic counters / conditional updates | ~0 (durable, multi-AZ) | ~5–10 ms per call, and paying for ~180k writes/s; overkill for this |

**Rebuild instead of protect:** if a shard is lost, the bucket can be recomputed from the ledger: usage in the last window per user → `tokens = capacity − units_used_in_window` (approximately; refill makes it slightly generous). Do it lazily on a key miss for paid API customers with hard caps; app users just get a fresh bucket.

**Hard monthly caps or prepaid credits** (e.g. an API org's $500 limit) are money, so they're checked against the **ledger**: a cached per-org monthly total, refreshed every few seconds, with a small allowed overshoot. That's not Redis-only.

**Say it like this:** *"Redis holds enforcement state, not the record. I run it with replicas and AOF every second, so a failover can lose about a second of deductions: a few users get a turn for free. Every settle also writes a usage event to Kafka and a durable ledger, which is what billing and hard caps read. If I needed zero loss I'd use something like MemoryDB, but paying latency on every chat request to protect a few free tokens is the wrong trade."*

### 3.9 What the user sees
- **App:** "You've reached the Free limit. It resets around 3:40 PM," computed from the bucket: `(cost − tokens) ÷ rate`. Or "switching you to the smaller model": a downgrade instead of a hard stop is a product choice. State it.
- **API:** `429` with `Retry-After`, plus headers like `x-ratelimit-remaining-tokens` and `x-ratelimit-reset-tokens`, and separate **RPM** (requests/min, Layer 1) and **TPM** (tokens/min, Layer 2) limits per key and per org.

---

## 4. Layer 3: Admission Control (the GPU fleet)

This is **not per user**. It answers: *"Can the fleet serve this request within its deadline right now?"*
- The inference gateway estimates **wait = work queued ahead ÷ how fast the cell drains** (prefill cost grows with *uncached* input tokens).
- **Fits the deadline** (e.g. TTFT 1 s) → enqueue in the per-model priority queue (Paid ahead of Free, earliest deadline first).
- **Doesn't fit:** Free → **downgrade to the small model**; still doesn't fit → **429 "at capacity" + `Retry-After`**. Paid is downgraded or rejected last.
- Reject **at the door**, before spending GPU time. A request that would wait 20 s is useless; the user is gone.

**Why it's separate from quota:**
| Situation | Quota (Layer 2) | Admission (Layer 3) | Result |
| :--- | :--- | :--- | :--- |
| 9 AM spike, user has quota | ✅ | ❌ fleet full | "At capacity, try again shortly" or a downgrade |
| 3 AM, fleet idle, user out of quota | ❌ | ✅ | "Limit reached, resets at …" |
| Normal | ✅ | ✅ | Served |

**Order of checks:** edge rate limit → quota reserve → admission. If admission rejects, refund the reservation.

---

## 5. Where It Sits in the Diagram
```
Client ─▶ [API Gateway]  ── Layer 1: requests/s per user/key/IP (local buckets; Redis where exact)
             │
             ▼
        [Chat Orchestrator] ── Layer 2: count input tokens → reserve.lua ──▶ [Redis Cluster: quota:{user}]
             │                    on done/fail: settle.lua + usage event ──▶ [Kafka] ─▶ [Usage ledger: billing]
             ▼
        [Inference Gateway] ── Layer 3: admission (deadline, priority, downgrade, 429)
             │
             ▼
        [GPU fleet]
```

---

## 6. Interview Lines (memorize 3)
1. "Three layers: request-rate limits at the edge, token quotas per user, and admission control for the fleet. They protect different things and fail differently."
2. "Quota is in cost units, not requests: output tokens weigh more than input, and the large model weighs more than the small one."
3. "Lazy-refill token buckets in Redis: two fields per user, refill computed on read, keys expire when full, so there are no timer writes for 50M users."
4. "Reserve an estimate before streaming and settle the actual after, in atomic Lua scripts keyed by message ID. Check-then-deduct-later lets 20 parallel tabs blow through the limit."
5. "Redis enforces, the usage ledger bills. If Redis is down we fail open with local limits."

---

## 7. Quiz (answer inline; the agent grades in this document)
1. A Free user has 1,000 units left. They send a turn with 3,000 input tokens on the small model and an estimated 500 output tokens. Under the "allow while > 0" policy, is it reserved? What's the bucket after reserve, and after settle if the actual output was 200 tokens?
   *Your answer:*

2. Why does a missing Redis key mean a *full* bucket rather than an empty one? What would break if it meant empty?
   *Your answer:*

3. Your Redis primary fails over and loses the last second of writes. What goes wrong for users, and why is that acceptable here but not for the payments ledger in 2.10?
   *Your answer:*

4. At 9 AM a Paid user with plenty of quota gets "at capacity." Which layer said no, and name two things that layer could do before rejecting a Paid user.
   *Your answer:*

5. An API customer runs 50 parallel requests on one key. Which two limits stop them, and in which layer does each live?
   *Your answer:*
