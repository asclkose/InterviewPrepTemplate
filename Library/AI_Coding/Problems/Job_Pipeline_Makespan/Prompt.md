# Topic {{ID}}: Job Pipeline & Makespan (Milestone Format)

> **Why this one:** A phone-screen-sized problem in the **milestone format** AI-assisted rounds use. Each milestone changes the model in a way that breaks a naive AI implementation, which makes it ideal practice for "drive the tool, assess the output."
> **Run it as a real mock:** 60 min, clean-profile AI tool (see `1.6` §6), empty folder, screen recording on. Don't type code yourself.
> **Spoilers:** `{{ID}}_Interviewer_Notes.md` holds the later milestones, expected values, and AI traps. Don't open it.

## Milestone 1 (as the interviewer will say it)
> "We have an automation pipeline made of stages that run strictly one after another. Each stage is `[number_of_jobs, job_time]`. One worker does everything. Given a pipeline and a `time_limit`, return how many jobs are **fully** completed within the time limit."
>
> ```python
> def calculate_jobs_completed(pipeline: list[list[int]], time_limit: int) -> int: ...
>
> calculate_jobs_completed([[4, 3], [10, 1]], 14)  # → 6
> # Stage 1: 4 jobs × 3 min = 12 min. 2 min left → 2 jobs of stage 2. Total 6.
> ```

*(The interviewer gives the next milestone when this one is done and tested.)*

## How to Run This Session
1. Follow the **Milestone Loop** in `1.6` §2 for each milestone: restate → plan → narrow prompt → review the diff aloud → test (you state the expected values) → you diagnose → commit.
2. Log what you say and what you prompt below so the interviewer can grade both.

## Session Log
*Format: `[Conversation]` = what you'd say aloud. `[Prompt]` = what you type into the AI tool. `[AI Output Summary]` = what came back and your assessment.*



---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** running the **AI-Assisted Coding** round (60 min, milestone-based, real-world problem).
- **Before your first reply, read `{{ID}}_Interviewer_Notes.md` in this folder.** Reveal milestones **one at a time**, only after the current one is implemented *and* tested. Never reveal later milestones, expected values, or traps early.
- The user posts `[Conversation]` (spoken) and `[Prompt]` (typed into their tool) entries, plus summaries of AI output. **Respond in this document** under `### 🗣️ Interviewer:` (per `../../.agents/AGENTS.md`).
- Grade the **two factors** recruiters name for AI-assisted rounds, continuously: (1) **tool usage**: narrow, constrained prompts; the user stays in control; no "what next?" prompts; (2) **critical thinking**: plan before prompting, reads output, states expected test values, diagnoses failures, catches the traps listed in the notes. Penalize any manual coding ("don't code manually").
- Answer clarifying questions using the notes. If the user doesn't ask about an ambiguity listed there, let the AI-generated assumption stand and see whether they catch it in testing.
- Be ruthless (persona in `.agents/AGENTS.md`). Stop and wait after each turn. At the end, grade with the `1.0` four pillars + the `1.6` §7 transcript checklist, then update `../../ACTIVITY_LOG.md` and `../../00_Roadmap.md`.
