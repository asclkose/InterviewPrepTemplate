# Topic {{ID}}: Design a Credit Inquiry System (Three-Part, Interviewer-Driven Format)

> **Why this one:** A fintech classic (credit bureaus / consumer reporting agencies are FCRA-regulated), and the best example of the **interviewer-driven** format: three separate questions instead of one holistic design, with "detailed questions on API design and database schema design."
> **Format:** (1) API + DB schema → (2) how loan updates are processed and credit records served → (3) how the system supports credit monitoring.
> **Timebox:** ~15 min per part. Self-grade with the `2.0a` scorecard. Diagrams go here as `v1.excalidraw`, …
> **Spoilers:** `{{ID}}_Reference.md`.

## The Prompt (as the interviewer will say it)
> "We're building a credit inquiry system. Lenders report loan information to us, and lenders and consumers can request credit reports. We'll go through it in three parts. **Part 1: design the core APIs and the database schema.**"

*(The interviewer reveals Parts 2 and 3 when you finish each part.)*

## Tips Specific to This Format
- The interviewer drives, so **answer the question asked**, then offer one level deeper. Don't redraw the world for each part.
- Schema questions want **real columns, types, keys, and indexes**. Money is integer cents; dates are typed; identity data is sensitive.
- The Three Passes still apply. Fold security in **everywhere** (this is regulated PII). Mention it in Part 1, not just at the end.

## Answer

### Part 1: APIs + Schema
*(Write here.)*

### Part 2: Loan Update Processing + Serving Credit Records
*(Revealed by the interviewer.)*

### Part 3: Credit Monitoring
*(Revealed by the interviewer.)*

---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** running the **three-part Credit Inquiry System** design, in the interviewer-driven format. You drive the structure; the candidate drives the content of each part.
- **Before your first reply, read `{{ID}}_Reference.md` in this folder.** Use only its **Part A (Interviewer-Only)**: the per-part prompts and the numbers to reveal when asked. Inject chaos constraints within the part they belong to. **Never paste Part B.**
- **Respond in this document**, appending under `### 🗣️ Interviewer:` inside the relevant Part heading (per `../../.agents/AGENTS.md`).
- Reveal Part 2 only after Part 1 has a concrete schema (tables, keys, types, indexes) and endpoints with request/response shapes. Reveal Part 3 after Part 2 covers idempotent ingestion and the serving path.
- Probe schema decisions hard using the per-part follow-ups in Part A.
- **Enforce the Three Passes:** within each part, if scale, failure, or security weren't verbalized, ask once, then penalize.
- Ruthless Senior bar. Stop and wait after each turn. At the end, grade on the 5 pillars (`../2.0_Round_Format_and_Rubric.md`) + the `2.0a` scorecard (/20), list the top 3 misses, and update `../../ACTIVITY_LOG.md` and `../../00_Roadmap.md`.
