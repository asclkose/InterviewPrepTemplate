# Topic {{ID}} Reference: Chat System

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Features? | 1:1 and group chat (groups up to **500** members), sent/delivered/read receipts, online presence / last seen, offline delivery with push notifications, multi-device sync, media (images/video) |
| Scale? | **100M DAU**, ~**50 messages/user/day** |
| Message size? | Text averages ~100 B; with metadata ~300 B |
| History? | Stored server-side and synced to new devices (like Slack/Telegram). Bring up E2EE as a discussion point. |
| Latency? | p99 **< 200 ms** end to end when both users are online |
| Ordering? | All participants must see the **same order** within a conversation |
| Encryption? | Let the candidate propose; push on E2EE tradeoffs |

### Chaos constraints (inject in order)
1. **Find the socket:** user A's WebSocket is on gateway node 17; user B's is on node 342. How does the message get from 17 to 342? *Looking for:* a session registry (`user → gateway`) in Redis + internal routing (RPC or per-gateway pub/sub channel); multi-device fan-out.
2. **Lost ack:** the server persists a message, but the sender's connection drops before the ack arrives. The client resends. *Looking for:* client-generated `client_msg_id` → dedupe (idempotent send).
3. **Gateway node dies** with 200k connected clients; all reconnect at once. *Looking for:* jittered exponential reconnect backoff, admission control, sync-on-reconnect from a per-conversation cursor (no message loss because persistence happened before the ack).
4. **Ordering:** two members send at the "same time" and their phones' clocks differ by 3 seconds. *Looking for:* a server-assigned per-conversation sequence number (single writer per conversation via partitioning), not client timestamps.
5. **E2EE request:** "Legal wants end-to-end encryption. What breaks?" *Looking for:* the server can't search, moderate, or preview content; multi-device key management; group sender keys; backups.

### Immediate challenges (push back as soon as you hear these)
- "Order by timestamp": whose clock?
- "Just use WebSockets": how do other servers find the socket?
- Any claim that a message is delivered without an ack scheme.

### Grading signals
- **Strong:** WebSocket gateway tier + session registry; persist-then-ack; per-conversation sequence numbers; Cassandra-style message store partitioned by conversation; per-user inbox/cursor for offline sync; push notifications for offline users; presence via heartbeats + TTL with lazy fan-out; idempotent sends; E2EE tradeoffs.
- **Weak:** HTTP polling every second; one central server holding all sockets; ordering by client timestamp; no offline story; presence broadcast to all contacts on every heartbeat.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **FR:** 1:1 + group (≤500) messaging; receipts; presence/last-seen; offline delivery + push; multi-device history sync; media.
- **NFR:** p99 < 200 ms online delivery; no message loss once acked; consistent per-conversation order; 99.99% availability; durable history.
- **Out:** voice/video calls, stories, bots.

### 2. Estimates
- Messages: 100M × 50 = **5B/day** → ~58k/s avg, **~150–200k/s peak**.
- Storage: 5B × 300 B = **1.5 TB/day** → ~550 TB/yr (×3 replication). Media goes to S3 separately.
- Connections: assume ~30% of DAU connected concurrently at peak → **~30M WebSockets**; at ~100k per gateway node → **~300 gateway nodes**.
- ⇒ **Write-heavy, partitionable store (Cassandra); a large stateful gateway tier; routing between gateways is the core problem.**

### 3. API
**Persistent WebSocket frames (JSON or protobuf):**
```
→ send     { client_msg_id, conversation_id, body | media_id, sent_at_client }
← ack      { client_msg_id, message_id, seq, server_ts }          (persisted: ✓ "sent")
← message  { conversation_id, message_id, seq, sender_id, body, server_ts }
→ receipt  { conversation_id, up_to_seq, type: DELIVERED|READ }
← receipt  { conversation_id, user_id, up_to_seq, type }
→ heartbeat {}       ← presence { user_id, status, last_seen }
```
**REST:** `GET /v1/conversations?since_cursor=` (inbox sync), `GET /v1/conversations/{id}/messages?before_seq=&limit=` (history), `POST /v1/media` (→ presigned upload URL), `POST /v1/conversations` (create group).

### 4. Data Model
| Table / store | Key | Columns | Notes |
| :--- | :--- | :--- | :--- |
| **messages** (Cassandra) | partition `(conversation_id, bucket)`, clustering `seq DESC` | message_id, sender_id, body/ciphertext, media_id, server_ts, client_msg_id | `bucket` (e.g., month) prevents unbounded partitions for long-lived chats |
| **conversations** | `conversation_id` | type, member list (≤500), last_seq, created_at | members also cached in Redis |
| **user_inbox** (Cassandra) | partition `user_id`, clustering `conversation_id` | last_read_seq, last_delivered_seq, unread_count, last_message_preview | Drives the chat list + offline sync |
| **dedupe** | `(sender_id, client_msg_id)` | message_id | TTL ~24 h in Redis, or an LWT/conditional insert |
| **session registry** (Redis) | `sessions:{user_id}` | set of `{device_id → gateway_id, conn_id}` | TTL refreshed by heartbeats |
| **presence** (Redis) | `presence:{user_id}` | status, last_seen | TTL ~60 s |
| **device keys** (E2EE) | `user_id, device_id` | identity key, signed prekey, one-time prekeys | Public keys only |

### 5. High-Level Design
```
 Client ══WebSocket══▶ [L4 NLB] ══▶ [Gateway nodes ×300] ──register──▶ [Redis: session registry, presence]
                                        │  ▲
                              send      │  │ deliver (gateway-to-gateway via internal RPC or
                                        ▼  │  Redis pub/sub channel "gw:{id}")
                                 [Chat Svc (stateless)]
                                   1. dedupe client_msg_id
                                   2. seq = next seq for conversation (single writer per conversation:
                                      route by hash(conversation_id) → owner partition / Kafka partition)
                                   3. persist to [Cassandra: messages] + update [user_inbox]
                                   4. ack sender
                                   5. fan-out: for each member device → session registry lookup
                                        ├─ online  → push frame to that gateway
                                        └─ offline → [Kafka: notifications] → [Push Svc] → APNs / FCM
 [Media]: client → presigned PUT → [S3] → [thumbnail/transcode workers] → [CDN]; the message carries media_id
```
**Walk:** A sends → gateway 17 → Chat Svc dedupes, assigns `seq=1042`, writes Cassandra (QUORUM), updates inboxes, acks A ("✓ sent") → looks up B's sessions → gateway 342 pushes to B's phone and laptop → B's client sends a `DELIVERED` receipt up to seq 1042 → routed back to A ("✓✓"). If B is offline, a push notification goes out; when B reconnects, the client calls inbox sync with its cursors and pulls `seq > last_delivered_seq`.

### 6. Deep Dives
**Ordering:** per-conversation monotonically increasing `seq` assigned by a single logical writer per conversation (partition the Chat Svc work by `conversation_id`, e.g., Kafka partition key or a consistent-hash owner). Clients render by `seq`, and gaps trigger a fetch. Global ordering across conversations isn't needed.

**Delivery guarantee:** at-least-once to devices (resend until a receipt arrives) + dedupe by `message_id` on the client = effectively once. The sender's retry is deduped by `client_msg_id`.

**Groups:** fan-out on write for ≤500 members (500 lookups/pushes per message is fine). For huge Slack-style channels (10k+), switch to **fan-out on read**: members pull the channel log, and the server pushes only a lightweight "channel has new messages" hint to online members.

**Presence:** heartbeat every ~30 s refreshes a Redis key with a 60 s TTL; "online" = key exists. **Don't broadcast every change to every contact.** Fetch presence when a chat is opened, and subscribe only to the contacts currently on screen. Coalesce updates.

### 7. Scalability Pass
- **Gateway tier:** horizontally scaled, ~100k connections/node (epoll, small per-connection memory); L4 LB because connections are long-lived. Scale on connection count, not CPU.
- **Chat Svc:** stateless; partitioned work by conversation for seq assignment.
- **Message store:** Cassandra scales writes linearly; partition `(conversation_id, bucket)` spreads load; hot group chats are bounded by the 500-member cap.
- **Push:** Kafka buffers notification bursts; the Push Svc batches to APNs/FCM.
- **Multi-region:** users connect to the nearest region; a conversation has a **home region** that owns seq assignment; cross-region delivery via replicated queues. (Some extra latency for cross-region chats, in exchange for a consistent order.)

### 8. Reliability Pass
- **Persist before ack:** once the sender sees ✓, the message survives any single failure (Cassandra RF=3, QUORUM writes).
- **Gateway death:** clients reconnect with **jittered exponential backoff** to other nodes; the registry entry expires via TTL; in-flight unacked messages are resent by the client with the same `client_msg_id`; recipients resync from cursors. No loss.
- **Registry (Redis) loss:** clients re-register on their next heartbeat; meanwhile deliveries fall back to push notifications and sync on reconnect.
- **Push provider outage:** messages are still stored; users see them when they open the app.
- **Backpressure:** per-user send rate limits; bounded per-connection send buffers (slow consumer → drop the connection and let it resync).
- **Observability:** delivery-latency SLO (send → delivered receipt), reconnect rate, and gateway connection churn.

### 9. Security Pass
- **Transport:** TLS on WebSockets (wss), certificate pinning in mobile clients.
- **AuthN:** device-bound tokens issued at login (phone verification / SSO for enterprise); short-lived access tokens refreshed over the socket.
- **AuthZ:** **membership check on every send and every history fetch** (`GET /conversations/{id}/messages` must verify the caller is a member, which prevents IDOR); admins-only for group membership changes.
- **E2EE (WhatsApp/Signal model):** X3DH key agreement + Double Ratchet; the server stores only ciphertext and public prekeys; groups use **sender keys**. Tradeoffs: no server-side search, moderation, or link previews; multi-device needs per-device sessions; backups must be client-encrypted; the abuse response relies on user reports with client-forwarded plaintext.
- **Enterprise (Slack model)** instead of E2EE: encryption at rest with customer-managed keys (EKM), retention policies, legal hold, DLP scanning, admin audit logs.
- **Abuse:** rate limits, spam classifiers on metadata (and on content where not E2EE), block lists enforced server-side.
- **Media:** presigned URLs with short TTLs; with E2EE, media is encrypted client-side and the key travels inside the encrypted message.

### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Transport | WebSockets + push for offline | Long polling | Bidirectional, low latency, battery-friendly with push |
| Order | Server per-conversation seq | Client timestamps | Clocks lie; everyone sees the same order |
| Store | Cassandra by conversation | Postgres | Write-heavy, single query shape, linear scale |
| Big channels | Fan-out on read | Fan-out on write | Bounded write amplification |
| Encryption | Depends on product: E2EE (consumer) vs EKM (enterprise) | — | Privacy vs server-side features |

### 11. Wrap Script
> "The core problems are routing between stateful gateways (session registry) and consistent ordering (per-conversation seq with a single writer). Persist-then-ack plus client idempotency keys give no-loss, no-duplicate delivery. Next: E2EE multi-device key management and cross-region home-region failover."

### 12. Common Traps
- Ordering by timestamp.
- No session registry.
- Acking before persisting.
- Broadcasting presence to everyone.
- Unbounded partitions for old busy chats.
