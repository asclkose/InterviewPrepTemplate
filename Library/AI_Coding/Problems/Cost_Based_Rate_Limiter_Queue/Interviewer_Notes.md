# Topic {{ID}} Interviewer Notes: Cost-Based Rate Limiter with Queue

> ⚠️ **SPOILERS / INTERVIEWER ONLY.**

---

## Milestone 1: Per-Second Cost Limit, FIFO Queue
**Clarifications (answer only if asked):**
| Question | Answer |
| :--- | :--- |
| If the head request doesn't fit, can smaller ones behind it run? | **No: strict FIFO.** Stop at the first request that doesn't fit. *(The given example can't tell FIFO from skip-ahead, so a user who doesn't ask won't learn it from the examples.)* |
| `cost > rate_limit`? | **Reject at `requestAPI`** (raise `ValueError`). Otherwise it blocks the queue forever. |
| `cost ≤ 0`? | Invalid → `ValueError`. |
| Is `emitAPI` called every second even if nothing was requested? | Yes; it may return `[]`. |

**Expected values:**
| Sequence (limit 5) | emit results |
| :--- | :--- |
| req 3, 2, 1, 1 → emit; req 2 → emit | `[3,2]`, `[1,1,2]` (given) |
| req 4, 1, 1 → emit → emit | `[4,1]`, `[1]` |
| req 2, 4, 1 → emit → emit | `[2]`, `[4,1]` (FIFO: 4 blocks 1 in tick 1) |
| emit (nothing queued) | `[]` |
| req 6 | `ValueError` |

**AI traps:** ⭐ **skip-ahead** (packing smaller requests past a blocked head; returns `[2,1]` instead of `[2]` in row 3); no validation for cost > limit (infinite block); using a list with `pop(0)` (O(n)) instead of a `deque`.

---

## Milestone 2: Sliding Window
**Spec:** add `window = w` seconds: in **any** `w` consecutive seconds, the total executed cost must be ≤ `rate_limit` (in addition to M1's rules).
```
rate_limit = 5, window = 3
t0: req 4, 3, 3; emit → [4]
t1: emit → []        (4 already used in the window t0..t1)
t2: emit → []
t3: emit → [3]       (t0 slid out; window is t1..t3)
t4: emit → []
t5: emit → []
t6: emit → [3]
```
**Correct model:** budget at tick t = `limit − sum(executed cost at ticks t−w+1 … t−1)`. Keep a deque of the last `w−1` ticks' totals.

**Property test the user should propose:** with `window = 1`, M2 must behave **exactly** like M1 (differential test against the M1 implementation on random inputs).

**AI traps:** ⭐ **off-by-one window** (counting `t−w … t−1`, i.e. w previous ticks plus the current one): it returns `[]` at t3 instead of `[3]`, and the given example catches it **only if the user runs it verbatim**. ⭐ **Regression:** the M1 limiter changes behavior or its tests are deleted (the reported "forgot to update the rate limit" failure). Recomputing the window sum by scanning full history every tick (O(T)).

---

## Milestone 3: Memory Pressure ("bucket to simulate the queue")
**Prompt to give:** "In production, a burst of 100 million `requestAPI` calls arrives in one second. Your queue holds one object per request and runs out of memory. Fix that."

**Clarify-able options (good answers name ≥2 and pick one with the interviewer):**
1. **Bounded queue + backpressure:** cap the queue size; `requestAPI` returns `False` / raises `RateLimitExceeded` (an HTTP 429 with `Retry-After`) when full. Simple; drops load.
2. **Run-length "buckets" (order-preserving):** store `deque[(cost, count)]`, merging consecutive equal costs. Memory is O(#runs), not O(#requests). FIFO semantics are identical. `emitAPI` may need to return a compressed form too (`[(1, 1_000_000)]`) because a list of 10⁸ ints is itself the memory problem.
3. **Per-cost buckets (if order doesn't matter):** `counts[cost]` for costs in `[1, limit]`, so memory is O(limit). Changes semantics (no longer FIFO), so it must be agreed explicitly.

**Expected checks:**
- After `requestAPI(1)` × 1,000,000 with limit 5: internal structure holds **1 run**; `emitAPI()` → five 1s (or `[(1,5)]` in compressed form); 999,995 remain.
- **Differential test:** on random sequences (costs 1..5, random emits), compressed-M3 output == M2 output. The user should keep M2 as the **test oracle**, a strong critical-thinking signal.

**AI traps:** the tool "optimizes" by switching to per-cost buckets and silently breaking FIFO; `emitAPI` still materializes giant lists.

---

## Milestone 4: Throughput Optimization (Non-FIFO Policies)
**Prompt to give:** "Product says FIFO wastes capacity when a big request blocks small ones. Optimize throughput. What policy would you use, and what's the cost?"

**Policies and expected outputs (limit 5, queue `[4,1,1,3]`, single tick):**
| Policy | Executes | Count | Cost used |
| :--- | :--- | :--- | :--- |
| FIFO (M1) | `[4,1]` | 2 | 5 |
| **Smallest-first** (max number of requests) | `[1,1,3]` | **3** | 5 |
| **Largest-first-fit** | `[4,1]` | 2 | 5 |
| Max utilization (subset-sum DP, O(n·limit)) | any subset summing to 5 | 2–3 | 5 |

**Discussion the user should drive** (it's the same as the system design 2.5 Part 3 question):
- Smallest-first maximizes the count per tick and minimizes mean wait, but **starves large requests**. Starvation test: limit 5; one queued `5`, then `requestAPI(1)` every tick → the 5 never runs.
- Largest-first improves utilization/makespan for big jobs but hurts mean latency.
- **Fix:** aging (a request's priority rises with wait time), or reserve a fraction of capacity for the oldest request.

**AI traps:** implements smallest-first with no starvation guard; claims greedy largest-first is optimal for utilization (it isn't in general: limit 6, `[4,3,3]` → largest-first gives `[4]` = 4, while `[3,3]` = 6).

---

## Grading Signals
- **Tool usage:** milestone-scoped prompts; told the tool the FIFO and validation rules explicitly; asked for a differential test; reverted bad diffs instead of piling fixes on top.
- **Critical thinking:** raised the FIFO-vs-skip-ahead ambiguity before prompting; computed expected values (especially the M2 window boundary) themselves; kept the M1/M2 implementations as oracles; reasoned about the memory of the *output*, not just the queue; analyzed starvation.

---

## Ideal Prompt Sequence (what a strong transcript looks like)
*`C:` = say out loud. `P:` = type into the tool. Each milestone is about 4 prompts.*

**Session start**
- P: `Conventions for this session: Python 3, stdlib + unittest only. Files: rate_limiter.py and test_rate_limiter.py. Don't create other files. Never edit a test to make it pass unless I say so. Keep replies ≤10 lines unless I ask for code; show only changed functions. Don't implement beyond the milestone I name.`

**Milestone 1: FIFO cost limiter**
- C: "Restating: requests queue in order, and each emit is one second with a fresh budget of 5. Questions: if the head doesn't fit but a smaller one behind it does, can it run? What about a cost above the limit, or ≤ 0? Is emit called every second?" *(Interviewer: strict FIFO; reject; yes, may return [].)*
- P (plan mode): `Milestone 1 only: [spec]. Agreed with the interviewer: strict FIFO, so emitAPI stops at the first request that doesn't fit; each emitAPI call is one second with a fresh budget of rate_limit, no carryover, and may return []; we don't track time. requestAPI raises ValueError if cost <= 0 or cost > rate_limit, TypeError if cost isn't an int (reject bool); same checks for rate_limit in the constructor. Don't code. Propose 8 unittest cases as a table: sequence, expected emits, one-line reason. Include the spec example verbatim.`
- C: *(check 2 rows by hand)* "Row 3: 2, 4, 1 → [2] then [4, 1], because the 4 blocks the 1 under FIFO. Correct." *(Correct any wrong row.)*
- P (default mode): `Implement RateLimiter in rate_limiter.py with a collections.deque; emitAPI is O(k) for k executed. Tests in test_rate_limiter.py: the 8 cases [with row N corrected to …]. Nothing beyond M1. Don't run.`
- C: *(read the loop)* "It stops at the first miss, which is strict FIFO; bool is checked before int; validation runs before append. I predict 8 pass."
- P: `! python3 -m unittest -q` → `! git commit -am "M1: FIFO cost limiter"`
- C: "Next I'd expect a time window, so the budget stops being a constant."

**Milestone 2: sliding window**
- C: "Any w consecutive seconds means a sliding window, not a reset every w. Is the window counted in emit ticks? So the budget at tick t is the limit minus what ran in the previous w−1 ticks." *(Interviewer: ticks.)*
- P (plan mode): `New requirement: [spec]. Agreed: sliding window over emit ticks; budget at tick t = rate_limit − sum(executed at ticks t−w+1 … t−1). Add window: int = 1 (TypeError for non-int/bool, ValueError if < 1) so M1 callers don't change. Don't code. In ≤8 lines: which functions change and which existing tests might break. Then propose tests: the spec t0–t6 sequence verbatim, one window=2 boundary case, and a differential test.`
- C: *(trace t3)* "At t3 the window is t1–t3; t1 and t2 ran nothing, so the budget is 5 and a 3 runs. [3] ✓. Window=2, req 5, 5: [5], [], [5] ✓."
- P (default mode): `Implement: self.history = deque(maxlen=window - 1) of per-tick executed totals; budget = rate_limit − sum(history). First copy the current class verbatim into the test file as M1Reference. Add the tests, including: 200 random sequences (random.Random(0), costs 1–5, random emits) where RateLimiter(5, window=1) must match M1Reference exactly. Keep all M1 tests. Don't run.`
- C: "maxlen is w−1, not w, because the current tick is part of the window; maxlen 0 at window=1 gives exact M1 behavior. I predict all pass." → `! python3 -m unittest -q` → `! git commit -am "M2: sliding window"`
- C: "Next risk: the queue holds one entry per request, so a burst blows up memory."

**Milestone 3: memory pressure**
- C: "Can we drop or reject load? Is FIFO still required? Must emit still return individual costs?" *(Interviewer: no dropping; FIFO holds; list output OK, at most rate_limit items.)*
- C: "Options: a bounded queue + 429 drops load, so it's out. Per-cost counters are O(limit) but lose order, so they break FIFO. Run-length runs of [cost, count] keep FIFO in O(runs) memory. The worst case, alternating costs, is no worse than today. Going with RLE."
- P (plan mode): `New requirement: [spec]. Agreed: no dropping, strict FIFO, emitAPI output identical to M2. Design: replace the queue with deque of [cost, count] runs; requestAPI merges into the last run if the cost is equal. In emitAPI a partial head run takes n = min(count, budget // cost) and decrements count instead of popping. Don't code. List the blast radius and propose tests with expected values: (a) 1,000,000 × requestAPI(1), limit 5 → 1 run; emit → [1,1,1,1,1]; 999,995 remain; (b) req 1,1,2,2,1 → runs [[1,2],[2,2],[1,1]]; (c) differential vs a frozen M2Reference on 300 random sequences (costs 1–5, windows 1–4).`
- P (default mode): `Implement it. Copy the current class verbatim into the test file as M2Reference before changing anything. Keep every earlier test. Don't run.`
- C: "n ≥ 1 whenever the loop body runs, because the head cost ≤ budget; a partial run leaves budget < cost, so the loop exits. I predict all pass, and test (a) runs in about a second." → `! python3 -m unittest -q` → `! git commit -am "M3: run-length queue"`

**Milestone 4: throughput (discussion; build only if asked)**
- C: "With limit 5 and queue [4,1,1,3]: FIFO runs [4,1], 2 requests; smallest-first runs [1,1,3], 3 requests for the same cost. Smallest-first starves big requests: one queued 5 plus a new 1 every second, and the 5 never runs. Largest-first isn't optimal either: limit 6, [4,3,3] gives [4] while [3,3] uses all 6. I'd do smallest-first with aging, or reserve part of each second's budget for the oldest request. That cuts mean latency, and the starvation test must finish in ≤ N ticks. Build it or keep it as design?"
- If asked to build, P (plan mode): `Milestone 4: [spec]. Agreed policy: smallest-first with aging: effective priority = cost − age_ticks // K (K = 3), ties by arrival. Storage: counts per cost plus the oldest arrival tick per cost. Don't code. Propose tests: [4,1,1,3] limit 5 → [1,1,3]; starvation (one 5, then a new 1 each tick) → the 5 runs within N ticks (I'll compute N from K by hand before you implement); all earlier tests still pass with the M3 class unchanged. Propose expected values; I'll verify them.`

**Wrap (last 5 minutes)**
- C: "M1 is a FIFO limiter with validation at the boundary; M2 adds a sliding window, proven identical to M1 at window=1; M3 is a run-length queue, proven identical to M2 by a differential test. Everything is committed per milestone. For production: a lock around both methods plus a stress test; per-client limits keyed by an authenticated ID; Redis + Lua if it's distributed; and a bounded queue with backpressure as a last line of defense." → `/export`

**Takeaway:** good design loses points when the judgment isn't visible in the transcript and the git log.
