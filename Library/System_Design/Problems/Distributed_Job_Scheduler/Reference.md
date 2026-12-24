# Topic {{ID}} Reference: Distributed Job Scheduler

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Job types? | One-off at time T; recurring (cron); **DAG pipelines** (step B runs after A and C succeed) |
| What is a job? | A container image + command + args + resource requests (CPU/mem) + timeout + retry policy |
| Scale? | **100k** active cron schedules; **10M executions/day**; durations from **seconds to hours** |
| Timing precision? | Start within **~5 s** of the scheduled time (p99) |
| Guarantees? | Every due job must run **at least once**; jobs are expected to be idempotent; avoid concurrent duplicate runs where possible |
| Tenancy? | ~**500 internal teams**; one team must not starve others |
| Priorities? | Yes, **3 tiers** (critical, normal, batch) |

### Chaos constraints (inject in order)
1. **Scheduler crash:** the process that fires cron jobs dies at 11:59:58; 2,000 jobs are due at 12:00. *Looking for:* multiple scheduler instances with shard ownership via leases (etcd/ZooKeeper/DB), failover, a **misfire policy** (run once on catch-up vs run every missed interval vs skip).
2. **Zombie worker:** a worker hits a 2-minute GC pause/network partition; its lease expires; the task is reassigned and finishes; then the zombie wakes up and writes its stale result. *Looking for:* **fencing tokens** (lease epoch checked by the storage/sink), idempotent task outputs.
3. **Noisy tenant:** one team submits 1M batch jobs at once. *Looking for:* per-tenant quotas, weighted fair queuing across tenants, admission control.
4. **Midnight herd:** 40k cron schedules are set to `0 0 * * *`. *Looking for:* pre-enqueue ahead of time with deferred visibility, jitter for jobs that allow it, capacity planning for the known spike.
5. **Policy question (a common follow-up):** "Given a backlog, should workers pick the **largest** jobs first or the jobs that complete **as many as possible** first?" *Looking for:* SJF minimizes mean wait but starves large jobs; largest-first (LPT) helps makespan/bin-packing but hurts mean latency; aging/hybrid fixes starvation; choose per SLO.

### Immediate challenges (push back as soon as you hear these)
- "Exactly-once execution" claims.
- A single scheduler process with no failover.
- Priority queues without starvation analysis.

### Grading signals
- **Strong:** durable job store with a `next_run_at` index; sharded schedulers with leases; queue between scheduling and execution; pull-based workers with visibility timeouts + heartbeats; fencing tokens; retries with backoff → DLQ; DAG readiness via dependency counters (Kahn's algorithm); fair queuing; mentions Temporal/Airflow as buy-vs-build.
- **Weak:** one cron box; "exactly-once" without a mechanism; push-based assignment with no backpressure; no starvation discussion.

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **FR:** create/update/delete jobs (one-off, cron, DAG); trigger on time; execute on a worker fleet; retries with backoff; status, logs, history; cancel; manual re-run.
- **NFR:** start within 5 s p99; at-least-once execution with minimal concurrent duplicates; no lost schedules (durable); horizontal scale; multi-tenant fairness and isolation; observable.
- **Out:** the container runtime itself (assume Kubernetes or a worker agent).

### 2. Estimates
- 10M executions/day → **~115/s** avg; peaks at the top of the hour/day are much higher (midnight: 40k in seconds).
- Scheduler scans: 100k schedules is small; the hard part is **bursts at the same second**, not the total.
- Execution history: 10M × ~1 KB = 10 GB/day → partition by day, keep 90 days hot.
- ⇒ **The store is easy; the hard parts are failover correctness, bursts, and fairness.**

### 3. API
```
POST /v1/jobs   { name, tenant_id, schedule: { type: ONCE|CRON|DAG, at?, cron?, tz? },
                  task: { image, cmd, args, cpu, mem, timeout_s }, retry: { max_attempts, backoff },
                  priority: CRITICAL|NORMAL|BATCH, concurrency_policy: ALLOW|FORBID|REPLACE,
                  misfire_policy: RUN_ONCE|RUN_ALL|SKIP }
POST /v1/dags   { name, tasks: [{ id, task, depends_on: [ids] }] }   → validated (cycle check) at submit
POST /v1/jobs/{id}/run      (manual trigger, Idempotency-Key)
GET  /v1/executions/{id}    → { status, attempt, worker, started_at, logs_url }
POST /v1/executions/{id}/cancel
```

### 4. Data Model (Postgres; history partitioned by day)
```sql
jobs        (job_id PK, tenant_id, spec JSONB, schedule_type, cron, tz, next_run_at TIMESTAMPTZ,
             priority, shard INT NOT NULL /* = hash(job_id) % 1024, set at insert */, enabled BOOL, version)
CREATE INDEX ON jobs (shard, next_run_at) WHERE enabled;

executions  (execution_id PK, job_id, dag_run_id NULL, scheduled_for TIMESTAMPTZ, attempt INT,
             status QUEUED|RUNNING|SUCCEEDED|FAILED|DEAD, worker_id, lease_epoch BIGINT,
             lease_expires_at, started_at, finished_at,
             UNIQUE (job_id, scheduled_for))          ← prevents double-firing the same cron tick
dag_runs    (dag_run_id PK, dag_id, status, started_at)
dag_tasks   (dag_run_id, task_id, remaining_deps INT, status, PRIMARY KEY (dag_run_id, task_id))
dag_edges   (dag_id, from_task, to_task)
shard_leases(shard INT PK, owner_id, epoch BIGINT, expires_at)
```

### 5. High-Level Design
```
 [API Svc] ─▶ [Postgres: jobs, executions, dags]
                    ▲            │
                    │            │ 1. each Scheduler owns a set of shards (lease in shard_leases / etcd)
 [Scheduler ×N] ────┘   loop: SELECT ... WHERE shard IN (mine) AND next_run_at <= now() + 30s
                        FOR UPDATE SKIP LOCKED LIMIT 500
                        → INSERT executions (UNIQUE job_id+scheduled_for) + outbox; advance next_run_at
                    │
                    ▼ outbox relay
 [Queues: per priority × per tenant-group]  (SQS / Redis Streams / Kafka; delayed visibility until scheduled_for)
                    │
                    ▼ pull (fair dispatcher picks the next queue by weighted round robin)
 [Workers / K8s Job launcher] ─ lease (visibility timeout) + heartbeats ─▶ run container
                    │  on finish: report(status, lease_epoch) → Exec Svc validates epoch → write result
                    ├─ failure → retry with backoff (re-enqueue with delay) → max attempts → DLQ + alert
                    └─ DAG: on success, decrement children's remaining_deps; enqueue children at 0
 [Observability]: per-tenant queue depth, schedule lag (now − scheduled_for), success rate
```

### 6. Deep Dives
**Firing without duplicates:** `UNIQUE (job_id, scheduled_for)` on executions means two schedulers racing on the same tick produce one row. `FOR UPDATE SKIP LOCKED` lets many schedulers scan concurrently without blocking. Advancing `next_run_at` happens in the same transaction as inserting the execution + outbox row.

**Leases and fencing (chaos #2):** a worker leases a task with `lease_epoch = E` and heartbeats to extend it. On expiry the task is re-leased with epoch `E+1`. When any worker reports a result, the Exec Svc runs `UPDATE executions SET ... WHERE execution_id=? AND lease_epoch=?`. The zombie's stale epoch updates 0 rows and is rejected. External side effects must also be idempotent (pass `execution_id` as an idempotency key downstream), because fencing only protects stores that check the token.

**DAG execution:** validate acyclicity at submit time (DFS / Kahn's algorithm, the same as the topological-sort coding problem). At runtime, `remaining_deps` per task: the roots start at 0 → enqueue; on success, decrement each child atomically and enqueue at 0. Failure policy is per DAG: fail fast (cancel downstream) or continue independent branches.

**Scheduling policy (chaos #5):**
| Policy | Mean latency | Tail / starvation | Throughput / utilization | Best for |
| :--- | :--- | :--- | :--- | :--- |
| **Shortest/smallest first** (max tasks completed) | **Best** (SJF minimizes mean wait) | Large jobs can **starve** | High completed count; can fragment capacity | Interactive / user-facing tasks |
| **Largest first** (LPT) | Worse | Small jobs wait behind big ones (HOL blocking) | Good **makespan** / bin-packing when the whole batch must finish | Batch windows ("all of tonight's jobs done by 6 AM") |
| **FIFO** | Middle | Fair by arrival | Neutral | Default |
| **Hybrid** ✅ | Good | **Aging** (priority rises with wait time) bounds starvation | Good | Multi-tenant production |

Add **per-tenant weighted fair queuing** on top (each tenant gets a share; idle shares are redistributed), so policy *within* a tenant doesn't let one tenant starve another.

### 7. Scalability Pass
- **Schedulers:** 1,024 logical shards distributed across N scheduler instances via leases; add instances → rebalance shard ownership.
- **Pre-enqueue (chaos #4):** schedulers look ahead ~30–60 s and enqueue with **delayed visibility** until `scheduled_for`, which turns a midnight spike into a smooth trickle of DB work; jobs marked `jitter_ok` get spread over a window.
- **Workers:** autoscale on queue depth per priority; pull-based dispatch gives natural backpressure.
- **Store:** the job table is small; execution history is partitioned by day and archived to S3.

### 8. Reliability Pass
- **Scheduler failure (chaos #1):** its shard leases expire (e.g., 10 s TTL) → other instances claim them → they process overdue `next_run_at` rows according to each job's **misfire policy**. Schedule lag is monitored and alerted.
- **Worker failure:** lease expiry → redelivery (at-least-once). `concurrency_policy=FORBID` prevents overlapping runs of the same job.
- **Poison jobs:** max attempts → DLQ + alert; quarantine after repeated crashes.
- **DB:** multi-AZ with a synchronous standby; the outbox ensures queue publication survives crashes.
- **Clock skew:** use the DB's `now()` (a single time source), not each scheduler's local clock.
- **Buy vs build:** say it. *"For durable multi-step workflows I'd seriously consider Temporal. It provides durable timers, retries, and state. This design is what you'd build if you needed a simpler cron-plus-DAG system or wanted to understand what Temporal does."*

### 9. Security Pass
- **Isolation:** jobs run as containers with resource limits (cgroups); untrusted or multi-tenant code in sandboxed runtimes (gVisor/Firecracker); separate namespaces/node pools for sensitive tenants.
- **Identity:** each job gets a **workload identity** (scoped IAM role) and short-lived secrets injected at start (Vault), never stored in the job spec.
- **AuthZ:** teams manage only their own jobs; the "run as" identity must be one the submitter is allowed to use (prevents privilege escalation via a scheduled job running as a powerful role).
- **Audit:** who created or changed which job and schedule; output logs scrubbed of secrets.
- **Abuse:** quotas stop runaway submissions or crypto-mining; egress controls on job network access.

### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |
| Execution guarantee | At-least-once + idempotency + fencing | "Exactly-once" | Exactly-once execution is impossible under failures |
| Dispatch | Pull-based queues | Scheduler pushes to workers | Backpressure, simpler failure handling |
| Scheduler HA | Sharded leases | Single leader | Scales out, bounded failover blast radius |
| Policy | Fair queuing + priority with aging | Strict priority / pure SJF | Prevents starvation across tenants and job sizes |

### 11. Wrap Script
> "Correctness comes from three things: a unique constraint per scheduled tick, leases with fencing tokens, and idempotent tasks. Fairness comes from weighted fair queuing with aging. Biggest risks are midnight herds (pre-enqueue) and zombie workers (fencing). Next: cost-aware bin-packing on the worker fleet and SLA-aware preemption of batch jobs."

### 12. Common Traps
- A single cron box.
- Exactly-once claims.
- No misfire policy.
- No starvation analysis.
- Secrets in job specs.
