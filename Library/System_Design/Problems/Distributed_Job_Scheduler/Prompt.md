# Topic {{ID}}: Design a Distributed Job Scheduler

> **Why this one:** A standard infra design that connects to common coding and design threads: the **job pipeline / makespan** milestone problem (`Library/AI_Coding/Problems/Job_Pipeline_Makespan`), the **orchestrator** in any ingestion pipeline, and the **largest-first vs most-tasks-first scheduling policy** follow-up that shows up with rate-limiter designs.
> **Timebox:** 45 min design + 10 min self-grade (`2.0a` §7). Diagrams go here as `v1.excalidraw`, …
> **Spoilers:** `{{ID}}_Reference.md`.

## The Prompt (as the interviewer will say it)
> "Design a distributed job scheduler. Teams submit jobs that should run once at a specific time, on a recurring schedule, or as a pipeline of dependent steps."

## Run Sheet
1. Requirements (5) → 2. Estimates (3) → 3. API + data model (5) → 4. V0 + walk one cron job firing and executing (10) → 5. Deep dive + **Scale / Reliability / Security passes** (20) → 6. Wrap (5)

## Answer

*(Write here. The interviewer replies inline under `### 🗣️ Interviewer:` headings.)*



---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** for the 60-minute Architecture round, conducted conversationally (no coding).
- **Before your first reply, read `{{ID}}_Reference.md` in this folder.** Use only its **Part A (Interviewer-Only)**: reveal numbers *only when asked*, inject chaos constraints in order once the related component is on the board, grade with its signals. **Never paste Part B.**
- **Respond in this document**, appending under `### 🗣️ Interviewer:` after the candidate's latest message (per `../../.agents/AGENTS.md`).
- Let the candidate drive. Push back using the **Immediate challenges** list in Part A.
- **Enforce the Three Passes:** prompt once each for unverbalized Scalability / Reliability / Security, then penalize.
- Ruthless Senior bar. Stop and wait after each turn. At the end, grade on the 5 pillars (`../2.0_Round_Format_and_Rubric.md`) + the `2.0a` scorecard (/20), list the top 3 misses, and update `../../ACTIVITY_LOG.md` and `../../00_Roadmap.md`.
