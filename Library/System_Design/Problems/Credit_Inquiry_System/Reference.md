# Topic {{ID}} Reference: Credit Inquiry System (Three-Part)

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.
>
> **Domain primer (fine to know going in):** A credit bureau / consumer reporting agency (CRA) receives **tradeline** data from **furnishers** (lenders), usually as monthly batch files in the industry-standard **Metro 2** format, sometimes via API. Lenders pull **credit reports** when someone applies for credit (a **hard inquiry**, which appears on the report) or for pre-qualification and account review (a **soft inquiry**). Under the **FCRA**, a CRA may only furnish a report for a **permissible purpose**. It must let consumers see their file, **dispute** errors (the CRA generally has **30 days** to investigate), and honor **security freezes**. Most negative information ages off after **7 years**. Some fintechs run their own FCRA-compliant CRA. Its Consumer Report is built from consumer-permissioned bank data, and it announced Borrower Data Subscription (post-origination monitoring) at Effects 2026.

---

## Part A: Interviewer-Only Notes

### Per-part prompts
1. **Part 1:** "Design the core APIs and database schema." *Follow-ups:* "What's the primary key of a tradeline? How do you keep history? How do you know two records refer to the same person? What's encrypted?"
2. **Part 2:** "Walk me through how a lender's loan update gets processed, end to end, and how a lender's request for a credit report gets served." *Follow-ups:* "What if the same file is sent twice? What if updates arrive out of order? What's the p99 on a report pull and how do you hit it?"
3. **Part 3:** "Now we want credit monitoring: consumers get alerted when something changes on their report. How does the system support that?" *Follow-ups:* "Real-time or batch? How do you avoid spamming someone with 30 alerts from one batch? Lenders also want to monitor their existing borrowers. What changes?"

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Consumers? | **~250M** consumer files |
| Tradelines? | **~1.5B** accounts |
| Furnishers? | **~15k** lenders. ~95% send **monthly batch files** (most arrive in the **last 5 days of the month**); some large fintechs send real-time API updates. |
| Update volume? | ~1.5B tradeline updates/month |
| Report pulls? | **~10M/day**, business-hours peaked, up to **~1k/s** at peak (BNPL checkout flows) |
| Report latency? | **p99 < 1 s** (lender underwriting is synchronous during checkout) |
| Monitoring? | **~50M** consumers enrolled; alerts for **new hard inquiry / new account / address change within minutes** (fraud signals); other changes within 24 h |
| Retention? | Per FCRA: negative items age off after 7 years (bankruptcy up to 10); inquiry records kept 2 years |
| Score? | A score is computed from the report; assume a scoring service exists |

### Chaos constraints (inject within the matching part)
- **Part 1:** "Two consumers named John Smith, same DOB, one record has an SSN typo. How do you avoid merging them?" *Looking for:* identity resolution with confidence thresholds, never auto-merge on weak matches, a manual review queue, "mixed file" awareness.
- **Part 2a:** "A furnisher resends last month's 2 GB file, then a corrected version with 5% changed rows." *Looking for:* idempotency key per `(furnisher, account_ref, reporting_period)`, versioning/supersede semantics, batch-level dedupe by file hash.
- **Part 2b:** "A furnisher's file has a bug and marks **40%** of their accounts 90 days delinquent." *Looking for:* **batch-level anomaly gate / quarantine before publishing**, furnisher notification, not just per-record validation. *(Strong signal: Sweat the Details / Act as an Owner.)*
- **Part 2c:** "A consumer places a **security freeze** at the same moment a lender requests their report." *Looking for:* freeze checked with a strongly consistent read on the serving path; the freeze write commits before acknowledgment.
- **Part 3:** "One batch updates 12 tradelines for one person. Do they get 12 alerts?" *Looking for:* per-consumer aggregation window / digest, idempotent alert ids.
- **Anytime:** "A lender's API credentials leak and are used to pull 500k reports overnight." *Looking for:* per-requester rate limits + anomaly detection on pull volume, permissible-purpose audit, credential revocation, mTLS.

### Immediate challenges (push back as soon as you hear these)
- Probe schema decisions hard: primary keys, uniqueness constraints, how history is kept, how identity is matched, what's encrypted.

### Grading signals
- **Strong:** clean entity separation (consumer / tradeline / history / inquiry / report snapshot / dispute / freeze); integer cents; append-only history; SSN tokenization + keyed-hash matching; async idempotent ingestion with a raw S3 copy (reuse 2.2 patterns); a materialized report view for p99 < 1 s; inquiry recorded atomically with the pull; event-driven monitoring with aggregation; FCRA-aware (permissible purpose, disputes, freezes, audit).
- **Weak:** one big `credit_report` JSON blob updated in place; floats for balances; SSN in plaintext as a primary key; synchronous processing of 2 GB files in the API request; monitoring via nightly full-table scans only, with no reasoning about latency needs.

---

## Part B: Gold-Standard Walkthrough

### Part 1: APIs + Schema

**Entities and why they're separate:**
- **Consumer** (identity), **Tradeline** (an account at a furnisher, current state), **TradelineHistory** (monthly snapshots, append-only), **Inquiry** (who pulled, why), **ReportSnapshot** (exactly what we sent, for audit and disputes), **Dispute**, **SecurityFreeze**, **Furnisher**, **Requester** (lenders pulling).

**Schema (Postgres, sharded by `consumer_id`; see Part 2 for why):**
```sql
consumers (
  consumer_id      UUID PRIMARY KEY,
  ssn_token        TEXT NOT NULL,           -- token from the PII vault, never raw SSN
  ssn_hmac         BYTEA NOT NULL,          -- HMAC(secret, normalized SSN) for matching without detokenizing
  first_name_enc   BYTEA, last_name_enc BYTEA, -- field-level encrypted (envelope encryption)
  dob_enc          BYTEA,
  name_dob_hmac    BYTEA,                   -- blocking key for fuzzy identity matching
  created_at       TIMESTAMPTZ NOT NULL
);
CREATE INDEX ON consumers (ssn_hmac);
CREATE INDEX ON consumers (name_dob_hmac);

consumer_addresses (consumer_id UUID, address_enc BYTEA, address_hmac BYTEA,
                    first_reported DATE, last_reported DATE, PRIMARY KEY (consumer_id, address_hmac));

furnishers (furnisher_id UUID PRIMARY KEY, name TEXT, status TEXT, created_at TIMESTAMPTZ);

tradelines (
  tradeline_id        UUID PRIMARY KEY,
  consumer_id         UUID NOT NULL,
  furnisher_id        UUID NOT NULL,
  furnisher_acct_ref  TEXT NOT NULL,        -- the lender's own account number (tokenized)
  account_type        TEXT NOT NULL,        -- MORTGAGE | AUTO | CARD | STUDENT | PERSONAL
  opened_on           DATE NOT NULL,
  closed_on           DATE,
  credit_limit_cents  BIGINT,
  current_balance_cents BIGINT NOT NULL,
  payment_status      TEXT NOT NULL,        -- CURRENT | LATE_30 | LATE_60 | LATE_90 | CHARGE_OFF | COLLECTION
  last_period         DATE NOT NULL,        -- latest reporting period applied
  version             BIGINT NOT NULL,      -- optimistic concurrency
  UNIQUE (consumer_id, furnisher_id, furnisher_acct_ref) -- natural key; global uniqueness via furnisher_accounts (see note below)
);
CREATE INDEX ON tradelines (consumer_id);

tradeline_history (                          -- append-only; drives payment-history grids
  tradeline_id        UUID NOT NULL,
  reporting_period    DATE NOT NULL,         -- e.g., 2026-09-01
  balance_cents       BIGINT NOT NULL,
  amount_past_due_cents BIGINT NOT NULL,
  payment_status      TEXT NOT NULL,
  source_batch_id     UUID NOT NULL,
  received_at         TIMESTAMPTZ NOT NULL,
  PRIMARY KEY (tradeline_id, reporting_period)   -- idempotency: one row per account per period
);

inquiries (
  inquiry_id     UUID PRIMARY KEY,
  consumer_id    UUID NOT NULL,
  requester_id   UUID NOT NULL,
  inquiry_type   TEXT NOT NULL,              -- HARD | SOFT
  permissible_purpose TEXT NOT NULL,         -- CREDIT_APPLICATION | ACCOUNT_REVIEW | CONSUMER_REQUEST | ...
  idempotency_key TEXT NOT NULL,
  created_at     TIMESTAMPTZ NOT NULL,
  UNIQUE (requester_id, idempotency_key)
);
CREATE INDEX ON inquiries (consumer_id, created_at DESC);

report_snapshots (report_id UUID PRIMARY KEY, inquiry_id UUID UNIQUE, consumer_id UUID,
                  s3_uri TEXT, sha256 BYTEA, generated_at TIMESTAMPTZ);   -- immutable copy in S3 (Object Lock)

security_freezes (consumer_id UUID PRIMARY KEY, status TEXT, placed_at TIMESTAMPTZ, lifted_at TIMESTAMPTZ);

disputes (dispute_id UUID PRIMARY KEY, consumer_id UUID, tradeline_id UUID, reason TEXT,
          status TEXT, opened_at TIMESTAMPTZ, due_at TIMESTAMPTZ, resolution TEXT);
```

**APIs:**
```
# Furnishers (lenders reporting data). mTLS + OAuth client credentials
POST /v1/furnisher/batches                     → 201 { batch_id, upload_url (presigned S3, Metro 2 file) }
POST /v1/furnisher/batches/{id}/complete       → 202 (processing starts)
GET  /v1/furnisher/batches/{id}                → { status, accepted, rejected, error_report_url }
PUT  /v1/furnisher/accounts/{acct_ref}/periods/{yyyy-mm}   (real-time path; idempotent by URL)
     { consumer: {name, dob, ssn, address}, balance_cents, past_due_cents, status, credit_limit_cents }

# Requesters (lenders pulling reports)
POST /v1/credit-reports      Idempotency-Key: <uuid>
     { consumer: {name, dob, ssn, address}, permissible_purpose, inquiry_type, consent_reference }
  → 200 { report_id, consumer_match: "EXACT"|"NO_HIT", tradelines[...], inquiries[...], score? }
  → 403 FROZEN | 403 PURPOSE_NOT_PERMITTED
GET  /v1/credit-reports/{report_id}            (same requester only)

# Consumers (authenticated + identity-verified)
GET  /v1/me/report        POST /v1/me/disputes        POST /v1/me/freeze   DELETE /v1/me/freeze
GET  /v1/me/alerts        PUT  /v1/me/monitoring/preferences
```

**Things to say in Part 1:**
- *"SSN is never a primary key or stored raw. It's tokenized at ingress by a vault service, and we match on an HMAC of the normalized SSN so services can join without seeing it."*
- *"History is append-only with PK `(tradeline_id, reporting_period)`. That's both the payment-history grid and our idempotency guarantee."*
- *"Report snapshots are immutable. When a consumer disputes, we need to know exactly what lender X saw on date Y."*
- **Sharding detail worth raising yourself:** with `tradelines` sharded by `consumer_id`, a global `UNIQUE (furnisher_id, furnisher_acct_ref)` can't be enforced. Citus/Vitess unique constraints must include the shard key. Fix: a small **`furnisher_accounts(furnisher_id, acct_ref) → tradeline_id, consumer_id`** directory table sharded by `furnisher_id` that owns the uniqueness. Ingestion claims the natural key there first (conditional insert), then writes to the consumer's shard. It's also how you notice a furnisher account suddenly matching a *different* consumer, which is a mixed-file red flag.

---

### Part 2a: Loan Update Processing

```
Furnisher ─(presigned PUT)─▶ [S3 raw/batches/{furnisher}/{batch_id}] (immutable, encrypted)
     │ POST /complete
     ▼
[Batch Svc] ─ file-hash dedupe ─▶ [Validator: Metro 2 schema, per-record checks]
     │                                   └─ per-record errors ─▶ error report to furnisher
     ▼
[Batch Anomaly Gate] ── compare to furnisher's last N batches (delinquency rate, balance deltas, row counts)
     │   └─ out of bounds ─▶ QUARANTINE (human review + notify furnisher). Nothing is published.
     ▼
[Splitter] ─ chunks of ~10k records ─▶ [Kafka: tradeline_updates_raw]
     ▼
[Identity Resolution Workers] ── match on ssn_hmac → name/dob/address scoring
     │   ├─ high confidence → consumer_id
     │   ├─ no match & strong identity → create consumer
     │   └─ ambiguous → [Manual review queue]  (never auto-merge)
     ▼
[Kafka: tradeline_updates (key = consumer_id)]  ← per-consumer ordering
     ▼
[Apply Workers] ── one DB txn per record on the consumer's shard:
      INSERT tradeline_history ... ON CONFLICT (tradeline_id, reporting_period) DO UPDATE ... WHERE newer batch
      UPDATE tradelines SET ... WHERE tradeline_id=? AND last_period <= :period   (never regress)
      INSERT outbox (event TradelineChanged)
     ▼
[Outbox relay] ─▶ [Kafka: credit_events (key=consumer_id)] ─▶ report materializer, scoring, monitoring
```
- **Why S3 first:** replayable, auditable, and parser bugs can be fixed and re-run (the 2.2 raw data lake pattern).
- **Idempotency:** file-level (SHA-256 of the file per furnisher) and record-level (`(tradeline_id, reporting_period)`). A corrected resend **supersedes** by batch sequence; an exact resend is a no-op.
- **Out-of-order:** applying September after October must not regress current state. The guard is `last_period <= :period`. History still gets the September row.
- **Month-end burst:** ~5–7k updates/s for days (see `2.0d` Drill 4). Kafka absorbs it; apply workers autoscale on lag; real-time API updates go to a **separate high-priority topic** so batch floods don't delay them.
- **The anomaly gate is the senior move:** per-record validation can't catch "every field is valid but 40% are wrongly delinquent." Comparing a batch against the furnisher's own baseline can.

### Part 2b: Serving a Credit Report (p99 < 1 s)

```
Lender ─mTLS─▶ [API GW: authN, per-requester rate limit] ─▶ [Report Svc]
  1. AuthZ: requester contract allows this permissible_purpose + inquiry_type?
  2. Idempotency: (requester_id, Idempotency-Key) seen? → return the same report_id
  3. Identity resolution on request PII → consumer_id or NO_HIT (thresholds stricter than ingestion:
     returning the wrong person's report is the worst failure)
  4. Freeze check: strongly consistent read from the consumer's shard primary → 403 FROZEN
  5. In ONE transaction on the consumer's shard: INSERT inquiry + outbox(InquiryCreated)
  6. Read materialized report from [Report View store: DynamoDB, PK consumer_id] (+ Redis hot cache)
  7. Score: precomputed on last change, or a synchronous call to scoring with a tight timeout
  8. Write immutable snapshot to S3 (Object Lock/WORM), insert report_snapshots row
  9. Return
```
- **Why a materialized view (CQRS):** building a report from 1.5B normalized rows per request is too slow. Each `TradelineChanged` / `InquiryCreated` event updates a per-consumer report document. A pull is then one key read (~ms).
- **Why shard by `consumer_id`:** every hot query is "everything about consumer X," and the inquiry + freeze + tradeline transactions are all single-consumer, so they're single-shard ACID.
- **Why Postgres for the write model:** uniqueness constraints (idempotency, natural keys), multi-row transactions, auditability. The DynamoDB report view handles serving scale.

---

### Part 3: Credit Monitoring

```
[Kafka: credit_events (key=consumer_id)]
   TradelineOpened | TradelineChanged | InquiryCreated | AddressChanged | ScoreChanged | PublicRecord
        ▼
[Monitoring Evaluator] ─ lookup subscriptions by consumer_id ─▶ [Subscriptions: DynamoDB (PK consumer_id)]
        │   (most consumers aren't enrolled → cheap Bloom/flag check first)
        ├─ rule match: new HARD inquiry, new tradeline, address change → URGENT (fraud signals)
        ├─ rule match: delinquency, balance > X% of limit, score Δ ≥ 20 → STANDARD
        ▼
[Aggregator]: per-consumer window (URGENT: flush ≤ 1 min; STANDARD: daily digest)
        │   alert_id = hash(subscription_id, sorted event_ids) → idempotent
        ▼
[Notification Svc]: email / push / SMS for consumers; signed webhooks for lenders (reuse the 2.1 system)
        ▼
[alerts table] for the in-app alert history
```
- **Real-time vs batch:** *both.* Event-driven for fraud-relevant signals (minutes matter: a new hard inquiry you didn't make is identity theft in progress). Daily digest for everything else, so one batch doesn't produce 12 alerts. A nightly diff job acts as a **safety net** to catch any missed events.
- **Score-change alerts:** recompute scores only for consumers with changed data (event-driven), not 250M nightly. Model upgrades trigger a controlled bulk rescore with alerts **suppressed** (otherwise every user gets a "score changed" alert from a model change).
- **Lender-side monitoring** (account review / Borrower Data Subscription): permissible purpose = `ACCOUNT_REVIEW`; each refresh records a **soft** inquiry; lenders subscribe to a portfolio via API and receive webhooks. Same evaluator with lender-defined rules.

---

### Scalability Pass (all parts)
- Shard the write model by `consumer_id` (e.g., 64 → 256 shards via Citus/Vitess); Kafka keyed by `consumer_id` keeps per-consumer ordering.
- Ingestion sized for month-end; serving sized for 1k/s with a materialized view + Redis; monitoring evaluator scales with the partition count.

### Reliability Pass
- **Ingestion is async:** a freshness SLO (e.g., 99% of accepted updates reflected within 24 h). Replays come from S3 raw files.
- **Serving is synchronous and revenue-critical:** multi-AZ, report view replicated; if scoring times out, return the report with `score: null` + a reason code, *or* fail closed. **Ask the interviewer which product behavior lenders want.** Saying that out loud is good.
- **Inquiry recording** shares a transaction with the outbox, so it's never lost even if Kafka is down.
- **Disputes:** durable workflow (Temporal) with a 30-day timer, furnisher outreach, auto-escalation.
- **Backups + PITR;** immutable S3 snapshots double as legal evidence.

### Security Pass
- **PII:** SSN, DOB, name, and address are tokenized or field-encrypted (envelope encryption, KMS/HSM-backed keys); matching via HMACs; detokenization only in the vault with an audit record per call.
- **FCRA controls:** permissible purpose enforced per requester contract; every pull audited (who, why, when); consumers can see who pulled their file; freezes honored with strong consistency; dispute workflow; 7-year aging jobs.
- **Requester auth:** mTLS + OAuth client credentials; scoped, rotatable credentials; **anomaly detection on pull volume per requester** (the leaked-credential exfiltration case); IP allowlists for high-volume lenders.
- **Furnisher auth:** mTLS; files encrypted (PGP or S3 SSE-KMS); file signatures checked.
- **Least privilege:** the report service can read the report view but never detokenize SSNs; analysts get de-identified data only.
- **Data integrity attacks:** a furnisher account compromise could inject fake delinquencies. The batch anomaly gate doubles as a security control.

### Wrap Script
> "The two scariest failures here are returning the wrong person's report (identity resolution thresholds, NO_HIT over guessing) and publishing a furnisher's bad batch (the anomaly gate). Both are correctness problems more than scale problems, which is typical of regulated data. Next I'd add consumer-permissioned cash-flow data, which is what fintech-run CRAs add, as another tradeline-like source feeding the same report view."
