# Topic {{ID}} Reference: File Storage & Sync

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Features? | Upload/download, **automatic sync across devices**, share files/folders (view/edit links and user ACLs), **version history (30 days)**, offline edits |
| Scale? | **500M registered users**, **100M DAU**; average **~10 GB** stored per user |
| File sizes? | Mostly small docs/photos; files up to **50 GB** |
| Sync latency? | A change on one device should show up on others within **~10 s** when online |
| Real-time co-editing (Google Docs style)? | **Out of scope.** File-level sync only |
| Edit rate? | ~**2B file changes/day** across all users (most tiny) |

### Chaos constraints (inject in order)
1. **Small edit to a huge file:** a user changes a few bytes in the middle of a 10 GB video project file. *Looking for:* chunk-level sync; **content-defined chunking** (rolling hash) so an insert doesn't shift every fixed-size chunk boundary.
2. **Interrupted upload:** at 70% of a 5 GB upload the Wi-Fi drops. *Looking for:* resumable uploads; chunks already uploaded are known by hash; only missing chunks are retried.
3. **Conflicting offline edits:** a laptop and a phone both edit the same file offline, then reconnect. *Looking for:* optimistic concurrency (commit against a parent version) → conflict → keep both ("conflicted copy"), never silent LWW.
4. **Ransomware:** malware on a laptop encrypts 40,000 files, and the client dutifully syncs them all. *Looking for:* version history, mass-change anomaly detection that pauses sync, a bulk "restore to time T."
5. **Dedupe side channel:** "We dedupe identical chunks across *all* users to save storage. Any problem?" *Looking for:* confirmation-of-file attack (an upload that "completes instantly" reveals someone else has that file) → dedupe per user/namespace, or accept the risk explicitly.

### Immediate challenges (push back as soon as you hear these)
- "Upload the file to the API server" (bytes through app servers).
- Whole-file re-uploads on small edits.
- "Last write wins" for conflicting edits.

### Grading signals
- **Strong:** client chunker + hashes; blob store (S3) separate from a metadata DB; upload = "which chunks are missing?" → presigned direct-to-S3 → commit metadata; per-namespace change journal with cursors; notification via long-poll/WebSocket; conflict copies; block GC with reference counting; dedupe privacy awareness.
- **Weak:** whole-file upload through API servers; polling the entire folder tree; no versioning; LWW conflicts; deleting blocks without checking references.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **FR:** upload/download; auto-sync; share (links + ACLs); version history; offline edits with conflict handling.
- **NFR:** **durability above all** (losing a user's file is the worst outcome; 11 nines from the blob store); sync within ~10 s; bandwidth-efficient (delta sync); 99.9%+ availability; strong consistency for metadata (no lost commits).
- **Out:** real-time co-editing, in-browser editors, search inside files (mention as an extension).

### 2. Estimates
- Logical storage: 500M × 10 GB = **5 EB** logical. Dedupe within a user (copies, re-saves) and compression bring physical storage down meaningfully.
- File changes: 2B/day → **~23k commits/s** avg, ~70k peak. Metadata writes are the hot path.
- Chunk uploads: if the average change uploads ~1 new 4 MB chunk → ~8 PB/day of potential ingress. Delta sync and compression are essential. *(Napkin. Most edits to small files are much smaller than 4 MB.)*
- ⇒ **Bytes must go directly between clients and the blob store; the metadata service is the system's heart; delta sync is mandatory.**

### 3. API
```
POST /v1/files/commit_check   { namespace_id, path, chunk_hashes: [h1, h2, ...] }
     → { missing: [h2], upload_urls: { h2: "https://s3...presigned" } }
PUT  <presigned S3 URL>        (client uploads each missing chunk directly)
POST /v1/files/commit          { namespace_id, path, parent_version, chunk_hashes, size, mtime }
     → 200 { version_id, journal_cursor }   |  409 CONFLICT { current_version }
GET  /v1/changes?namespace_id=&cursor=      → { entries: [...], cursor, has_more }
GET  /v1/changes/longpoll?cursors=...       → returns when any namespace changes (or after 60 s)
GET  /v1/files/{file_id}/download           → { chunk_hashes, urls (presigned GETs, short TTL) }
POST /v1/shares                { path, grantee | link, role: VIEWER|EDITOR, expires_at? }
GET  /v1/files/{file_id}/versions  |  POST /v1/files/{file_id}/restore { version_id }
```

### 4. Data Model
**Blob store (S3):** content-addressed: key = `SHA-256(chunk)`, value = chunk bytes (compressed, encrypted).

**Metadata (sharded MySQL/Postgres by `namespace_id`; a namespace = a user's root or a shared folder):**
```
namespaces   (namespace_id PK, owner_id, type USER|SHARED, created_at)
files        (namespace_id, file_id, path, current_version_id, is_deleted, PRIMARY KEY (namespace_id, file_id))
             UNIQUE (namespace_id, path) WHERE NOT is_deleted
versions     (version_id PK, file_id, namespace_id, parent_version_id, chunk_hashes BYTEA[] (ordered),
              size, author_device, created_at)
journal      (namespace_id, seq BIGINT, file_id, version_id, op ADD|EDIT|DELETE|MOVE, created_at,
              PRIMARY KEY (namespace_id, seq))       ← the sync log; the cursor = last seq seen
chunk_refs   (chunk_hash PK, ref_count, first_seen_at)   ← for garbage collection
acls         (namespace_id, principal_id, role)
share_links  (token PK [128-bit random], namespace_id, file_id?, role, expires_at, password_hash?)
```

### 5. High-Level Design
```
 Device A (client: file watcher, chunker, local SQLite index of hashes)
   │ 1. commit_check(chunk hashes)          4. commit(parent_version, hashes)
   ▼                                          ▼
 [L7 LB] ─▶ [Metadata Svc (stateless)] ─▶ [Metadata DB: sharded by namespace_id] ─append─▶ journal
   │              │ 2. presigned PUT URLs                     │
   │              ▼                                           ▼ (outbox → Kafka: namespace_changed)
   └─ 3. PUT chunks directly ─▶ [S3: content-addressed chunks]   [Notification Svc: long-poll / WebSocket]
                                         │                                      │ "namespace N changed"
                                    [CDN for downloads]                         ▼
                                                                      Device B: GET /changes?cursor
                                                                      → download missing chunks (presigned GET)
 Async: [Thumbnail/preview workers], [Block GC], [Malware scanner], [Anomaly detector (mass change)]
```

### 6. Deep Dives
**Chunking:** fixed 4 MB chunks are simple, but inserting 1 byte at the start shifts every boundary, so every chunk looks new. **Content-defined chunking** (a Rabin/rolling hash picks boundaries where `hash(window) mod M == 0`, with average ~4 MB, min/max bounds) means an insert changes only the chunk(s) around it.

**Upload protocol (dedupe + resumable):** hashes first → the server says what's missing → only missing chunks go up, directly to S3 → commit metadata. A dropped connection just means some chunks are missing; the next `commit_check` asks only for those.

**Sync protocol:** each namespace has an append-only journal with a monotonically increasing `seq`. A device stores a cursor per namespace. It long-polls the Notification Svc ("tell me if any of my namespaces passes cursor X"), then pulls `GET /changes?cursor=X`. This is cheap, resumable, and ordered.

**Conflicts:** commit includes `parent_version`. If the server's current version ≠ parent → 409. The client saves its copy as `file (Device B's conflicted copy 2026-10-05).ext`. No data is lost, and the user decides.

**Garbage collection:** deleting a file or expiring a version decrements `chunk_refs`. Chunks at zero refs become candidates; delete after a **grace period** (protects against a racing upload that's about to reference the chunk). Use periodic mark-and-sweep reconciliation as a safety net.

### 7. Scalability Pass
- **Bytes bypass app servers:** presigned S3 URLs for upload and download; CDN for popular shared files.
- **Metadata DB:** sharded by `namespace_id` (all of a user's or shared folder's operations stay on one shard → single-shard transactions for commit + journal append). Huge shared namespaces (a 100k-member company folder) get dedicated shards.
- **Notification fan-out:** a namespace change notifies only subscribed devices; a long-poll connection tier is sized like chat gateways.
- **Hot path is commit:** 23k/s avg spread across shards; read replicas for `/changes` and listings.
- **Tiering:** chunks not accessed for 90 days move to S3 Infrequent Access / Glacier Instant Retrieval.

### 8. Reliability Pass
- **Durability:** S3 (11 nines) + cross-region replication for blobs; metadata with synchronous standby + PITR backups. **Metadata loss = data loss** (chunks without a manifest are useless), so the metadata RPO must be ≈ 0.
- **Ordering of writes:** chunks are uploaded and verified **before** the metadata commit, so metadata never points at missing chunks.
- **Client crash mid-sync:** the local index plus server cursors make sync resumable and idempotent (re-applying a journal entry is a no-op).
- **Ransomware / bad client:** version history; an anomaly detector flags a device committing an unusually high rate of modifications to existing files, pauses its sync, and alerts the user; bulk restore to time T.
- **Notification Svc down:** devices fall back to periodic polling of `/changes` (slower, still correct).

### 9. Security Pass
- **AuthN:** OAuth (desktop/mobile with PKCE), device registration, remote device unlink.
- **AuthZ:** ACL check on **every** metadata call *and* before minting any presigned URL (short TTL, single object). Share links use 128-bit random tokens, optional expiry, password, and download limits.
- **Encryption:** TLS in transit; chunks encrypted at rest with per-namespace or per-chunk data keys wrapped by KMS (envelope encryption); enterprise customer-managed keys.
- **Dedupe privacy:** cross-user dedupe enables confirmation-of-file attacks and leaks that *someone* has a given file → **dedupe only within a namespace/user** (lose some storage savings) or use convergent encryption with eyes open. *Saying this unprompted is a strong signal.*
- **Malware:** async scanning of uploads; block sharing of known-malicious files.
- **Audit:** enterprise admin logs (who shared what with whom, external link access), DLP scanning for sensitive data in shared folders.

### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Chunking | Content-defined | Fixed-size | Inserts don't invalidate every chunk |
| Data path | Client ↔ S3 via presigned URLs | Through API servers | Scale and cost |
| Sync | Per-namespace journal + cursors + long-poll | Tree diffing / polling | Ordered, resumable, cheap |
| Conflicts | Conflicted copy | LWW | Never lose user data |
| Dedupe scope | Per namespace | Global | Privacy over storage savings |

### 11. Wrap Script
> "The heart of the design is the metadata service and its per-namespace journal. Blobs are the easy part once they're content-addressed. Biggest risks are metadata durability and bad clients mass-syncing damage. Next: LAN sync between devices, in-file search via an async indexing pipeline, and real-time co-editing (OT/CRDT) as a separate product."

### 12. Common Traps
- Uploading bytes through app servers.
- Whole-file re-upload on every save.
- LWW conflicts.
- Deleting chunks without reference counts and a grace period.
- Missing the dedupe privacy issue.
