# Topic {{ID}}: Design a Ticket Booking System (Ticketmaster)

> **Why this one:** It's the classic **scarce-inventory** problem: millions of people competing for a few thousand seats. The skills transfer directly to fintech (anything scarce that must never be double-spent).
> **Timebox:** 45 min design + 10 min self-grade (`2.0a` §7). Diagrams go here as `v1.excalidraw`, …
> **Spoilers:** `{{ID}}_Reference.md`.

## The Prompt (as the interviewer will say it)
> "Design a system like Ticketmaster where users can browse events and buy tickets for specific seats."

## Run Sheet
1. Requirements (5) → 2. Estimates (3) → 3. API + data model (5) → 4. V0 + walk one purchase (10) → 5. Deep dive + **Scale / Reliability / Security passes** (20) → 6. Wrap (5)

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
