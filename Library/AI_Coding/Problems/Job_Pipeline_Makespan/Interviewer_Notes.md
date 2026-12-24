# Topic {{ID}} Interviewer Notes: Job Pipeline & Makespan

> ⚠️ **SPOILERS / INTERVIEWER ONLY.** Milestones, hand-verified expected values, and the AI traps to watch for.

---

## Milestone 1: Single Worker, Fixed Job Times
**Spec:** stages run sequentially; a stage must finish completely before the next starts; only fully completed jobs count.

**Clarifications (answer only if asked):**
- `job_time == 0`? → "Assume `job_time ≥ 1`. Validate it." *(A tool that divides by job_time will crash on 0.)*
- Negative inputs? → Invalid; raise `ValueError`.
- Can stage 2 start while stage 1 is unfinished? → **No.** If time runs out mid-stage, stop counting.

**Expected values (hand-verified):**
| Input | Output | Why |
| :--- | :--- | :--- |
| `[[4,3],[10,1]], 14` | **6** | given |
| `[[4,3],[10,1]], 12` | **4** | stage 1 ends exactly at 12; 0 left |
| `[[4,3],[10,1]], 11` | **3** | ⌊11/3⌋ = 3; stage 2 never starts |
| `[[2,5],[3,2]], 100` | **5** | everything finishes |
| `[], 10` | **0** | empty pipeline |
| `[[4,3]], 0` | **0** | no time |
| `[[10**9, 1]], 10**9` | **1000000000** | must be arithmetic, not a per-job loop |

**AI traps:** a per-job simulation loop (too slow for 10⁹); counting jobs in stage k+1 when stage k didn't finish; no validation.

---

## Milestone 2: Multiple Workers per Stage
**Spec:** stage format becomes `[number_of_jobs, job_time, number_of_workers]`. Workers in a stage run in parallel; one job per worker at a time; jobs can't be split; stages still sequential.
```python
def calculate_jobs_with_workers(pipeline: list[list[int]], time_limit: int) -> int: ...
calculate_jobs_with_workers([[4,3,2],[10,1,1]], 14)  # → 12
```
**Correct model:** a stage takes `ceil(jobs / workers) × job_time`. With `T` time left mid-stage: `min(jobs, floor(T / job_time) × workers)`.

| Input | Output | Why |
| :--- | :--- | :--- |
| `[[4,3,2],[10,1,1]], 14` | **12** | given: stage 1 = 2 rounds × 3 = 6; 8 left → 8 |
| `[[5,3,2]], 8` | **4** | rounds finish at t=3 (2 jobs), t=6 (4 jobs); 5th finishes at 9 |
| `[[5,3,2]], 9` | **5** | |
| `[[5,3,2],[4,1,4]], 10` | **9** | stage 1 = 3 rounds × 3 = 9; 1 left → 1 round × 4 workers = 4 |
| `[[3,4,10]], 4` | **3** | workers > jobs → 1 round |
| `[[3,4,0]], 10` | `ValueError` | zero workers |

**AI traps:** ⭐ **fractional time** `jobs × time / workers` (says `[[5,3,2]], 8` → 5 because 7.5 ≤ 8). The user should catch this with a non-divisible test case they computed themselves. **Regression:** the M1 function or tests get broken or deleted.

---

## Milestone 3: Variable Job Durations in One Stage (Makespan)
**Spec:**
```python
def calculate_stage_duration(job_durations: list[int], num_workers: int) -> int: ...
```
Jobs are assigned **in the given order**: initially to free workers; when a worker finishes, it immediately takes the next unassigned job. Return the time when all jobs finish. Empty → 0.

**Correct approach:** a min-heap of worker free-times; pop the earliest, push `free_time + duration`; the answer is max(heap). O(n log w).

| Input | Output | Why |
| :--- | :--- | :--- |
| `[5,2,10,4,8], 2` | **17** | given: W1: 5→9→17; W2: 2→12 |
| `[], 3` | **0** | |
| `[7], 3` | **7** | |
| `[1,1,1,1], 4` | **1** | |
| `[3,3,3], 1` | **9** | |

**AI traps:** ⭐ **sorting the jobs** (LPT): `[5,2,10,4,8], 2` → **15**, wrong (the spec says in order). ⭐ **round-robin assignment** instead of earliest-free: → **23**, wrong. Returning the *last assigned* job's finish time instead of the max.

---

## Milestone 4 (Predicted Escalation): Variable Durations + Time Limit Across Stages
**Spec:** each stage is `{"durations": [...], "workers": n}`; stages are sequential (a barrier between stages); count jobs completed by `time_limit` (a job counts if its finish time ≤ limit).
```python
def count_completed(stages: list[dict], time_limit: int) -> int: ...
```
**Correct approach:** per stage, simulate with the heap from M3, collecting each job's finish time (offset by the stage start time); count finishes ≤ limit; the next stage starts at that stage's makespan; stop when the start time ≥ limit.

| Input | Output | Why |
| :--- | :--- | :--- |
| `[{"durations":[5,2,10,4,8],"workers":2}, {"durations":[1,1,1],"workers":1}], 18` | **6** | stage 1 all done at 17; stage 2 starts at 17 → 1 job by 18 |
| same, `10` | **3** | stage 1 finishes at 2, 5, 9 (≤10) → 3; stage 2 never starts |

**Good signal:** the user reuses M3's heap logic (refactor to return finish times) instead of letting the AI write a parallel implementation. Tests for M1–M3 still pass.

---

## Milestone 5 (Stretch): Pipelined Stages (No Barrier)
**Spec change:** a job may enter stage k+1 as soon as *it* finishes stage k (a flow shop). Use the M2 format. Return the makespan.

| Input | Barrier model | **Pipelined** | Why |
| :--- | :--- | :--- | :--- |
| `[[4,3,2],[4,1,1]]` | 10 | **8** | stage-1 finishes at 3,3,6,6 → single stage-2 worker: 3→4, 4→5, 6→7, 7→8 |

**Signals:** the user asks the clarifying question *"is there a barrier between stages?"*, identifies that the model changed fundamentally, and plans an event-driven approach (a heap of per-job ready times per stage) before prompting.

---

## Grading Signals (Tool Usage + Critical Thinking)
- **Tool usage:** one milestone per prompt; constraints stated (heap, in-order, integer math); asked for tests with *user-provided* expected values; no "what next?"; no manual edits.
- **Critical thinking:** caught at least one ⭐ trap through a self-computed test; asked about barrier / zero / negative semantics; kept regression tests; explained complexity.
