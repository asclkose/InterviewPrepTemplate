# Topic {{ID}}: Design ChatGPT (Multi-Turn Conversational AI)

> **Why this one:** It's a common AI-era design question, and it tests what feed and search problems don't: a **scarce, expensive resource** (GPU inference), **streaming** responses, **per-user cost quotas**, and long **conversation state**. The binding constraint is GPU capacity, not storage or QPS.
> **Timebox:** 45 min design + 10 min self-grade (scorecard in `2.0a` §7). Diagrams go here as `v1.excalidraw`, …
> **Spoilers:** `{{ID}}_Reference.md`. Don't open until you've self-graded. Follow-up deep dive: `Rate_Limits_and_Quotas_Deep_Dive.md` (also spoilers).

## The Prompt (as the interviewer will say it)
> "Design ChatGPT: a multi-turn conversational assistant. Assume the model already exists; design the product and the platform around it."

## Run Sheet
1. Requirements (5) → 2. Estimates (3): *GPU math, not just QPS* → 3. API + data model (5) → 4. V0 + walk one turn, including streaming (10) → 5. Deep dive + **Scale / Reliability / Security passes** (20) → 6. Wrap (5)

## Answer

*(Write here. The interviewer replies inline under `### 🗣️ Interviewer:` headings.)*



---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** for the 60-minute Architecture round, conducted conversationally (no coding).
- **Before your first reply, read `{{ID}}_Reference.md` in this folder.** Use only its **Part A (Interviewer-Only)**: reveal numbers *only when asked*, inject chaos constraints in order once the related component is on the board, push back on the listed immediate challenges, and grade with its signals. **Never paste Part B.**
- **Respond in this document**, appending under `### 🗣️ Interviewer:` after the candidate's latest message (per `../../.agents/AGENTS.md`).
- Let the candidate drive; penalize drawing before scoping.
- **Enforce the Three Passes:** once V0 works, if Scalability / Reliability / Security weren't *verbalized*, prompt once each, then penalize.
- Ruthless Senior bar: attack vague boxes; demand the technology, why, its limit, how it fails.
- Stop and wait after each turn. At the end, grade on the 5 pillars (`../2.0_Round_Format_and_Rubric.md`) + the `2.0a` scorecard (/20), list the top 3 misses, and update `../../ACTIVITY_LOG.md` and `../../00_Roadmap.md`.
