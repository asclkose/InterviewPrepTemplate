# Topic {{ID}} Reference: Ticket Booking (Ticketmaster)

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Features? | Search/browse events, view the seat map with availability, **select specific seats**, hold them while paying, purchase, receive a mobile ticket |
| Normal scale? | ~100k events listed; ~10M DAU browsing; a few hundred purchases/s |
| Hot on-sale? | A stadium tour on-sale: **10M users** arrive at **10:00:00** for **~50k seats** |
| Hold duration? | **10 minutes** to complete payment |
| Max tickets per order? | **8** |
| Consistency? | **Never double-sell a seat.** Seat-map availability can be slightly stale. |
| Payments? | Via a third-party processor (Stripe/Adyen) |

### Chaos constraints (inject in order)
1. **Race:** two users click the same seat within 5 ms. *Looking for:* an atomic conditional update (`UPDATE ... WHERE status='AVAILABLE'`, check rows affected), or a Redis `SET NX EX` hold with the DB as the source of truth for SOLD. Not "SELECT then UPDATE."
2. **On-sale stampede:** 10M users at 10:00:00 overwhelm the API and DB. *Looking for:* a **virtual waiting room** (queue at the edge, admit N users/sec matched to booking throughput), static/CDN-served event pages, cached seat maps.
3. **Payment vs expiry race:** a user's payment succeeds at minute 10:01 and their hold expired at 10:00, and the seats were re-held by someone else. *Looking for:* extend the hold into `PAYMENT_PENDING` when payment starts; idempotent payment; on a true conflict, auto-refund.
4. **Bots:** scalper bots grab thousands of holds and never pay, so real fans see "sold out." *Looking for:* CAPTCHA/bot detection at waiting-room entry, verified-fan tokens, limits per account/card/device, short holds.
5. **DB failover mid-sale:** the primary fails over to an async replica that was 2 s behind. *Looking for:* recognition that the last 2 s of holds/sales could be lost → synchronous replication (or a consensus store) for inventory, plus reconciliation with the payment processor.

### Immediate challenges (push back as soon as you hear these)
- "Check if available, then book" (race condition).
- A distributed lock without expiry/fencing.
- Any design where hot on-sale traffic reaches the database unthrottled.

### Grading signals
- **Strong:** separates a read-heavy browse path (cache/CDN/search) from a strongly consistent booking path; atomic conditional seat updates; holds with TTL + lazy expiry; waiting room for hot events; idempotent payments; bot mitigation; synchronous replication for inventory.
- **Weak:** check-then-act races; a global lock for the whole event; no plan for the 10M spike; holds that never expire; seat state only in Redis with no durable record.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **FR:** browse/search events; seat map with availability; hold up to 8 seats for 10 min; pay; issue tickets; release on expiry.
- **NFR:** **no double-selling** (strong consistency on inventory); fair, available on-sale under 100×+ spikes; seat map p99 < 300 ms (slightly stale OK); purchase confirmation within seconds.
- **Out:** resale marketplace, dynamic pricing (mention as extensions).

### 2. Estimates
- Hot on-sale: 10M users × ~10 requests each in the first minutes → **hundreds of thousands to a million RPS** at the edge. The DB cannot see that.
- Actual inventory writes: 50k seats sold; maybe 5× that in hold attempts → **~250k hold attempts** total over minutes. That's manageable *if* admission is controlled.
- ⇒ **The problem is admission control, not storage.** Put a waiting room in front; keep the booking DB strongly consistent and protected.

### 3. API
```
GET  /v1/events?q=&city=&date=                     → search results (Elasticsearch, CDN-cacheable)
GET  /v1/events/{id}                               → event details (CDN, static)
GET  /v1/events/{id}/seatmap                       → { sections: [...], seats: [{id, status}] } (cached ~1–2 s)
POST /v1/events/{id}/holds   Idempotency-Key       { seat_ids: [...] (≤8), waiting_room_token }
     → 201 { hold_id, expires_at }  |  409 { unavailable_seat_ids }
POST /v1/holds/{hold_id}/checkout  Idempotency-Key { payment_method_token }
     → 202 { order_id, status: PAYMENT_PENDING } → webhook/poll → CONFIRMED | FAILED
DELETE /v1/holds/{hold_id}                         → release early
GET  /v1/orders/{id}/tickets                       → signed, rotating barcodes
```

### 4. Data Model (Postgres, partitioned by `event_id`)
```sql
events  (event_id PK, venue_id, starts_at, on_sale_at, status)
seats   (event_id, seat_id, section, row, number, price_cents BIGINT,
         status TEXT CHECK (status IN ('AVAILABLE','HELD','PAYMENT_PENDING','SOLD')),
         hold_id UUID NULL, hold_expires_at TIMESTAMPTZ NULL, order_id UUID NULL, version BIGINT,
         PRIMARY KEY (event_id, seat_id))
holds   (hold_id PK, event_id, user_id, seat_ids TEXT[], expires_at, status)
orders  (order_id PK, hold_id UNIQUE, user_id, amount_cents BIGINT, payment_intent_id UNIQUE,
         status, created_at)
```

**The atomic hold (the core of the interview):**
```sql
UPDATE seats
   SET status='HELD', hold_id=:hold, hold_expires_at=now() + interval '10 minutes', version=version+1
 WHERE event_id=:e AND seat_id = ANY(:seat_ids)
   AND (status='AVAILABLE' OR (status='HELD' AND hold_expires_at < now()));
-- rows_affected == len(seat_ids) → commit; else ROLLBACK and return 409 with the conflicting seats
```
Row-level locks on just those seats; no event-wide lock. Expired holds are reclaimed **lazily** by the `WHERE` clause, and a sweeper flips them back to AVAILABLE for seat-map accuracy.

### 5. High-Level Design
```
 Users ─▶ [CDN: event pages, static seat-map assets]
   │
   ▼
 [Edge Waiting Room] ── hot events only: issues signed queue tokens; admits N users/sec
   │     (Cloudflare/Queue-it style, or a Redis sorted set of arrivals + admission worker)
   ▼ (admitted, token verified)
 [API GW: authN, rate limits per user/IP/device, bot score]
   ├─▶ [Event Svc] ─▶ [Postgres: events] + [Elasticsearch: search]
   ├─▶ [Seat Map Svc] ─▶ [Redis: seat-map snapshot per event, refreshed ~1 s] ◀─ CDC from seats table
   └─▶ [Booking Svc] ── atomic hold / checkout ──▶ [Postgres: seats, holds, orders] (sync replica)
              │ checkout
              ▼
        [Payment Svc] ─ idempotency key = order_id ─▶ [Stripe/Adyen] ─webhook─▶ confirm → seats SOLD
              │
              └─outbox─▶ [Kafka] ─▶ [Ticketing Svc (issue tickets)], [Email], [Analytics]
 [Hold Sweeper]: releases expired holds; [Reconciler]: orders vs processor vs seats
```

### 6. Deep Dives
**Hold → pay → sell state machine:** `AVAILABLE → HELD (10 min) → PAYMENT_PENDING (hold extended, e.g., +5 min, while the processor decides) → SOLD`, or back to `AVAILABLE` on expiry, cancel, or payment failure. Transitions are conditional updates guarded by `hold_id` and `status`.

**Payment race (chaos #3):** checkout atomically moves the seats to `PAYMENT_PENDING` only if they're still held by this `hold_id` and not expired; otherwise checkout is refused *before* charging. If something still slips through (e.g., a processor webhook arrives very late), the confirm step fails its conditional update → automatic refund + apology flow. Payment calls use `order_id` as the idempotency key.

**Redis holds as an alternative:** `SET seat:{event}:{seat} {hold_id} NX EX 600` is fast and auto-expires, but Redis failover can lose recent keys (double holds) and you now have two sources of truth. If you use it, use it as a **front-line filter**, with the Postgres conditional update as the final authority.

**"Best available" mode:** instead of users racing for the same seats, the server allocates the best contiguous seats in a section (one transaction per request). Far fewer conflicts on hot on-sales.

**Waiting room:** on arrival, the user gets a randomized or arrival-ordered position (randomizing within the first minute reduces the advantage of bots hammering at 9:59:59). The admission rate is tuned to what the booking tier sustains (e.g., 2k users/min per 1k seats left). Admitted users get a short-lived signed token that the Booking Svc verifies.

### 7. Scalability Pass
- **Browse path:** CDN for event pages; Elasticsearch for search; seat-map snapshots in Redis, rebuilt from CDC every ~1 s, with clients polling or receiving SSE deltas. **Slight staleness is fine because the hold is the authoritative check.**
- **Booking path:** protected by the waiting room; Postgres handles row-level contention on distinct seats easily; partition by `event_id` so one hot event doesn't touch others (a dedicated DB for mega on-sales is reasonable).
- **Spiky but predictable:** on-sale times are known in advance → **pre-scale** (pre-warm caches, scale pods, raise DB capacity) rather than relying on reactive autoscaling.

### 8. Reliability Pass
- **Inventory DB:** synchronous replication (RPO 0) because losing 2 s of sales means double-selling seats after failover; quick failover; the waiting room pauses admission during failover.
- **Payment processor slow/down:** holds sit in `PAYMENT_PENDING` with a bounded extension; retries are idempotent; if it's down for long, pause checkout admission and extend holds broadly rather than letting them expire.
- **Reconciliation:** orders ↔ processor charges ↔ seat states, continuously during on-sales. Fix orphans (charged but not sold → refund; sold but not charged → investigate).
- **Sweeper down:** lazy expiry in the hold `WHERE` clause keeps correctness; only seat-map freshness suffers.
- **Degradation:** under extreme load, disable non-essential features (recommendations, reviews) and serve static event pages.

### 9. Security Pass
- **Bots/scalpers (the main adversary):** bot scoring and CAPTCHA at waiting-room entry; verified-fan presale tokens; per-account/card/device/IP hold limits; behavior analytics (inhuman click speed); short holds; limits on simultaneous holds per user.
- **AuthN/AuthZ:** OAuth login; holds and orders are owned by `user_id` and checked on every call (no IDOR on `/holds/{id}/checkout`).
- **Payments:** card data never touches our servers (processor-hosted fields/tokens → PCI scope reduction); signed processor webhooks.
- **Ticket fraud:** rotating signed barcodes (time-based tokens, so screenshots expire), transfer audit trail, one valid barcode per seat.
- **Edge:** DDoS protection; waiting-room tokens are signed and short-lived (they can't be forged to skip the queue).

### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Inventory consistency | Postgres conditional updates, sync replica | Eventually consistent store | Never double-sell |
| Spike handling | Waiting room + pre-scaling | Autoscaling alone | Protects the consistent core; fairness |
| Seat map | Cached snapshot (~1 s stale) | Live DB reads | Read volume; holds are the real check |
| Holds | DB status + expiry (lazy) | Redis-only TTL | Single source of truth, survives failover |

### 11. Wrap Script
> "The core is an atomic conditional seat update. Everything else exists to keep the hot on-sale traffic from ever reaching it unthrottled: CDN, cached seat maps, a waiting room. Biggest risks are bots and failover data loss. Next: resale marketplace with price caps, and dynamic pricing."

### 12. Common Traps
- SELECT-then-UPDATE races.
- An event-wide lock.
- Holds without expiry.
- No admission control.
- Async replicas for inventory.
