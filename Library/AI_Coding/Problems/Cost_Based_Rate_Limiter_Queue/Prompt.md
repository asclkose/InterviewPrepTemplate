# Topic {{ID}}: Cost-Based Rate Limiter with Queue (Milestone Version)

> **Why this one:** A rate-limiter variant in the multi-milestone style AI-assisted rounds favor: `requestAPI(cost)` / `emitAPI()`, then a sliding window, then **queue memory pressure** ("implementing a bucket to simulate the queue"), then **throughput optimization**. It's harder than the generic per-user sliding-window limiter. A classic way to fail part 2 is to forget to carry the rate limit over from part 1, which is exactly the regression trap an AI tool introduces.
> **Run it as a real mock:** 60 min, clean-profile AI tool (`Library/AI_Coding/1.6_AI_Fluency_Playbook.md` §6), empty folder, recording on. Don't type code yourself.
> **Spoilers:** `{{ID}}_Interviewer_Notes.md`.

## Milestone 1 (as the interviewer will say it)
> "Implement a rate limiter. The total **cost** of requests executed in each second must be ≤ `rate_limit`. Callers call `requestAPI(cost)` any number of times. At the end of each second the system calls `emitAPI()`, which returns the list of request costs executed that second. Requests that don't fit wait for later seconds."
>
> ```
> rate_limit = 5
> requestAPI(3); requestAPI(2); requestAPI(1); requestAPI(1)
> emitAPI() → [3, 2]
> requestAPI(2)
> emitAPI() → [1, 1, 2]
> ```

*(In a live round, the interviewer gives the next milestone only when this one is done and tested. All four are listed below for practice; work them in order, and don't read ahead while you're on an earlier one.)*

## Milestone 2: Sliding Window (as the interviewer will say it)
> "Now add a window of `w` seconds. In **any** `w` consecutive seconds, the total cost of executed requests must be ≤ `rate_limit`. That's on top of the Milestone 1 rules."
>
> ```
> rate_limit = 5, window = 3
> t0: requestAPI(4); requestAPI(3); requestAPI(3)
>     emitAPI() → [4]
> t1: emitAPI() → []
> t2: emitAPI() → []
> t3: emitAPI() → [3]
> t4: emitAPI() → []
> t5: emitAPI() → []
> t6: emitAPI() → [3]
> ```

## Milestone 3: Memory Pressure (as the interviewer will say it)
> "In production, a burst of **100 million** `requestAPI` calls arrives in one second. Your queue holds one object per request and runs out of memory. Fix that."

## Milestone 4: Throughput (as the interviewer will say it)
> "Product says FIFO wastes capacity when a big request blocks small ones behind it. Optimize throughput. What policy would you use, and what does it cost?"

## How to Run This Session
Follow the **Milestone Loop** in `1.6` §2. Before the first prompt, decide (and ask about) the ambiguities *you* can see in this spec.

## Session Log
*Format: `[Conversation]` = spoken. `[Prompt]` = typed into the AI tool. `[AI Output Summary]` = what came back and your assessment.*



---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** running the **AI-Assisted Coding** round (60 min, milestone-based).
- **Before your first reply, read `{{ID}}_Interviewer_Notes.md` in this folder.** All four milestone prompts are in this file, but **enforce them one at a time**: don't let the user start a milestone until the current one is implemented *and* tested. Never reveal expected values, clarification answers, or traps from the notes early.
- The user posts `[Conversation]`, `[Prompt]`, and AI-output summaries. **Respond in this document** under `### 🗣️ Interviewer:` (per `../../.agents/AGENTS.md`).
- Grade the **two factors** recruiters name for AI-assisted rounds: (1) **tool usage** (narrow prompts, user in control, no manual coding); (2) **critical thinking** (ambiguities raised, expected values stated by the user, traps caught, regression tests kept).
- Answer clarifying questions from the notes; if an ambiguity isn't raised, let the tool's assumption stand and see if testing catches it.
- Be ruthless. Stop and wait after each turn. At the end, grade with the `1.0` pillars + the `1.6` §7 checklist; update `../../ACTIVITY_LOG.md` and `../../00_Roadmap.md`.
