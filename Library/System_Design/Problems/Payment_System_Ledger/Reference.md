# Topic {{ID}} Reference: Payment System & Ledger

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.
>
> **Domain primer:** **ACH** is batch-based. The originator's bank (ODFI) submits **NACHA-formatted files** at scheduled cutoff windows, and settlement takes about 1–2 business days (same-day ACH exists). Payments can be **returned** after settlement: most return codes within **2 banking days**, but consumer **unauthorized** returns (e.g., R10) can arrive up to **60 calendar days** later. **RTP / FedNow** are instant and irrevocable, but not every bank supports them. A **NOC** (notification of change) tells you to fix account details.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Rails? | **ACH** primarily; RTP/FedNow where the customer's bank supports it (stretch) |
| Scale? | **10M payments/day** (~115/s avg), **peak ~2k/s** (end-of-month bill pay, holiday sales) |
| Merchants? | ~100k merchants; a few large merchants are ~30% of volume |
| Flows? | Debit customer → merchant balance → payout to merchant's bank (daily). Refunds. Handling ACH returns. |
| Latency? | Create-payment API p99 **< 500 ms**; settlement is async (days) |
| Bank partner? | We have a sponsor bank. NACHA files go via SFTP at **4 cutoffs/day**; return files come back daily |
| Risk? | We decide when merchant funds become "available"; we can hold funds |
| Consistency? | **Money must never be created or lost.** Unavailability is preferable to incorrectness. |

### Chaos constraints (inject in order)
1. **Client retry after timeout:** a merchant's server times out on `POST /payments` and retries. *Looking for:* `Idempotency-Key` with a stored request hash + response; same key + different body → 422; concurrent duplicate → 409.
2. **Crash during file submission:** the worker uploads the NACHA file to the bank, then crashes before marking payments SUBMITTED. On restart, does it submit again? *Looking for:* record the file (id, contents hash, included payment ids) **before** upload; reconcile against the bank's acknowledgment; never regenerate with new trace numbers blindly; file-level idempotency.
3. **Late return:** an R10 (unauthorized) return arrives **45 days** after settlement; the merchant was already paid out and their balance is now ~$0. *Looking for:* reversing ledger entries, negative merchant balance → debit from future payouts / reserves, risk-based holds and reserves going forward.
4. **Hot account:** every payment posts a fee to a single `platform_fees` account; at 2k/s, the row lock on its balance becomes the bottleneck. *Looking for:* no single running-balance row for hot accounts (derive from postings + periodic snapshots), sharded sub-accounts, or batched fee postings.
5. **Reconciliation break:** the bank's settlement file shows $1.2M received; our ledger expects $1.25M. *Looking for:* a daily automated reconciliation job matching by trace number, a breaks queue, root-cause categories (missing return file, timing, duplicate), no silent auto-fixes.

### Immediate challenges (push back as soon as you hear these)
- Floats for money.
- `UPDATE balance = balance - x` without a ledger.
- Any "exactly-once" claim without a mechanism.

### Grading signals
- **Strong:** double-entry ledger (immutable postings that sum to zero); an explicit **payment state machine**; idempotency at the API *and* at every internal step; transactional outbox; workflow engine or durable timers for multi-day flows; reconciliation as the backstop; CP stance with justification; int64 minor units + currency.
- **Weak:** `UPDATE accounts SET balance = balance - 100`; floats; "Kafka gives exactly-once"; no story for returns; payout timing ignores return risk.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **FR:** create a payment (debit customer bank → credit merchant); track status through settlement; refunds; process ACH returns/NOCs; merchant balance (pending vs available); daily payouts; webhooks for status changes; reconciliation with the bank.
- **NFR:** **no money created or lost** (auditable double-entry); idempotent APIs; create p99 < 500 ms; 99.95% API availability, but **correctness over availability** (CP); full audit trail; regulatory compliance (NACHA rules, KYC/KYB, OFAC).
- **Out:** card payments, FX, disputes UI.

### 2. Estimates
- 10M payments/day → ~115/s avg, ~2k/s peak.
- Each payment produces ~3–6 ledger postings over its lifecycle → peak **~10k postings/s**.
- Storage: 10M × ~2 KB (payment + postings + events) ≈ 20 GB/day ≈ 7 TB/yr. Small. **The challenge is correctness, not volume.**
- ⇒ **Postgres is fine for the ledger** (sharded by merchant later if needed); invest in idempotency, state machines, and reconciliation.

### 3. API
```
POST /v1/payments     Idempotency-Key: 7f3c...
  { amount: { value: 12500, currency: "USD" },        ← integer minor units (cents)
    customer_account_token: "acct_tok_...",           ← tokenized bank account, never raw numbers
    merchant_id: "m_123", description: "Order #881", authorization_id: "mandate_..." }
  → 201 { payment_id, status: "PENDING" }
GET  /v1/payments/{id}           → { status, events: [...] }
POST /v1/payments/{id}/refunds   Idempotency-Key  { amount }
POST /v1/payments/{id}/cancel    (only before submission)
GET  /v1/merchants/{id}/balance  → { pending, available, reserved }   (derived from ledger)
Webhooks → merchant: payment.settled, payment.returned, payout.paid   (signed, retried; reuse the 2.1 system)
```

### 4. Data Model (Postgres)
```sql
payments (payment_id PK, merchant_id, amount_minor BIGINT, currency CHAR(3),
          customer_account_token, status, version BIGINT, created_at,
          ach_trace_number UNIQUE NULL, nacha_file_id NULL)

payment_events (payment_id, seq, from_status, to_status, reason, created_at,
                PRIMARY KEY (payment_id, seq))                       -- audit trail of transitions

idempotency_keys (merchant_id, key, request_hash, status IN ('IN_PROGRESS','DONE'),
                  response_body, created_at, PRIMARY KEY (merchant_id, key))

ledger_accounts (account_id PK, owner_type, owner_id, kind, currency)
  -- kinds: CUSTOMER_FUNDING_CLEARING, MERCHANT_PENDING, MERCHANT_AVAILABLE, MERCHANT_RESERVE,
  --        PLATFORM_FEES, BANK_SETTLEMENT, PAYOUT_CLEARING, RETURNS_RECEIVABLE

journal_entries (entry_id PK, payment_id NULL, kind, created_at, idempotency_ref UNIQUE)
postings (posting_id PK, entry_id FK, account_id FK, amount_minor BIGINT, currency)
  -- invariant: for each entry_id, SUM(amount_minor) = 0 per currency (checked in the same txn)
  -- postings are IMMUTABLE: corrections are new reversing entries, never UPDATE/DELETE

nacha_files (file_id PK, cutoff_at, sha256, status IN ('BUILT','UPLOADING','ACKED','FAILED'),
             payment_ids BIGINT[], created_at)
outbox (id PK, topic, key, payload JSONB, created_at, published_at NULL)
```

**Example: a $125.00 payment with a $0.50 fee**
| Event | Debit (+) | Credit (−) |
| :--- | :--- | :--- |
| Submitted to ACH | `CUSTOMER_FUNDING_CLEARING` +12500 | `MERCHANT_PENDING` −12450, `PLATFORM_FEES` −50 |
| Settled (bank confirms) | `BANK_SETTLEMENT` +12500 | `CUSTOMER_FUNDING_CLEARING` −12500 |
| Funds released after hold | `MERCHANT_PENDING` +12450 | `MERCHANT_AVAILABLE` −12450 |
| Returned (R10, day 45) | reversing entries; shortfall → `MERCHANT_AVAILABLE` goes negative or draws `MERCHANT_RESERVE` |

*(Sign conventions vary. What matters is saying "every entry sums to zero and balances are derived from postings.")*

### 5. Payment State Machine
```
PENDING ──risk/balance check ok──▶ AUTHORIZED ──included in NACHA file──▶ SUBMITTED ──bank settles──▶ SETTLED
   │                                  │                                     │                         │
   └─risk fail─▶ FAILED               └─cancel─▶ CANCELLED                  └─return─▶ RETURNED ◀───────┘ (up to 60 days)
                                                                                              SETTLED ──hold elapsed──▶ FUNDS_AVAILABLE
```
Transitions use compare-and-set: `UPDATE payments SET status=:to, version=version+1 WHERE payment_id=:id AND status=:from AND version=:v`. Zero rows updated means someone else moved it, so re-read and decide. Every transition writes `payment_events` + ledger entries + outbox **in one transaction**.

### 6. High-Level Design
```
Merchant ─HTTPS─▶ [API GW: API key/OAuth, rate limit, Idempotency-Key required]
                        ▼
                  [Payments API] ─ txn ─▶ [Postgres: payments, idempotency, ledger, outbox]
                        │                         │ (outbox relay / CDC)
                        ▼                         ▼
                  [Risk Svc: balance check,   [Kafka: payment_events]
                   velocity, fraud model]          │
                                                   ├─▶ [Workflow engine (Temporal): per-payment
                                                   │     workflow with durable timers: wait for settlement,
                                                   │     hold period, return window]
                                                   ├─▶ [Webhook delivery (2.1)]
                                                   └─▶ [Ledger read models / analytics]
 [NACHA Batcher] ─ at each cutoff: select AUTHORIZED → build file → record nacha_files(BUILT) →
                   upload via SFTP (PGP-encrypted) → mark UPLOADING→ACKED on bank ack → payments SUBMITTED
 [Bank Ingest] ─ daily settlement / return / NOC files from SFTP → S3 raw → parse → transitions + ledger entries
 [Payout Svc] ─ daily: available balance → payout entries → ACH credit to merchant bank
 [Reconciliation] ─ daily: ledger vs bank settlement files vs NACHA submissions → breaks queue (ops)
```

### 7. Deep Dives
**Idempotency (API level):** `INSERT INTO idempotency_keys (merchant_id, key, request_hash, status='IN_PROGRESS')` → on conflict: if DONE and the hash matches, return the stored response; if the hash differs, 422; if IN_PROGRESS, 409 (retry later). Finish the business transaction and mark DONE with the response *in the same transaction* as the payment insert.

**Exactly-once effects internally:** there's no exactly-once delivery, so every consumer is idempotent: journal entries have a unique `idempotency_ref` (e.g., `payment_id:SETTLED`), so a redelivered "settled" event can't post twice.

**NACHA submission safety (chaos #2):** build the file deterministically, persist `nacha_files` with its hash and payment ids *before* upload, then upload. After a crash, a file in `UPLOADING` triggers a check against the bank (ack/listing) before any re-upload. Re-uploading the *same* file is detectable by the bank (same file id/hash); generating a *new* file with the same payments is how double debits happen.

**Holds & returns (chaos #3):** funds become available after a risk-based hold (e.g., 2–5 business days, longer for new or risky merchants). Late unauthorized returns are covered by **reserves** (a % of volume held back) and by netting against future payouts. Every reversal is a new ledger entry.

**Hot accounts (chaos #4):** don't maintain `balance` as a single mutable row for `PLATFORM_FEES`. Options: (a) balances computed from postings + periodic checkpoint rows (`balance as of posting_id N`); (b) N sub-accounts `PLATFORM_FEES#0..#15` chosen randomly, summed on read; (c) accumulate fees in memory/outbox and post one aggregate entry per minute. Merchant accounts rarely contend, so they can keep checkpointed balances.

### 8. Scalability Pass
- 2k payments/s peak (~10k postings/s) fits a well-provisioned Postgres primary, but the hot-account fix is required.
- If growth demands it, **shard by `merchant_id`**: a payment's entries touch the merchant's accounts plus platform accounts. Keep platform accounts as per-shard sub-accounts so each journal entry stays **single-shard** (no distributed transactions); roll up across shards for reporting.
- Read traffic (dashboards, balance checks) goes to replicas / CQRS read models; **balance checks for payouts read from the primary**.
- Batch work (NACHA build, bank file ingest, reconciliation) is off the request path.

### 9. Reliability Pass
- **CP by design:** Postgres with a **synchronous standby** in another AZ (RPO ≈ 0); automatic failover; the API returns 503 rather than accept a payment it can't durably record.
- **Durable multi-day workflows:** Temporal persists every step and timer, so worker crashes resume exactly where they left off.
- **Bank SFTP down at cutoff:** retry within the window; if the window is missed, payments roll to the next cutoff; alert ops; send a webhook with the updated ETA.
- **Kafka down:** the outbox accumulates and relays later; no events are lost.
- **Reconciliation is the safety net:** whatever the design misses, the daily three-way recon (ledger ↔ bank ↔ submitted files) catches. Breaks page a human; nothing auto-corrects silently.
- **Replay:** bank files are stored raw in S3; parsers can be re-run.

### 10. Security Pass
- **Bank account numbers:** tokenized at the edge (vault); services see tokens; NACHA rules require large originators to render account numbers unreadable at rest; only the NACHA batcher detokenizes, inside a restricted enclave, with audit.
- **Authorization proof:** store the customer's **mandate/consent** (who, when, IP, text shown) for every debit. It's your defense against unauthorized returns and disputes.
- **Merchant authN:** scoped, rotatable API keys (stored hashed) or OAuth; **signed webhooks** with timestamps (replay protection).
- **Bank channel:** SFTP with key auth + PGP-encrypted files; mTLS for bank APIs; IP allowlists.
- **Internal controls:** manual ledger adjustments need **4-eyes approval**; separation of duties; an immutable audit log of every money-moving action; break-glass access with alerts.
- **Fraud/compliance:** KYB on merchants, OFAC/sanctions screening on payouts, velocity limits, account-takeover detection (sudden payout account change → hold + verify), return-rate monitoring per merchant (NACHA return-rate thresholds).

### 11. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Ledger store | Postgres (ACID) | DynamoDB/Cassandra | Multi-row atomic entries, constraints, auditability |
| Balances | Derived from immutable postings (+ checkpoints) | Mutable balance column only | Auditability, no lost updates, hot-account escape hatch |
| Multi-day flow | Workflow engine | Cron + status polling | Durable timers, resumable, visible state |
| Availability stance | CP | AP | A wrong balance is worse than a 503 |
| Merchant fund timing | Risk-based holds + reserves | Instant availability | ACH returns arrive after settlement |

### 12. Wrap Script
> "The biggest risks are double debits from retried submissions (idempotent file submission) and loss from late returns (holds and reserves). The daily reconciliation is the backstop for anything else. Next: instant rails (RTP/FedNow) as another route behind the same state machine, plus a guaranteed-payments product where we take on the return risk using a risk model."

### 13. Common Traps
- "Exactly-once via Kafka."
- Updating balances in place with no journal.
- Paying out merchants immediately on submission.
- No reconciliation.
- Floats.
